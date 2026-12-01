import hashlib
import hmac
import json
from decimal import Decimal
from time import time
from types import SimpleNamespace
from unittest.mock import patch

import stripe
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import NewsletterSubscriber, Order, Product


class StorefrontTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_store', verbosity=0)
        cls.mug = Product.objects.get(slug='ceramic-mug')
        cls.mouse = Product.objects.get(slug='wireless-mouse')
        cls.user = get_user_model().objects.create_user(username='shopper')

    def test_catalog_combines_search_category_stock_and_sort(self):
        self.mouse.stock = 0
        self.mouse.save(update_fields=['stock'])

        response = self.client.get(
            reverse('store:product_list_by_category', args=['electronics']),
            {'q': 'electronics', 'in_stock': '1', 'sort': 'price-descending'},
        )

        self.assertEqual(
            [product.slug for product in response.context['products']],
            ['portable-bluetooth-speaker', 'usb-c-charging-cable'],
        )
        self.assertContains(response, '2 products')
        self.assertContains(response, 'usb-c-charging-cable.webp')

    def test_wishlist_retries_keep_the_requested_state(self):
        update_url = reverse('store:wishlist_update', args=[self.mug.pk])
        wishlist_url = reverse('store:wishlist_detail')

        for _ in range(2):
            self.assertRedirects(self.client.post(update_url, {'saved': '1'}), wishlist_url)
        self.assertEqual(self.client.get(wishlist_url).context['products'], [self.mug])

        for _ in range(2):
            self.client.post(update_url, {'saved': '0'})
        self.assertEqual(self.client.get(wishlist_url).context['products'], [])

    def test_quick_add_returns_to_the_catalog_and_legacy_prices_are_refreshed(self):
        add_url = reverse('store:cart_add', args=[self.mug.pk])
        catalog_url = f'/?q=mug#product-{self.mug.pk}'
        self.assertRedirects(
            self.client.post(add_url, {'next': catalog_url}), catalog_url, fetch_redirect_response=False
        )

        session = self.client.session
        session['cart'] = {str(self.mug.pk): {'quantity': 2, 'price': '2.00'}}
        session.save()

        response = self.client.get(reverse('store:cart_detail'))
        self.assertEqual(response.context['total'], Decimal('17.00'))

    def test_checkout_rechecks_stock_and_shows_order_progress(self):
        self.client.force_login(self.user)
        self.client.post(reverse('store:cart_add', args=[self.mug.pk]), {'quantity': 2})
        checkout_url = reverse('store:checkout')
        delivery_details = {'full_name': 'Test Shopper', 'address': '10 Main Street', 'phone': '123456789'}

        self.mug.stock = 1
        self.mug.save(update_fields=['stock'])
        self.assertRedirects(self.client.post(checkout_url, delivery_details), reverse('store:cart_detail'))
        self.assertFalse(Order.objects.exists())

        self.client.post(reverse('store:cart_add', args=[self.mug.pk]), {'quantity': 1, 'override': 'true'})
        response = self.client.post(checkout_url, delivery_details)
        order = Order.objects.get(user=self.user)
        self.assertEqual(order.get_total(), self.mug.price)
        self.mug.refresh_from_db()
        self.assertEqual(self.mug.stock, 0)
        self.assertNotIn('cart', self.client.session)

        order_url = reverse('store:order_success', args=[order.pk])
        self.assertRedirects(response, order_url)
        order.status = 'shipped'
        order.save(update_fields=['status'])
        steps = self.client.get(order_url).context['status_steps']
        self.assertEqual([step['label'] for step in steps if step['current']], ['Shipped'])


