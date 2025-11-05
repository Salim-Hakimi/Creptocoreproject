# Crypto Core Backend API

Django REST Framework backend for Crypto Core cryptocurrency platform.

## Features

- **Authentication**: JWT-based authentication with user registration/login
- **Wallet Management**: Multi-asset wallet with transaction history
- **Market Data**: Real-time cryptocurrency prices with WebSocket support
- **Converter**: Currency conversion with quotes and expiration
- **P2P Trading**: Peer-to-peer trading marketplace
- **API Documentation**: Swagger/OpenAPI documentation

## Setup

### Prerequisites

- Python 3.9+
- PostgreSQL
- Redis (optional - for WebSocket and Celery)

**برای راهنمای کامل تست و اجرا، فایل `TESTING.md` را ببینید.**

### Installation

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create `.env` file from `.env.example`:
```bash
cp .env.example .env
```

4. Update `.env` with your database and Redis credentials.

5. Run migrations:
```bash
python manage.py migrate
```

6. Create superuser:
```bash
python manage.py createsuperuser
```

7. Run server:
```bash
python manage.py runserver

### ETL: Import existing MySQL data into Postgres

Prerequisites:
- MySQL running with the legacy schema/data (e.g., `crypto_core_platform`)
- Update Postgres settings in `.env`

Install dependencies (already in requirements): `mysqlclient`.

Run the importer:
```bash
python manage.py import_mysql \
  --host 127.0.0.1 --port 3306 \
  --user root --password YOUR_PASS \
  --db crypto_core_platform
```

What it imports now:
- crypto_assets → market.Cryptocurrency
- price_history (last 10k rows) → market.PriceHistory
- conversion_rates → market.ConversionRate

Notes:
- User accounts/passwords are NOT migrated yet (password hashing differs). Plan: force reset or write a dedicated users ETL.
- Wallets/transactions/P2P can be added similarly once target models are finalized.

Optional flags to import more entities (best-effort mapping):
```bash
# Include users (passwords set unusable), wallets, transactions, and p2p
python manage.py import_mysql \
  --host 127.0.0.1 --port 3306 \
  --user root --password YOUR_PASS \
  --db crypto_core_platform \
  --include-users --include-wallets --include-transactions --include-p2p
```
Limitations:
- Users: passwords unusable (set reset flow later)
- P2P trades: offer linkage may be missing if legacy IDs don't match
- Transactions: type/status mapped ساده به enumهای موجود
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register/` - Register new user
- `POST /api/v1/auth/login/` - User login
- `POST /api/v1/auth/token/refresh/` - Refresh JWT token
- `GET /api/v1/auth/profile/` - Get user profile

### Wallet
- `GET /api/v1/wallet/wallets/` - List user wallets
- `GET /api/v1/wallet/wallets/{id}/` - Get wallet details
- `GET /api/v1/wallet/wallets/total_balance/` - Get total balance
- `GET /api/v1/wallet/transactions/` - List transactions

### Market
- `GET /api/v1/market/cryptocurrencies/` - List cryptocurrencies
- `GET /api/v1/market/cryptocurrencies/{id}/` - Get cryptocurrency details
- `GET /api/v1/market/cryptocurrencies/{id}/price_history/` - Get price history

### Converter
- `POST /api/v1/converter/quote/` - Create conversion quote
- `POST /api/v1/converter/execute/` - Execute conversion

### P2P
- `GET /api/v1/p2p/offers/` - List P2P offers
- `POST /api/v1/p2p/offers/` - Create P2P offer
- `POST /api/v1/p2p/offers/{id}/buy/` - Start P2P trade
- `GET /api/v1/p2p/trades/` - List P2P trades

## API Documentation

Visit `http://localhost:8000/api/docs/` for Swagger UI documentation.

## WebSocket

Real-time price updates available at:
- `ws://localhost:8000/ws/market/prices/`

## Celery Tasks

Start Celery worker:
```bash
celery -A cryptocore worker -l info
```

Start Celery beat (for scheduled tasks):
```bash
celery -A cryptocore beat -l info
```

## Development

Run tests:
```bash
pytest
```

## Production Deployment

1. Set `DEBUG=False` in `.env`
2. Update `ALLOWED_HOSTS` with your domain
3. Configure PostgreSQL and Redis for production
4. Use Gunicorn for WSGI and Daphne for ASGI
5. Set up Nginx as reverse proxy
6. Configure SSL certificates

