from .models import Product


WISHLIST_SESSION_ID = 'wishlist'


class Wishlist:
    def __init__(self, request):
        self.session = request.session
        self.product_ids = self.session.get(WISHLIST_SESSION_ID, [])

    def set_saved(self, product, saved):
        if saved == (product.pk in self.product_ids):
            return
        if saved:
            self.product_ids.insert(0, product.pk)
        else:
            self.product_ids.remove(product.pk)
        self.session[WISHLIST_SESSION_ID] = self.product_ids

    def __iter__(self):
        products = Product.objects.select_related('category').in_bulk(self.product_ids)
        existing_ids = [product_id for product_id in self.product_ids if product_id in products]
        if existing_ids != self.product_ids:
            self.product_ids = existing_ids
            self.session[WISHLIST_SESSION_ID] = existing_ids
        return (products[product_id] for product_id in existing_ids)
