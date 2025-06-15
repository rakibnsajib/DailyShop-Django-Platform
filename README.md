# Daily Shop Backend (Django + DRF)

[![Django](https://img.shields.io/badge/Django-5.1-0b4b33?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/DRF-3.x-9b1c1c?logo=django&logoColor=white)](https://www.django-rest-framework.org/)
[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-1f2a44.svg)](LICENSE)

A production-style REST API backend for Daily Shop. It covers catalog management, customer auth, cart + checkout flow, order tracking, and payment integrations (Stripe and PayPal).

## Features

- Product + category management (admin only)
- JWT authentication + profile management
- Storefront UI with catalog, cart, wishlist, and account pages
- Shopping cart and checkout flow
- Orders and shipping status tracking
- Stripe PaymentIntent + webhook handling
- PayPal order create + capture flow
- OpenAPI schema + Swagger UI

## Tech Stack

- Django 5 + Django REST Framework
- JWT auth via SimpleJWT
- OAuth-ready via django-allauth + dj-rest-auth
- Stripe + PayPal (REST API) integrations
- SQLite by default (PostgreSQL-ready)

## Getting Started

### 1) Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3) Configure environment variables

```powershell
Copy-Item .env.example .env
```

Edit `.env` as needed.

### 4) Run migrations and create an admin user

```powershell
python manage.py migrate
python manage.py createsuperuser
```

### 5) Start the server

```powershell
python manage.py runserver
```

- Admin: `http://127.0.0.1:8000/admin/`
- Storefront: `http://127.0.0.1:8000/`
- Login/Register: `http://127.0.0.1:8000/login/`
- API docs: `http://127.0.0.1:8000/api/docs/`

## Screenshots

![Screenshot 1](screenshots/Screenshot%201.png)
![Screenshot 2](screenshots/Screenshot%202.png)
![Screenshot 3](screenshots/Screenshot%203.png)
![Screenshot 4](screenshots/Screenshot%204.png)
![Screenshot 5](screenshots/Screenshot%205.png)
![Screenshot 6](screenshots/Screenshot%206.png)
![Screenshot 7](screenshots/Screenshot%207.png)
![Screenshot 8](screenshots/Screenshot%208.png)
![Screenshot 9](screenshots/Screenshot%209.png)

## Environment Variables

```
DEBUG=True
SECRET_KEY=change-me
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=
CORS_ALLOWED_ORIGINS=http://localhost:3000
CSRF_TRUSTED_ORIGINS=http://localhost:3000
STRIPE_SECRET_KEY=
STRIPE_WEBHOOK_SECRET=
PAYPAL_CLIENT_ID=
PAYPAL_SECRET=
PAYPAL_BASE_URL=https://api-m.sandbox.paypal.com
```

## API Overview

### Auth

- `POST /api/auth/register/` - register user
- `POST /api/auth/token/` - get JWT access/refresh
- `POST /api/auth/token/refresh/` - refresh access token
- `GET /api/auth/me/` - view profile
- `PATCH /api/auth/me/` - update profile

### Catalog

- `GET /api/catalog/categories/`
- `POST /api/catalog/categories/` (admin)
- `GET /api/catalog/products/`
- `POST /api/catalog/products/` (admin)

### Cart

- `GET /api/cart/` - view current cart
- `POST /api/cart/items/` - add item
- `PATCH /api/cart/items/{id}/` - update quantity
- `DELETE /api/cart/items/{id}/` - remove item
- `DELETE /api/cart/clear/` - clear cart

### Orders

- `POST /api/orders/checkout/` - create order from cart
- `GET /api/orders/` - list your orders
- `GET /api/orders/{id}/` - order detail
- `PATCH /api/orders/{id}/status/` (admin) - update shipping/payment state

### Payments

- `POST /api/payments/stripe/intent/` - create Stripe PaymentIntent
- `POST /api/payments/stripe/webhook/` - Stripe webhook endpoint
- `POST /api/payments/paypal/order/` - create PayPal order
- `POST /api/payments/paypal/capture/` - capture PayPal order

## OAuth (Optional)

This project is OAuth-ready via `django-allauth` + `dj-rest-auth`. To enable a provider, add its settings and client credentials. Example for Google:

```
SOCIALACCOUNT_PROVIDERS = {
    "google": {
        "SCOPE": ["profile", "email"],
        "AUTH_PARAMS": {"access_type": "online"},
    }
}
```

Then use the `dj-rest-auth` social login endpoint:

- `POST /api/oauth/social/login/`

## Notes

- Product images are stored as URLs (`image_url`) to keep deployment simple and avoid native dependencies.
- For production, add a real object storage backend and configure HTTPS + secure cookies.

## License

MIT
