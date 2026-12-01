from django.core.management.base import BaseCommand
from django.db import transaction

from store.models import Category, Product


SAMPLE_CATALOG = {
    'electronics': (
        'Electronics',
        [
            ('usb-c-charging-cable', 'USB-C Charging Cable', 'A braided one-meter USB-C charging cable.', '9.99', 30),
            ('wireless-mouse', 'Wireless Mouse', 'A compact wireless mouse with a USB receiver.', '19.99', 18),
            ('portable-bluetooth-speaker', 'Portable Bluetooth Speaker', 'A portable speaker with Bluetooth connectivity.', '34.99', 12),
        ],
    ),
    'home-and-living': (
        'Home & Living',
        [
            ('ceramic-mug', 'Ceramic Mug', 'A 350 mL ceramic mug with a glazed finish.', '8.50', 24),
            ('cotton-throw-blanket', 'Cotton Throw Blanket', 'A lightweight woven cotton throw blanket.', '29.00', 10),
            (
                'porto-oval-wall-mirror', 'Porto Oval Wall Mirror',
                'A slim black frame and tall oval shape for an entryway, bedroom, or living room.',
                '89.00', 18,
            ),
        ],
    ),
    'living-room': (
        'Living Room',
        [
            (
                'sol-brass-drum-table', 'Sol Brass Drum Table',
                'A low, round coffee table with a warm brass finish and space for books and trays.',
                '329.00', 10,
            ),
            (
                'dune-tufted-ottoman', 'Dune Tufted Ottoman',
                'A square ottoman with nine tufted cushions and off-white upholstery.',
                '245.00', 14,
            ),
            (
                'alder-bentwood-lounge-chair', 'Alder Bentwood Lounge Chair',
                'A curved wood frame supports a padded charcoal seat and a high back.',
                '379.00', 12,
            ),
        ],
    ),
    'sofas': (
        'Sofas',
        [
            (
                'briar-tufted-sofa', 'Briar Tufted Sofa',
                'Warm brown leather, button tufting, and two bolster cushions on tapered legs.',
                '1049.00', 8,
            ),
            (
                'ember-leather-loveseat', 'Ember Leather Loveseat',
                'A two-seat sofa with rust-toned leather, low arms, and a slender metal base.',
                '899.00', 9,
            ),
        ],
    ),
}


class Command(BaseCommand):
    help = 'Add any missing sample storefront products.'

    @transaction.atomic
    def handle(self, *args, **options):
        created_count = 0
        for slug, (category_name, products) in SAMPLE_CATALOG.items():
            category, _ = Category.objects.get_or_create(slug=slug, defaults={'name': category_name})
            for product_slug, name, description, price, stock in products:
                _, created = Product.objects.get_or_create(
                    slug=product_slug,
                    defaults={
                        'category': category,
                        'name': name,
                        'description': description,
                        'price': price,
                        'stock': stock,
                    },
                )
                created_count += created

        self.stdout.write(self.style.SUCCESS(f'Added {created_count} sample products.'))
