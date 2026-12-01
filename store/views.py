import logging
from uuid import uuid4

import stripe
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.forms import EmailField
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .cart import CART_SESSION_ID, Cart
from .furniture import (
    CALDER_HIDDEN_SLUGS, CALDER_SLUG, CALDER_VARIANTS, DEMO_CART_PRODUCTS, RELATED_FURNITURE,
)
from .forms import CheckoutForm, RegisterForm
from .models import Category, NewsletterSubscriber, Order, OrderItem, Product
from .payments import (
    STRIPE_WEBHOOK_EVENTS, create_stripe_session, reconcile_stripe_session, stripe_enabled,
    stripe_sessions,
)
from .wishlist import Wishlist


logger = logging.getLogger(__name__)
CHECKOUT_TOKEN = 'checkout_token'

CATALOG_SORTS = {
    'newest': ('Newest', '-created_at', '-pk'),
    'price-ascending': ('Price (low to high)', 'price', 'pk'),
    'price-descending': ('Price (high to low)', '-price', 'pk'),
    'name': ('Name (A to Z)', 'name', 'pk'),
}


def product_list(request, category_slug=None):
    category = None
    products = Product.objects.select_related('category').exclude(slug__in=CALDER_HIDDEN_SLUGS)

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        if category_slug == 'living-room':
            products = products.filter(category__slug__in=('living-room', 'sofas'))
        else:
            products = products.filter(category=category)

    search = request.GET.get('q', '').strip()
    if search:
        products = products.filter(
            Q(name__icontains=search)
            | Q(description__icontains=search)
            | Q(category__name__icontains=search)
        )

    in_stock = request.GET.get('in_stock') == '1'
    if in_stock:
        products = products.filter(stock__gt=0)

    sort = request.GET.get('sort', 'newest')
    if sort not in CATALOG_SORTS:
        sort = 'newest'
    products = products.order_by(*CATALOG_SORTS[sort][1:])
    page = Paginator(products, 10).get_page(request.GET.get('page'))
    filters_active = bool(search or in_stock or sort != 'newest')

    return render(request, 'store/product_list.html', {
        'category': category,
        'products': page.object_list,
        'page_obj': page,
        'search': search,
        'in_stock': in_stock,
        'sort': sort,
        'sort_options': [(value, option[0]) for value, option in CATALOG_SORTS.items()],
        'filters_active': filters_active,
        'show_hero': not category and not filters_active and page.number == 1,
    })


def product_detail(request, slug):
    products = Product.objects.select_related('category')
    product = get_object_or_404(products, slug=slug)
    if slug in CALDER_VARIANTS.values():
        return calder_detail(request, product)
    related_products = (
        products.filter(category=product.category)
        .exclude(pk=product.pk)
        .exclude(slug__in=CALDER_HIDDEN_SLUGS)
        .order_by('-created_at', '-pk')[:4]
    )
    return render(request, 'store/product_detail.html', {
        'product': product,
        'related_products': related_products,
    })


def calder_detail(request, product):
    items = Product.objects.in_bulk((*CALDER_VARIANTS.values(), *RELATED_FURNITURE), field_name='slug')
    primary = items.get(CALDER_SLUG, product)
    cart = Cart(request)
    if not request.session.get('calder_cart_started'):
        # The first visit by a new guest gets two real items in the mock cart.
        if not request.user.is_authenticated and CART_SESSION_ID not in request.session:
            for slug in DEMO_CART_PRODUCTS:
                if slug in items and items[slug].stock:
                    cart.add(items[slug])
        request.session['calder_cart_started'] = True

    def item_data(item):
        return {
            'name': item.name,
            'price': float(item.price),
            'stock': item.stock,
            'href': reverse('store:product_detail', args=[item.slug]),
            'addUrl': reverse('store:cart_add', args=[item.pk]),
        }

    return render(request, 'store/calder_detail.html', {
        'product': product,
        'pdp_config': {
            'csrfToken': get_token(request),
            'imageBase': static('store/images/'),
            'initialColor': next(color for color, slug in CALDER_VARIANTS.items() if slug == product.slug),
            'cartCount': len(cart),
            'saved': primary.pk in Wishlist(request).product_ids,
            'wishlistUpdateUrl': reverse('store:wishlist_update', args=[primary.pk]),
            'variants': {color: item_data(items[slug]) for color, slug in CALDER_VARIANTS.items() if slug in items},
            'related': {slug: item_data(items[slug]) for slug in RELATED_FURNITURE if slug in items},
            'links': {
                'home': reverse('store:product_list'),
                'livingRoom': reverse('store:product_list_by_category', args=['living-room']),
                'sofas': reverse('store:product_list_by_category', args=['sofas']),
                'cart': reverse('store:cart_detail'),
                'wishlist': reverse('store:wishlist_detail'),
                'checkout': reverse('store:checkout'),
                'orders': reverse('store:order_history'),
                'subscribe': reverse('store:newsletter_subscribe'),
            },
        },
    })


