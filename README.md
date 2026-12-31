# Farm Fresh Agriculture

A complete Django full-stack fruit e-commerce website for authenticated and guest customers.

## Features

- Responsive Bootstrap 5 storefront
- Product search, category and price filters, sorting, pagination
- Guest session cart and authenticated database cart
- Checkout with COD and Razorpay test-mode payment
- Server-side signature verification
- Stock-safe checkout transactions
- Customer registration, profile, order history and cancellation
- Staff business dashboard and customized Django Admin
- Contact enquiries and configurable WhatsApp enquiry link
- English, Hindi and Marathi language selector

## Requirements

- Python 3.12+
- SQLite (development) or PostgreSQL (production)

## Installation

```powershell
cd D:\colleges\Engg\4thsem\web\pravin_
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_farm
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. Django Admin is available at `http://127.0.0.1:8000/admin/`.

## Environment configuration

Set values in `.env` or your process environment:

- `DJANGO_SECRET_KEY`: a strong unique secret
- `DJANGO_DEBUG`: `True` for development
- `DJANGO_ALLOWED_HOSTS`: comma-separated hosts
- `RAZORPAY_KEY_ID`: Razorpay test key ID
- `RAZORPAY_KEY_SECRET`: Razorpay test key secret
- `WHATSAPP_PHONE`: full international number without `+` or spaces
- email settings: SMTP host, port, credentials and TLS

The default email backend prints emails to the terminal. Never commit `.env` or payment credentials.

## Razorpay

1. Create a Razorpay test account and obtain test API credentials.
2. Put the credentials in `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET`.
3. Select **Razorpay Online Payment** at checkout.
4. Use Razorpay test cards or test UPI credentials.
5. The backend verifies `razorpay_signature` before setting payment status to paid.

## Products

The `seed_farm` command creates the twelve requested fruit names and no invented prices. Open Django Admin, edit each product, upload images, set real prices and stock, and publish its status.

## Validation

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py check
python manage.py test
python manage.py runserver
```
