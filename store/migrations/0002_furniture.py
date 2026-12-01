from django.db import migrations, models


def add_furniture(apps, schema_editor):
    database = schema_editor.connection.alias
    categories = apps.get_model('store', 'Category').objects.using(database)
    products = apps.get_model('store', 'Product').objects.using(database)
    living_room, _ = categories.get_or_create(slug='living-room', defaults={'name': 'Living Room'})
    sofas, _ = categories.get_or_create(slug='sofas', defaults={'name': 'Sofas'})

    for color in ('Cognac', 'Brown', 'Black', 'Beige', 'Navy'):
        slug = 'calder-3-seat-sofa'
        name = 'Calder 3-Seat Sofa'
        if color != 'Cognac':
            slug = f'{slug}-{color.lower()}'
            name = f'{name} ({color})'
        products.get_or_create(slug=slug, defaults={
            'name': name,
            'description': f'Full-grain leather in {color.lower()}, a solid wood frame, and room for three.',
            'category': sofas,
            'price': '1199.00',
            'stock': 30,
        })

    for slug, name, description, price in (
        ('rowan-lounge-chair', 'Rowan Lounge Chair', 'A low lounge chair with an open wood frame.', '549.00'),
        ('arden-coffee-table', 'Arden Coffee Table', 'A wood coffee table with a warm, natural finish.', '399.00'),
        ('ellis-side-table', 'Ellis Side Table', 'A compact table for keeping essentials close.', '229.00'),
        ('haven-ottoman', 'Haven Ottoman', 'A soft perch or footrest in a textured neutral weave.', '289.00'),
    ):
        products.get_or_create(slug=slug, defaults={
            'name': name,
            'description': description,
            'category': living_room,
            'price': price,
            'stock': 24,
        })


class Migration(migrations.Migration):
    dependencies = [('store', '0001_initial')]

    operations = [
        migrations.CreateModel(
            name='NewsletterSubscriber',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('email', models.EmailField(max_length=254, unique=True)),
                ('subscribed_at', models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.RunPython(add_furniture, migrations.RunPython.noop),
    ]
