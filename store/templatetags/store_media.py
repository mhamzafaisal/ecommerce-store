from django import template
from django.templatetags.static import static


register = template.Library()

PRODUCT_PHOTOS = {
    'alder-bentwood-lounge-chair',
    'arden-coffee-table',
    'briar-tufted-sofa',
    'calder-3-seat-sofa',
    'calder-3-seat-sofa-beige',
    'calder-3-seat-sofa-black',
    'calder-3-seat-sofa-brown',
    'calder-3-seat-sofa-navy',
    'ceramic-mug',
    'cotton-throw-blanket',
    'dune-tufted-ottoman',
    'ellis-side-table',
    'ember-leather-loveseat',
    'haven-ottoman',
    'portable-bluetooth-speaker',
    'porto-oval-wall-mirror',
    'rowan-lounge-chair',
    'sol-brass-drum-table',
    'usb-c-charging-cable',
    'wireless-mouse',
}

COLLECTION_PHOTOS = {
    'electronics': 'collection-electronics.webp',
    'home-and-living': 'collection-home.webp',
    'living-room': 'calder-3-seat-sofa.webp',
    'sofas': 'calder-3-seat-sofa.webp',
}


@register.simple_tag
def product_photo(product):
    if product.image:
        return product.image.url
    if product.slug in PRODUCT_PHOTOS:
        return static(f'store/images/{product.slug}.webp')
    return ''


@register.simple_tag
def collection_photo(category):
    filename = COLLECTION_PHOTOS.get(category.slug)
    return static(f'store/images/{filename}') if filename else ''
