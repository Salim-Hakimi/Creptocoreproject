# راهنمای تست و اجرای پروژه Crypto Core Backend

## پیش‌نیازها

### 1. نصب PostgreSQL
- دانلود و نصب PostgreSQL از https://www.postgresql.org/download/
- ساخت دیتابیس:
```sql
CREATE DATABASE cryptocore;
CREATE USER postgres WITH PASSWORD 'postgres';
GRANT ALL PRIVILEGES ON DATABASE cryptocore TO postgres;
```

### 2. نصب Redis (اختیاری - برای WebSocket و Celery)
- دانلود از https://redis.io/download
- یا با Docker: `docker run -d -p 6379:6379 redis`

### 3. نصب Python dependencies
```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

pip install -r requirements.txt
```

## تنظیمات اولیه

### 1. ایجاد فایل `.env`
```bash
cp .env.example .env
```

### 2. ویرایش `.env`:
```env
SECRET_KEY=your-secret-key-here-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=cryptocore
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

REDIS_URL=redis://localhost:6379/0
REDIS_HOST=localhost
REDIS_PORT=6379

CORS_ALLOWED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
```

## اجرای Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

## ایجاد Superuser

```bash
python manage.py createsuperuser
# Username: admin
# Email: admin@example.com
# Password: (your choice)
```

## اجرای سرور

```bash
python manage.py runserver
```

بعد از اجرا، سرور در `http://localhost:8000` در دسترس است.

## تست API

### 1. مستندات Swagger
- باز کردن: `http://localhost:8000/api/docs/`

### 2. تست Endpoints با curl یا Postman

#### ثبت‌نام کاربر جدید:
```bash
curl -X POST http://localhost:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123",
    "password_confirm": "testpass123"
  }'
```

#### لاگین:
```bash
curl -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "testpass123"
  }'
```

#### دریافت لیست ارزها (بدون نیاز به احراز هویت):
```bash
curl http://localhost:8000/api/v1/market/cryptocurrencies/
```

#### دریافت لیست wallets (نیاز به JWT):
```bash
curl http://localhost:8000/api/v1/wallet/wallets/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## ETL: Import از MySQL (اختیاری)

اگر دیتابیس MySQL قدیمی دارید:

### 1. فقط Market Data (crypto_assets, price_history, conversion_rates):
```bash
python manage.py import_mysql \
  --host 127.0.0.1 \
  --port 3306 \
  --user root \
  --password YOUR_MYSQL_PASSWORD \
  --db crypto_core_platform
```

### 2. Import کامل (users, wallets, transactions, P2P):
```bash
python manage.py import_mysql \
  --host 127.0.0.1 \
  --port 3306 \
  --user root \
  --password YOUR_MYSQL_PASSWORD \
  --db crypto_core_platform \
  --include-users \
  --include-wallets \
  --include-transactions \
  --include-p2p
```

**نکته**: پسوردهای کاربران import شده غیرقابل استفاده هستند. باید reset شوند.

## تست Admin Panel

1. باز کردن: `http://localhost:8000/admin/`
2. لاگین با superuser که ساختید
3. می‌توانید مدل‌ها را مدیریت کنید

## مشکلات رایج

### خطای `ModuleNotFoundError: No module named 'MySQLdb'`
```bash
# Windows:
pip install mysqlclient
# یا اگر خطا داد:
pip install --only-binary :all: mysqlclient

# Linux:
sudo apt-get install python3-dev default-libmysqlclient-dev
pip install mysqlclient
```

### خطای اتصال به PostgreSQL
- بررسی کنید PostgreSQL در حال اجرا است
- بررسی کنید تنظیمات `.env` درست است
- تست اتصال:
```bash
psql -U postgres -d cryptocore -h localhost
```

### خطای CORS
- بررسی کنید `CORS_ALLOWED_ORIGINS` در `.env` شامل origin فرانت‌اند است

## مراحل بعدی

1. تست تمام endpoints با Postman/Insomnia
2. اتصال فرانت‌اند به API
3. تست WebSocket برای قیمت‌های real-time
4. تنظیم Celery برای background tasks

## دستورات مفید

```bash
# ساخت migrations جدید
python manage.py makemigrations

# اجرای migrations
python manage.py migrate

# ساخت superuser
python manage.py createsuperuser

# اجرای shell Django
python manage.py shell

# بررسی URL patterns
python manage.py show_urls  # اگر نصب شده باشد
```