def redirect_to_next(request, fallback):
    next_url = request.POST.get('next') or request.GET.get('next')
    if url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return HttpResponseRedirect(next_url)
    return redirect(fallback)


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except ValueError:
        quantity = 1
    override = request.POST.get('override') == 'true'
    quantity = max(0 if override else 1, quantity)
    filled = cart.add(product, quantity=quantity, override=override)
    if request.headers.get('Accept') == 'application/json':
        payload = {'cartCount': len(cart)}
        if not product.stock:
            return JsonResponse({**payload, 'message': f'{product.name} is out of stock.'}, status=409)
        if not filled:
            return JsonResponse({**payload, 'message': f'Only {product.stock} available. Check your cart for the updated quantity.'}, status=409)
        return JsonResponse(payload)
    if not product.stock:
        messages.error(request, f'{product.name} is out of stock.')
    elif not filled:
        messages.info(request, f'Only {product.stock} available for {product.name}. Your cart has been updated.')
    elif override:
        messages.success(request, 'Cart updated.')
    else:
        messages.success(request, f'{product.name} added to your cart.')
    return redirect_to_next(request, 'store:cart_detail')


@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    messages.success(request, f'{product.name} removed from your cart.')
    return redirect('store:cart_detail')


def cart_detail(request):
    order = current_checkout_order(request)
    if order:
        sync_order_cart(request, order)
    cart = Cart(request)
    # Cart length counts units, while each row represents a product.
    cart_items = list(iter(cart))
    return render(request, 'store/cart_detail.html', {
        'cart': cart,
        'cart_items': cart_items,
        'total': cart.get_total_price(cart_items),
        'can_checkout': all(item['quantity'] <= item['product'].stock for item in cart_items),
        'pending_payment': order if order and order.awaits_stripe_payment else None,
    })


def wishlist_detail(request):
    wishlist = Wishlist(request)
    return render(request, 'store/wishlist.html', {
        'wishlist': wishlist,
        'products': list(wishlist),
    })


