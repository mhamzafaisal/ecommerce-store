# Nookspan

Full Stack Development Internship - Task 1

A Django storefront for home and tech essentials. Customers can search and filter the catalog, save products to a session wishlist, pay by card or on delivery, and follow their orders.

## Run locally

Run these commands in your activated virtual environment. Use Node.js 20 or later to build the React product page.

```sh
python -m pip install -r requirements.txt
npm ci
npm run build
python manage.py migrate
python manage.py seed_store
python manage.py runserver
```

Open [the storefront](http://127.0.0.1:8000/) or [the Calder sofa page](http://127.0.0.1:8000/product/calder-3-seat-sofa/). The migrations add the original furniture catalog, and the seed command fills in missing sample products, including the new furniture and décor. New guests start their first Calder visit with two sample products in their session cart. Use `npm run watch` to rebuild the page while editing the React source. Store staff can manage products, upload photos, view newsletter signups, and update order statuses at [Django admin](http://127.0.0.1:8000/admin/).

## Stripe Checkout

Nookspan charges card payments in USD through Stripe Checkout. For local testing, install the Stripe CLI, run `stripe login`, and start the webhook forwarder in its own terminal.

```sh
stripe listen --events checkout.session.completed,checkout.session.expired --forward-to http://127.0.0.1:8000/checkout/stripe/webhook/
```

Set the test-mode secret key from the Stripe Dashboard and the signing secret printed by the CLI in the PowerShell terminal that runs Django.

```powershell
$env:STRIPE_SECRET_KEY = 'sk_test_...'
$env:STRIPE_WEBHOOK_SECRET = 'whsec_...'
python manage.py runserver
```

Add an item to the cart, sign in, fill out delivery details, and choose **Pay by card with Stripe**. Use `4242 4242 4242 4242`, a future expiry date, and any three-digit CVC. Stripe payment status appears on the order page and in Django admin. Checkout sessions expire after 35 minutes. The store releases reserved stock when Stripe confirms cancellation or expiry.

For a hosted store, register `/checkout/stripe/webhook/` under the store's public HTTPS URL in Stripe and subscribe to the same two events. Set the API key and webhook signing secret for the same Stripe mode on the server. Pay on delivery is available with or without Stripe credentials. [Stripe CLI](https://docs.stripe.com/stripe-cli) · [Stripe testing](https://docs.stripe.com/testing)

## Image and font credits

- Unsplash photography for the hero, collections, and four sample products. [License](https://unsplash.com/license) · [Hero and throw blanket](https://images.unsplash.com/photo-1600210492486-724fe5c67fb0) · [Electronics collection](https://images.unsplash.com/photo-1518455027359-f3f8164ba6bd) · [Home collection](https://images.unsplash.com/photo-1616486338812-3dadae4b4ace) · [Mug](https://images.unsplash.com/photo-1514228742587-6b1558fcca3d) · [Mouse](https://images.unsplash.com/photo-1527814050087-3793815479db) · [Speaker](https://images.unsplash.com/photo-1608043152269-423dbba4e7e1)
- Original product render for the sample USB-C charging cable.
- Unsplash furniture photography by Lucas de Moura, Clay Banks, Jubéo Hernandez, Alexandra Leru, and Megan Bucknall. The Calder gallery uses crops and upholstery color previews of the sofa photograph. [Calder](https://unsplash.com/photos/a-brown-leather-couch-sitting-in-a-living-room-next-to-a-potted-plant-uNZpPRPEnY4) · [Rowan](https://unsplash.com/photos/a-chair-and-a-small-table-in-a-room-Y9iAaT2my2I) · [Arden](https://unsplash.com/photos/flowers-and-book-sit-on-a-wooden-table-RXNxErMx3_g) · [Ellis](https://unsplash.com/photos/a-wooden-table-with-a-bowl-on-top-of-it-WB1y_6pAD6A) · [Haven](https://unsplash.com/photos/brown-woven-basket-on-gray-ottoman-mSSycYEYYZI)
- Unsplash photography for the expanded catalog. [Alder by Behnam Norouzi](https://unsplash.com/photos/black-padded-brown-wooden-armchair-phXwnWWz-BM) · [Briar by personalgraphic.com](https://unsplash.com/photos/a-brown-leather-couch-sitting-on-top-of-a-white-floor-4Co4l84sJWg) · [Dune by Sergej](https://unsplash.com/photos/white-tufted-square-ottoman-on-a-paved-surface-wyW6Ea_bQrk) · [Ember by Martin Péchy](https://unsplash.com/photos/brown-leather-2-seat-sofa-bpg-ngqrPc8) · [Porto by Joey Banks](https://unsplash.com/photos/brown-leather-sofa-LCZ1kO0Jjzs) · [Sol by aurélie sgnl](https://unsplash.com/photos/elegant-round-coffee-table-with-books-and-warm-lighting-_o8q9oNwfOg)
- Bricolage Grotesque and DM Sans under the SIL Open Font License. [Bricolage Grotesque license](store/static/store/fonts/bricolage-grotesque-ofl.txt), [DM Sans license](store/static/store/fonts/dm-sans-ofl.txt).
- Inter Variable under the SIL Open Font License. [Inter license](https://rsms.me/inter/LICENSE.txt)
