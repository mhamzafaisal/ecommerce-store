import logging
from decimal import Decimal
from time import time

import stripe
from django.conf import settings
from django.db import transaction
from django.db.models import F

from .models import Order, Product


logger = logging.getLogger(__name__)
CURRENCY = 'usd'
STRIPE_WEBHOOK_EVENTS = {'checkout.session.completed', 'checkout.session.expired'}


def stripe_enabled():
    return bool(settings.STRIPE_SECRET_KEY and settings.STRIPE_WEBHOOK_SECRET)


def stripe_sessions():
    # Checkout creation holds inventory locks until Stripe returns a session.
    return stripe.StripeClient(
        settings.STRIPE_SECRET_KEY,
        http_client=stripe.RequestsClient(timeout=5),
        max_network_retries=0,
    ).v1.checkout.sessions


def create_stripe_session(order, items, order_url):
    total = sum(item.get_cost() for item in items)
    if total < Decimal('0.50') or any(item.price < 0 for item in items):
        raise ValueError('Card payments require a total of at least $0.50 and nonnegative item prices.')

    return stripe_sessions().create({
        'mode': 'payment',
        'payment_method_types': ['card'],
        'adaptive_pricing': {'enabled': False},
        'client_reference_id': str(order.pk),
        'success_url': order_url,
        'cancel_url': order_url,
        'expires_at': int(time()) + 35 * 60,
        'line_items': [
            {
                'price_data': {
                    'currency': CURRENCY,
                    'product_data': {'name': item.product.name},
                    'unit_amount': int(item.price * 100),
                },
                'quantity': item.quantity,
            }
            for item in items
        ],
    })


def reconcile_stripe_session(session):
    session_status = getattr(session, 'status', None)
    session_id = getattr(session, 'id', None)
    if session_status not in ('complete', 'expired') or not session_id:
        return

    pending_orders = Order.objects.filter(
        payment_method=Order.PaymentMethod.STRIPE, payment_status=Order.PaymentStatus.PENDING,
    )
    order = pending_orders.filter(stripe_session_id=session_id).first()
    if order is None or getattr(session, 'client_reference_id', None) != str(order.pk):
        return

    if session_status == 'complete':
        if getattr(session, 'payment_status', None) != 'paid':
            return
        if (
            getattr(session, 'currency', None) != CURRENCY
            or getattr(session, 'amount_total', None) != int(order.get_total() * 100)
        ):
            logger.error('Stripe payment total or currency did not match order %s.', order.pk)
            return
        new_status = Order.PaymentStatus.PAID
    else:
        new_status = Order.PaymentStatus.EXPIRED

    with transaction.atomic():
        updated = pending_orders.filter(pk=order.pk).update(payment_status=new_status)
        if updated and new_status == Order.PaymentStatus.EXPIRED:
            for item in order.items.order_by('product_id'):
                Product.objects.filter(pk=item.product_id).update(stock=F('stock') + item.quantity)