@require_POST
def wishlist_update(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    saved = request.POST.get('saved') == '1'
    Wishlist(request).set_saved(product, saved)
    if request.headers.get('Accept') == 'application/json':
        return JsonResponse({'saved': saved})
    if saved:
        messages.success(request, f'{product.name} saved to your wishlist.')
    else:
        messages.success(request, f'{product.name} removed from your wishlist.')
    return redirect_to_next(request, 'store:wishlist_detail')


@require_POST
def newsletter_subscribe(request):
    try:
        email = EmailField().clean(request.POST.get('email')).lower()
    except ValidationError:
        message, status = 'Enter a valid email address.', 400
    else:
        NewsletterSubscriber.objects.get_or_create(email=email)
        message, status = 'You’re on the list.', 200
    if request.POST.get('next') and request.headers.get('Accept') != 'application/json':
        messages.add_message(request, messages.SUCCESS if status == 200 else messages.ERROR, message)
        return redirect_to_next(request, 'store:product_list')
    return JsonResponse({'message': message}, status=status)


def register(request):
    if request.user.is_authenticated:
        return redirect_to_next(request, 'store:product_list')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully. Welcome!')
            return redirect_to_next(request, 'store:product_list')
    else:
        form = RegisterForm()
    return render(request, 'store/register.html', {
        'form': form,
        'next': request.POST.get('next') or request.GET.get('next', ''),
    })


def current_checkout_order(request):
    token = request.session.get(CHECKOUT_TOKEN)
    if token and request.user.is_authenticated:
        return Order.objects.filter(user=request.user, checkout_token=token).first()
    return None


def sync_order_cart(request, order):
    if order.checkout_token is None or request.session.get(CHECKOUT_TOKEN) != order.checkout_token.hex:
        return
    if order.awaits_stripe_payment:
        return
    if order.payment_status != Order.PaymentStatus.EXPIRED:
        Cart(request).remove_ordered_items(order.items.all())
    request.session.pop(CHECKOUT_TOKEN, None)


@transaction.atomic
def place_order(request, form, cart_items, payment_method, checkout_token):
    order = form.save(commit=False)
    order.user = request.user
    order.payment_method = payment_method
    order.checkout_token = checkout_token
    order.save()

    items = []
    for item in sorted(cart_items, key=lambda item: item['product'].pk):
        cart_product = item['product']
        product = Product.objects.select_for_update().filter(pk=cart_product.pk).first()
        if product is None:
            raise ValueError(f'{cart_product.name} is no longer available.')
        if product.stock < item['quantity']:
            raise ValueError(f'Not enough stock for {product.name}.')
        items.append(OrderItem(order=order, product=product, price=product.price, quantity=item['quantity']))
        product.stock -= item['quantity']
        product.save(update_fields=['stock'])
    OrderItem.objects.bulk_create(items)

    payment_url = None
    if order.uses_stripe:
        order_url = request.build_absolute_uri(reverse('store:order_success', args=[order.pk]))
        session = create_stripe_session(order, items, order_url)
        if not session.url:
            raise stripe.StripeError('Stripe Checkout did not return a hosted URL.')
        order.stripe_session_id = session.id
        order.save(update_fields=['stripe_session_id'])
        payment_url = session.url
    return order, payment_url


@login_required
def checkout(request):
    existing_order = current_checkout_order(request)
    if existing_order:
        if existing_order.payment_status != Order.PaymentStatus.EXPIRED:
            return redirect('store:order_success', order_id=existing_order.pk)
        sync_order_cart(request, existing_order)

    cart = Cart(request)
    original_quantity = len(cart)
    cart_items = list(iter(cart))
    if not cart_items:
        messages.error(request, 'Your cart is empty.')
        return redirect('store:product_list')

    if len(cart) < original_quantity:
        messages.error(request, 'A product in your cart is no longer available. Please review your cart.')
        return redirect('store:cart_detail')

    if any(item['quantity'] > item['product'].stock for item in cart_items):
        messages.error(request, 'Stock has changed. Please update your cart before checking out.')
        return redirect('store:cart_detail')

    card_payments = stripe_enabled()
    checkout_token = request.session.get(CHECKOUT_TOKEN)
    if not checkout_token:
        checkout_token = uuid4().hex
        request.session[CHECKOUT_TOKEN] = checkout_token

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        method = request.POST.get('payment_method', Order.PaymentMethod.PAY_ON_DELIVERY)
        if method not in Order.PaymentMethod.values or (method == Order.PaymentMethod.STRIPE and not card_payments):
            form.add_error(None, 'Choose an available payment method.')
        if form.is_valid():
            try:
                order, payment_url = place_order(request, form, cart_items, method, checkout_token)
            except IntegrityError:
                existing_order = current_checkout_order(request)
                if existing_order is None:
                    raise
                return redirect('store:order_success', order_id=existing_order.pk)
            except ValueError as error:
                messages.error(request, str(error))
                return redirect('store:cart_detail')
            except stripe.StripeError as error:
                logger.warning('Stripe Checkout setup failed (%s).', type(error).__name__)
                form.add_error(None, 'Stripe is temporarily unavailable. Please try again.')
            else:
                if payment_url:
                    return redirect(payment_url)
                cart.clear()
                request.session.pop(CHECKOUT_TOKEN, None)
                messages.success(request, f'Order #{order.pk} placed successfully.')
                return redirect('store:order_success', order_id=order.pk)
    else:
        form = CheckoutForm(initial={'full_name': request.user.get_full_name()})

    return render(request, 'store/checkout.html', {
        'cart': cart,
        'cart_items': cart_items,
        'form': form,
        'stripe_enabled': card_payments,
        'total': cart.get_total_price(cart_items),
    })


@login_required
def order_success(request, order_id):
    orders = Order.objects.prefetch_related('items__product')
    order = get_object_or_404(orders, id=order_id, user=request.user)
    payment_url = None
    if order.awaits_stripe_payment and stripe_enabled():
        try:
            session = stripe_sessions().retrieve(order.stripe_session_id)
            reconcile_stripe_session(session)
            if session.status == 'open':
                payment_url = session.url
        except stripe.StripeError as error:
            logger.warning('Stripe payment lookup failed for order %s (%s).', order.pk, type(error).__name__)
        order.refresh_from_db(fields=['payment_status'])
    sync_order_cart(request, order)

    current = next(
        (index for index, (status, _) in enumerate(Order.STATUS_CHOICES) if status == order.status),
        -1,
    )
    return render(request, 'store/order_success.html', {
        'order': order,
        'stripe_payment_url': payment_url if order.awaits_stripe_payment else None,
        'status_steps': [
            {'label': label, 'complete': index < current, 'current': index == current}
            for index, (_, label) in enumerate(Order.STATUS_CHOICES)
        ],
    })


@login_required
@require_POST
def cancel_stripe_payment(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user, payment_method=Order.PaymentMethod.STRIPE)
    if order.awaits_stripe_payment and stripe_enabled():
        try:
            sessions = stripe_sessions()
            try:
                session = sessions.expire(order.stripe_session_id)
            except stripe.InvalidRequestError:
                session = sessions.retrieve(order.stripe_session_id)
            reconcile_stripe_session(session)
        except stripe.StripeError as error:
            logger.warning('Stripe payment cancellation failed for order %s (%s).', order.pk, type(error).__name__)
            messages.error(request, 'The payment could not be canceled. Please try again.')
    return redirect('store:order_success', order_id=order.pk)


@csrf_exempt
@require_POST
def stripe_webhook(request):
    if not settings.STRIPE_WEBHOOK_SECRET:
        return HttpResponse(status=503)
    try:
        event = stripe.Webhook.construct_event(
            request.body, request.headers.get('Stripe-Signature', ''), settings.STRIPE_WEBHOOK_SECRET,
        )
    except (ValueError, stripe.SignatureVerificationError):
        return HttpResponse(status=400)
    if event.type in STRIPE_WEBHOOK_EVENTS:
        reconcile_stripe_session(event.data.object)
    return HttpResponse(status=200)


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items').order_by('-created_at')
    return render(request, 'store/order_history.html', {'orders': orders})
