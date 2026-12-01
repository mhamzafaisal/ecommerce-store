# Nookspan

A Django storefront for furniture, home goods, and tech accessories, built for Task 1 of a Full Stack Development Internship.

![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Django 6.1.3](https://img.shields.io/badge/Django-6.1.3-092E20?logo=django&logoColor=white)

## Live Demo

[Open the live storefront](YOUR_LIVE_LINK)

## Features

- Browse a paginated catalog with search, category and in-stock filters, and sorting by price, name, or newest.
- View product details and related items. The Calder sofa page includes an interactive gallery and color selection.
- Add, remove, and update items in a session-based cart, and save products to a session-based wishlist.
- Register, sign in, and sign out using Django authentication.
- Check out with pay on delivery or Stripe Checkout for card payments. Creating an order reduces available stock. Stripe cancellation or expiry releases reserved stock.
- View past orders and their status from a signed-in account.
- Subscribe to the newsletter by email. Staff can manage signups, categories, products, inventory, and orders in Django admin.

## Tech Stack

| Layer | Tools |
| --- | --- |
| Backend | Python, Django 6.1.3 |
| Database | SQLite |
| Storefront | Django templates, HTML, CSS, JavaScript |
| Calder sofa page | React, Tailwind CSS |
| Frontend build | Node.js, npm, Vite |
| Payments | Stripe Checkout |
| Product image uploads | Pillow |

## Screenshots

The gallery is pending screenshots in `screenshots/`.

## Project Structure

```text
ecommerce-store/
├── config/                  # Django settings, root URLs, and application entry points
├── frontend/                # React and CSS source for the Calder sofa page
├── store/                   # Django storefront app
│   ├── management/commands/ # Sample catalog seed command
│   ├── migrations/          # Database schema and initial furniture catalog
│   ├── static/store/        # Styles, JavaScript, images, and fonts
│   ├── templates/store/     # Storefront and account templates
│   ├── templatetags/        # Product image template helpers
│   ├── admin.py             # Admin configuration
│   ├── cart.py              # Session cart
│   ├── forms.py             # Registration and checkout forms
│   ├── models.py            # Store database models
│   ├── payments.py          # Stripe sessions and payment status updates
│   ├── tests.py             # Storefront and checkout tests
│   ├── urls.py              # Storefront routes
│   ├── views.py             # Storefront request handlers
│   └── wishlist.py          # Session wishlist
├── build.sh                 # Render build script
├── manage.py
├── package.json
├── package-lock.json
├── requirements.txt
├── tailwind.config.js
├── vite.config.js
└── README.md
```

## Database Models

| Model | Fields | Purpose |
| --- | --- | --- |
| `Category` | `id`, `name`, `slug` | Groups products by category. |
| `Product` | `id`, `category`, `name`, `slug`, `description`, `price`, `image`, `stock`, `created_at` | Stores catalog details, an optional photo, and available stock. |
| `NewsletterSubscriber` | `id`, `email`, `subscribed_at` | Records newsletter signups with unique email addresses. |
| `Order` | `id`, `user`, `full_name`, `address`, `phone`, `status`, `payment_method`, `payment_status`, `checkout_token`, `stripe_session_id`, `created_at` | Links delivery and payment details to Django's built-in `User` model. |
| `OrderItem` | `id`, `order`, `product`, `price`, `quantity` | Records each product, its unit price at checkout, and the quantity ordered. |

## Installation and Setup

Install Git, Python 3.12 or later, and Node.js 22 or later. The frontend build is required for the Calder sofa page.

### Windows PowerShell

```powershell
git clone https://github.com/mhamzafaisal/ecommerce-store.git
cd ecommerce-store
py -3 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
npm.cmd run build
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py seed_store
.\venv\Scripts\python.exe manage.py runserver
```

### macOS and Linux

```sh
git clone https://github.com/mhamzafaisal/ecommerce-store.git
cd ecommerce-store
python3 -m venv venv
. venv/bin/activate
python -m pip install -r requirements.txt
npm ci
npm run build
python manage.py migrate
python manage.py seed_store
python manage.py runserver
```

The migrations add the original furniture catalog, and `seed_store` adds missing sample products. A new guest's first visit to the Calder sofa page can add sample items to the session cart. [Local storefront](http://127.0.0.1:8000/) · [Calder sofa page](http://127.0.0.1:8000/product/calder-3-seat-sofa/)

### Test Stripe Checkout locally

Pay on delivery works with the default setup. To test card payments in USD, install the Stripe CLI and start the webhook forwarder in a separate terminal. [Stripe CLI](https://docs.stripe.com/stripe-cli)

```sh
stripe login
stripe listen --events checkout.session.completed,checkout.session.expired --forward-to http://127.0.0.1:8000/checkout/stripe/webhook/
```

Stop the Django development server. Set the test-mode API key from the Stripe Dashboard and the signing secret from the CLI in the terminal that runs Django.

**Windows PowerShell**

```powershell
$env:STRIPE_SECRET_KEY = 'sk_test_...'
$env:STRIPE_WEBHOOK_SECRET = 'whsec_...'
.\venv\Scripts\python.exe manage.py runserver
```

**macOS and Linux**

```sh
. venv/bin/activate
export STRIPE_SECRET_KEY='sk_test_...'
export STRIPE_WEBHOOK_SECRET='whsec_...'
python manage.py runserver
```

Add an item to the cart, sign in, enter delivery details, and choose **Pay by card with Stripe**. Use `4242 4242 4242 4242`, a future expiry date, and any three-digit CVC. Stripe payment status appears on the order page and in Django admin. [Stripe testing](https://docs.stripe.com/testing)

For hosted card payments, register `/checkout/stripe/webhook/` under the store's public HTTPS URL and subscribe to the two events above. Set both Stripe environment variables using credentials for the same Stripe mode.

## Create an Admin User

Open a second terminal at the repository root and create a superuser.

**Windows PowerShell**

```powershell
.\venv\Scripts\python.exe manage.py createsuperuser
```

**macOS and Linux**

```sh
./venv/bin/python manage.py createsuperuser
```

Enter a username, email address, and password, then sign in with the new account. [Local Django admin](http://127.0.0.1:8000/admin/)

## Image and Font Credits

- Unsplash photography for the hero, collections, and four sample products. [License](https://unsplash.com/license) · [Hero and throw blanket](https://images.unsplash.com/photo-1600210492486-724fe5c67fb0) · [Electronics collection](https://images.unsplash.com/photo-1518455027359-f3f8164ba6bd) · [Home collection](https://images.unsplash.com/photo-1616486338812-3dadae4b4ace) · [Mug](https://images.unsplash.com/photo-1514228742587-6b1558fcca3d) · [Mouse](https://images.unsplash.com/photo-1527814050087-3793815479db) · [Speaker](https://images.unsplash.com/photo-1608043152269-423dbba4e7e1)
- Original product render for the sample USB-C charging cable.
- Unsplash furniture photography by Lucas de Moura, Clay Banks, Jubéo Hernandez, Alexandra Leru, and Megan Bucknall. The Calder gallery uses crops and upholstery color previews of the sofa photograph. [Calder](https://unsplash.com/photos/a-brown-leather-couch-sitting-in-a-living-room-next-to-a-potted-plant-uNZpPRPEnY4) · [Rowan](https://unsplash.com/photos/a-chair-and-a-small-table-in-a-room-Y9iAaT2my2I) · [Arden](https://unsplash.com/photos/flowers-and-book-sit-on-a-wooden-table-RXNxErMx3_g) · [Ellis](https://unsplash.com/photos/a-wooden-table-with-a-bowl-on-top-of-it-WB1y_6pAD6A) · [Haven](https://unsplash.com/photos/brown-woven-basket-on-gray-ottoman-mSSycYEYYZI)
- Unsplash photography for the expanded catalog. [Alder by Behnam Norouzi](https://unsplash.com/photos/black-padded-brown-wooden-armchair-phXwnWWz-BM) · [Briar by personalgraphic.com](https://unsplash.com/photos/a-brown-leather-couch-sitting-on-top-of-a-white-floor-4Co4l84sJWg) · [Dune by Sergej](https://unsplash.com/photos/white-tufted-square-ottoman-on-a-paved-surface-wyW6Ea_bQrk) · [Ember by Martin Péchy](https://unsplash.com/photos/brown-leather-2-seat-sofa-bpg-ngqrPc8) · [Porto by Joey Banks](https://unsplash.com/photos/brown-leather-sofa-LCZ1kO0Jjzs) · [Sol by aurélie sgnl](https://unsplash.com/photos/elegant-round-coffee-table-with-books-and-warm-lighting-_o8q9oNwfOg)
- Bricolage Grotesque and DM Sans under the SIL Open Font License. [Bricolage Grotesque license](store/static/store/fonts/bricolage-grotesque-ofl.txt), [DM Sans license](store/static/store/fonts/dm-sans-ofl.txt).
- Inter Variable under the SIL Open Font License. [Inter license](https://rsms.me/inter/LICENSE.txt)

## Future Improvements

- Use PostgreSQL for persistent hosted data and backups.
- Send order confirmation and shipping update emails.
- Save wishlists to user accounts for access across devices.

## Author

Hamza Faisal · [GitHub](https://github.com/mhamzafaisal)
