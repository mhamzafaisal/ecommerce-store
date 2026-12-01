CALDER_SLUG = 'calder-3-seat-sofa'
CALDER_COLORS = ('cognac', 'brown', 'black', 'beige', 'navy')
CALDER_VARIANTS = {
    color: CALDER_SLUG if color == 'cognac' else f'{CALDER_SLUG}-{color}'
    for color in CALDER_COLORS
}
CALDER_HIDDEN_SLUGS = tuple(slug for slug in CALDER_VARIANTS.values() if slug != CALDER_SLUG)
RELATED_FURNITURE = ('rowan-lounge-chair', 'arden-coffee-table', 'ellis-side-table', 'haven-ottoman')
DEMO_CART_PRODUCTS = ('ellis-side-table', 'haven-ottoman')