@override_settings(STRIPE_SECRET_KEY='sk_test_nookspan', STRIPE_WEBHOOK_SECRET='whsec_nookspan')
class StripeCheckoutTests(TestCase):
    session_id = 'cs_test_nookspan'
    payment_url = 'https://checkout.stripe.com/c/pay/cs_test_nookspan'

    @classmethod
    def setUpTestData(cls):
        call_command('seed_store', verbosity=0)
        cls.mug = Product.objects.get(slug='ceramic-mug')
        cls.user = get_user_model().objects.create_user(username='stripe-shopper')

    def setUp(self):
        self.client.force_login(self.user)
        self.checkout_url = reverse('store:checkout')
        self.initial_stock = self.mug.stock
        self.delivery = {
            'full_name': 'Test Shopper',
            'address': '10 Main Street',
            'phone': '123456789',
            'payment_method': Order.PaymentMethod.STRIPE,
        }
        self.client.post(reverse('store:cart_add', args=[self.mug.pk]), {'quantity': 2})

    def start_payment(self):
        with patch('store.payments.stripe_sessions') as get_sessions:
            create = get_sessions.return_value.create
            create.return_value = SimpleNamespace(id=self.session_id, url=self.payment_url)
            response = self.client.post(self.checkout_url, self.delivery)
        self.assertRedirects(response, self.payment_url, fetch_redirect_response=False)
        return Order.objects.get(user=self.user), create.call_args.args[0]

    def session_data(self, order, **changes):
        return {
            'object': 'checkout.session',
            'id': self.session_id,
            'client_reference_id': str(order.pk),
            'amount_total': 1700,
            'currency': 'usd',
            'payment_status': 'paid',
            'status': 'complete',
            **changes,
        }

    def webhook(self, order, event_type, signed=True, **session_changes):
        payload = json.dumps({
            'id': 'evt_checkout_test',
            'object': 'event',
            'type': event_type,
            'data': {'object': self.session_data(order, **session_changes)},
        })
        timestamp = int(time())
        signature = hmac.new(
            settings.STRIPE_WEBHOOK_SECRET.encode(), f'{timestamp}.{payload}'.encode(), hashlib.sha256,
        ).hexdigest() if signed else 'invalid'
        return self.client.post(
            reverse('store:stripe_webhook'), data=payload, content_type='application/json',
            headers={'Stripe-Signature': f't={timestamp},v1={signature}'},
        )

    def test_card_checkout_sends_server_prices_and_reuses_open_order(self):
        self.assertContains(self.client.get(self.checkout_url), 'Pay by card with Stripe')
        order, params = self.start_payment()
        self.assertTrue(order.awaits_stripe_payment)
        self.assertEqual(params['client_reference_id'], str(order.pk))
        self.assertEqual(params['line_items'][0]['price_data']['unit_amount'], 850)
        self.assertEqual(params['line_items'][0]['quantity'], 2)
        self.assertEqual(params['success_url'], f'http://testserver{reverse("store:order_success", args=[order.pk])}')
        self.mug.refresh_from_db()
        self.assertEqual(self.mug.stock, self.initial_stock - 2)
        self.assertIn('cart', self.client.session)
        self.assertRedirects(
            self.client.post(self.checkout_url, self.delivery),
            reverse('store:order_success', args=[order.pk]),
            fetch_redirect_response=False,
        )
        self.assertEqual(Order.objects.count(), 1)

    def test_payment_return_checks_stripe_and_keeps_other_cart_items(self):
        order, _ = self.start_payment()
        order_url = reverse('store:order_success', args=[order.pk])
        mouse = Product.objects.get(slug='wireless-mouse')
        self.client.post(reverse('store:cart_add', args=[mouse.pk]))

        with patch('store.views.stripe_sessions') as get_sessions:
            retrieve = get_sessions.return_value.retrieve
            retrieve.return_value = SimpleNamespace(**self.session_data(order, status='open', url=self.payment_url))
            self.assertContains(self.client.get(order_url), 'Continue to Stripe')
            order.refresh_from_db()
            self.assertTrue(order.awaits_stripe_payment)

            retrieve.return_value = SimpleNamespace(**self.session_data(order))
            self.assertContains(self.client.get(order_url), 'Order progress')
            self.assertContains(self.client.get(order_url), 'Paid')

        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.PAID)
        self.assertEqual(self.client.session['cart'], {str(mouse.pk): {'quantity': 1}})

    def test_webhook_requires_signature_and_exact_amount(self):
        order, _ = self.start_payment()
        event_type = 'checkout.session.completed'
        self.assertEqual(self.webhook(order, event_type, signed=False).status_code, 400)
        self.assertEqual(self.webhook(order, event_type, amount_total=1699).status_code, 200)
        order.refresh_from_db()
        self.assertTrue(order.awaits_stripe_payment)

        for _ in range(2):
            self.assertEqual(self.webhook(order, event_type).status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.PAID)
        self.mug.refresh_from_db()
        self.assertEqual(self.mug.stock, self.initial_stock - 2)

    def test_expired_checkout_releases_stock_once_and_preserves_cart(self):
        order, _ = self.start_payment()
        for _ in range(2):
            response = self.webhook(order, 'checkout.session.expired', status='expired', payment_status='unpaid')
            self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.EXPIRED)
        self.mug.refresh_from_db()
        self.assertEqual(self.mug.stock, self.initial_stock)
        self.assertEqual(self.client.session['cart'][str(self.mug.pk)]['quantity'], 2)
        self.assertContains(self.client.get(self.checkout_url), 'Pay by card with Stripe')

    def test_only_the_customer_can_cancel_an_open_payment(self):
        order, _ = self.start_payment()
        cancel_url = reverse('store:cancel_stripe_payment', args=[order.pk])
        other_customer = Client()
        other_customer.force_login(get_user_model().objects.create_user(username='other-shopper'))
        self.assertEqual(other_customer.post(cancel_url).status_code, 404)
        self.assertEqual(self.client.get(cancel_url).status_code, 405)

        with patch('store.views.stripe_sessions') as get_sessions:
            expire = get_sessions.return_value.expire
            expire.return_value = SimpleNamespace(**self.session_data(order, status='expired', payment_status='unpaid'))
            self.assertRedirects(self.client.post(cancel_url), reverse('store:order_success', args=[order.pk]))
            expire.assert_called_once_with(self.session_id)
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.EXPIRED)

    def test_failed_stripe_redirect_rolls_back_order_and_stock(self):
        with patch('store.views.create_stripe_session', side_effect=stripe.APIConnectionError('Timeout')):
            response = self.client.post(self.checkout_url, self.delivery)
        self.assertContains(response, 'Stripe is temporarily unavailable.')
        self.assertFalse(Order.objects.exists())
        self.mug.refresh_from_db()
        self.assertEqual(self.mug.stock, self.initial_stock)
        self.assertIn('cart', self.client.session)


