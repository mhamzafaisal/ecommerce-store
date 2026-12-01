from django.conf import settings

from .cart import Cart
from .models import Category
from .wishlist import Wishlist


def storefront(request):
    return {
        'cart': Cart(request),
        'categories': Category.objects.order_by('name'),
        'store_name': settings.STORE_NAME,
        'wishlist': Wishlist(request),
    }
