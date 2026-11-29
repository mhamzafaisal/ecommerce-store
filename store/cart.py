from decimal import Decimal

from .models import Product

CART_SESSION_ID = 'cart'


class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(CART_SESSION_ID)
        self.cart = cart if cart is not None else {}

    def add(self, product, quantity=1, override=False):
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {'quantity': 0, 'price': str(product.price)}

        item = self.cart[product_id]
        if override:
            item['quantity'] = quantity
        else:
            item['quantity'] += quantity

        item['quantity'] = min(item['quantity'], product.stock)
        if item['quantity'] <= 0:
            del self.cart[product_id]
        self.save()

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def save(self):
        self.session[CART_SESSION_ID] = self.cart

    def clear(self):
        self.cart.clear()
        self.session.pop(CART_SESSION_ID, None)

    def __iter__(self):
        products = {
            str(product.id): product
            for product in Product.objects.filter(id__in=self.cart)
        }
        missing_product_ids = self.cart.keys() - products.keys()
        if missing_product_ids:
            for product_id in missing_product_ids:
                del self.cart[product_id]
            self.save()

        for product_id, item in self.cart.items():
            price = Decimal(item['price'])
            yield {
                **item,
                'product': products[product_id],
                'price': price,
                'total_price': price * item['quantity'],
            }

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())