class CalderProductTests(TestCase):
    def setUp(self):
        self.calder_url = reverse('store:product_detail', args=['calder-3-seat-sofa'])

    def test_variant_add_uses_the_store_cart_and_keeps_demo_items_to_one_set(self):
        config = self.client.get(self.calder_url).context['pdp_config']
        self.assertEqual(config['cartCount'], 2)
        self.assertEqual(self.client.get(self.calder_url).context['pdp_config']['cartCount'], 2)
        navy = config['variants']['navy']
        self.assertEqual(self.client.get(navy['href']).context['pdp_config']['initialColor'], 'navy')

        response = self.client.post(navy['addUrl'], {'quantity': 3}, headers={'Accept': 'application/json'})
        self.assertEqual(response.json(), {'cartCount': 5})
        cart = self.client.get(config['links']['cart']).context['cart_items']
        self.assertEqual(cart[-1]['product'].slug, 'calder-3-seat-sofa-navy')
        self.assertEqual(cart[-1]['quantity'], 3)

    def test_existing_cart_is_preserved_and_variants_share_a_wishlist_entry(self):
        chair = Product.objects.get(slug='rowan-lounge-chair')
        self.client.post(reverse('store:cart_add', args=[chair.pk]))

        config = self.client.get(self.calder_url).context['pdp_config']
        self.assertEqual(config['cartCount'], 1)
        response = self.client.post(config['wishlistUpdateUrl'], {'saved': '1'}, headers={'Accept': 'application/json'})
        self.assertEqual(response.json(), {'saved': True})
        self.assertTrue(self.client.get(config['variants']['brown']['href']).context['pdp_config']['saved'])

    def test_newsletter_validates_email_and_keeps_one_subscription_per_address(self):
        url = reverse('store:newsletter_subscribe')
        self.assertEqual(self.client.post(url, {'email': 'invalid'}).status_code, 400)
        self.assertEqual(self.client.post(url, {'email': 'Shopper@example.com'}).status_code, 200)
        self.assertEqual(self.client.post(url, {'email': 'shopper@example.com'}).status_code, 200)
        self.assertEqual(list(NewsletterSubscriber.objects.values_list('email', flat=True)), ['shopper@example.com'])
