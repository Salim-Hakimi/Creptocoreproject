"""
Management command to import data from a MySQL database into Django models (Postgres).

Usage:
    python manage.py import_mysql \
        --host 127.0.0.1 --port 3306 \
        --user root --password secret \
        --db crypto_core_platform
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from decimal import Decimal
import MySQLdb

from market.models import Cryptocurrency, PriceHistory, ConversionRate
from users.models import User
from wallet.models import Wallet, Transaction
from p2p.models import P2POffer, P2PTrade


class Command(BaseCommand):
    help = 'Import data from MySQL (crypto_assets, price_history, conversion_rates) into Postgres'

    def add_arguments(self, parser):
        parser.add_argument('--host', required=True)
        parser.add_argument('--port', type=int, default=3306)
        parser.add_argument('--user', required=True)
        parser.add_argument('--password', required=True)
        parser.add_argument('--db', required=True)
        parser.add_argument('--include-users', action='store_true', help='Import users table into Django users')
        parser.add_argument('--include-wallets', action='store_true', help='Import wallet_types/wallets into wallet.Wallet')
        parser.add_argument('--include-transactions', action='store_true', help='Import transactions into wallet.Transaction')
        parser.add_argument('--include-p2p', action='store_true', help='Import p2p_offers and p2p_orders')

    def handle(self, *args, **options):
        conn = MySQLdb.connect(
            host=options['host'],
            port=options['port'],
            user=options['user'],
            passwd=options['password'],
            db=options['db'],
            charset='utf8mb4'
        )
        self.stdout.write(self.style.SUCCESS('Connected to MySQL'))

        try:
            with conn.cursor() as cur:
                # Core market data
                self._import_crypto_assets(cur)
                self._import_price_history(cur)
                self._import_conversion_rates(cur)

                # Optional modules
                if options['include-users']:
                    self._import_users(cur)
                if options['include-wallets']:
                    self._import_wallets(cur)
                if options['include-transactions']:
                    self._import_transactions(cur)
                if options['include-p2p']:
                    self._import_p2p(cur)
        finally:
            conn.close()

        self.stdout.write(self.style.SUCCESS('Import completed successfully.'))

    @transaction.atomic
    def _import_crypto_assets(self, cur):
        self.stdout.write('Importing crypto_assets → market.Cryptocurrency ...')
        cur.execute("SELECT symbol, name, current_price, price_change_24h, market_cap, 1 AS is_active FROM crypto_assets WHERE is_active=1")
        rows = cur.fetchall()

        upserted = 0
        for symbol, name, price, change_24h, market_cap, is_active in rows:
            obj, _created = Cryptocurrency.objects.update_or_create(
                symbol=symbol,
                defaults={
                    'name': name,
                    'price': Decimal(str(price or 0)),
                    'change_24h': Decimal(str(change_24h or 0)),
                    'market_cap': Decimal(str(market_cap or 0)),
                    'is_active': bool(is_active),
                }
            )
            upserted += 1
        self.stdout.write(self.style.SUCCESS(f'Cryptocurrencies upserted: {upserted}'))

    @transaction.atomic
    def _import_price_history(self, cur):
        self.stdout.write('Importing price_history → market.PriceHistory (last 10k rows) ...')
        cur.execute("""
            SELECT ph.crypto_asset_id, ca.symbol, ph.price, ph.volume_24h, ph.timestamp
            FROM price_history ph
            JOIN crypto_assets ca ON ca.id = ph.crypto_asset_id
            ORDER BY ph.timestamp DESC
            LIMIT 10000
        """)
        rows = cur.fetchall()

        created = 0
        for _asset_id, symbol, price, volume, ts in rows:
            try:
                crypto = Cryptocurrency.objects.get(symbol=symbol)
            except Cryptocurrency.DoesNotExist:
                continue
            PriceHistory.objects.create(
                cryptocurrency=crypto,
                price=Decimal(str(price or 0)),
                volume=Decimal(str(volume or 0)),
                timestamp=ts,
            )
            created += 1
        self.stdout.write(self.style.SUCCESS(f'PriceHistory rows created: {created}'))

    @transaction.atomic
    def _import_conversion_rates(self, cur):
        self.stdout.write('Importing conversion_rates → market.ConversionRate ...')
        cur.execute("SELECT from_currency, to_currency, rate, inverse_rate, is_active, last_updated FROM conversion_rates")
        rows = cur.fetchall()

        upserted = 0
        for from_currency, to_currency, rate, inverse_rate, is_active, last_updated in rows:
            obj, _created = ConversionRate.objects.update_or_create(
                from_currency=from_currency,
                to_currency=to_currency,
                defaults={
                    'rate': Decimal(str(rate or 0)),
                    'inverse_rate': Decimal(str(inverse_rate or 0)),
                    'is_active': bool(is_active),
                    'last_updated': last_updated,
                }
            )
            upserted += 1
        self.stdout.write(self.style.SUCCESS(f'ConversionRates upserted: {upserted}'))

    @transaction.atomic
    def _import_users(self, cur):
        self.stdout.write('Importing users → users.User (passwords set unusable) ...')
        cur.execute("""
            SELECT id, username, email, phone_number, first_name, last_name, kyc_status, kyc_verified_at
            FROM users
        """)
        rows = cur.fetchall()
        created, updated = 0, 0
        for (legacy_id, username, email, phone, first_name, last_name, kyc_status, kyc_verified_at) in rows:
            if not email:
                # generate placeholder email if missing
                email = f"{username or 'user'}_{legacy_id}@import.local"
            user, was_created = User.objects.update_or_create(
                email=email,
                defaults={
                    'username': username or email.split('@')[0],
                    'phone_number': phone or '',
                    'first_name': first_name or '',
                    'last_name': last_name or '',
                    'kyc_status': (kyc_status or 'unverified') if hasattr(User, 'kyc_status') else None,
                    'kyc_verified_at': kyc_verified_at if hasattr(User, 'kyc_verified_at') else None,
                    'is_active': True,
                }
            )
            if was_created:
                user.set_unusable_password()
                user.save(update_fields=['password'])
                created += 1
            else:
                updated += 1
        self.stdout.write(self.style.SUCCESS(f'Users created: {created}, updated: {updated}'))

    @transaction.atomic
    def _import_wallets(self, cur):
        self.stdout.write('Importing wallets → wallet.Wallet ...')
        # Build wallet type map id -> currency_code
        cur.execute("SELECT id, currency_code FROM wallet_types")
        type_rows = cur.fetchall()
        type_map = {tid: code for (tid, code) in type_rows}

        # Join wallets with users and wallet_types
        cur.execute("""
            SELECT w.user_id, w.wallet_type_id, w.balance, w.locked_balance, w.available_balance
            FROM wallets w
            WHERE w.is_active = 1
        """)
        rows = cur.fetchall()
        upserted = 0
        for (user_id, wallet_type_id, balance, locked, available) in rows:
            # Resolve user by email/username migration: we assume id mapping by email/username already done
            # Here we try to find by legacy numeric id stored as part of email placeholder pattern as fallback
            # Preferably, ensure users imported before wallets.
            # This import associates by best-effort: requires same email in source and target.
            # If user not found, skip.
            cur.execute("SELECT email, username FROM users WHERE id=%s", (user_id,))
            user_row = cur.fetchone()
            if not user_row:
                continue
            email, username = user_row
            try:
                user = User.objects.get(email=email) if email else User.objects.get(username=username)
            except User.DoesNotExist:
                continue
            asset = type_map.get(wallet_type_id)
            if not asset:
                continue
            Wallet.objects.update_or_create(
                user=user, asset=asset,
                defaults={
                    'balance': Decimal(str(balance or 0)),
                    'available': Decimal(str(available or 0)),
                    'locked': Decimal(str(locked or 0)),
                }
            )
            upserted += 1
        self.stdout.write(self.style.SUCCESS(f'Wallets upserted: {upserted}'))

    @transaction.atomic
    def _import_transactions(self, cur):
        self.stdout.write('Importing transactions → wallet.Transaction ...')
        # Build transaction type map
        cur.execute("SELECT id, type_name FROM transaction_types")
        type_rows = cur.fetchall()
        type_map = {tid: name for (tid, name) in type_rows}

        # Stream a chunk (limit to 50k)
        cur.execute("""
            SELECT t.user_id, t.transaction_type_id, t.amount, t.fee, t.net_amount,
                   t.currency, t.status, t.description, t.metadata, t.created_at
            FROM transactions t
            ORDER BY t.created_at DESC
            LIMIT 50000
        """)
        rows = cur.fetchall()
        created = 0
        for (user_id, type_id, amount, fee, net_amount, currency, status, description, metadata, created_at) in rows:
            cur.execute("SELECT email, username FROM users WHERE id=%s", (user_id,))
            user_row = cur.fetchone()
            if not user_row:
                continue
            email, username = user_row
            try:
                user = User.objects.get(email=email) if email else User.objects.get(username=username)
            except User.DoesNotExist:
                continue
            ttype = type_map.get(type_id, 'transfer')
            Transaction.objects.create(
                user=user,
                transaction_type=ttype if ttype in dict(Transaction.TRANSACTION_TYPES) else 'transfer',
                asset=currency,
                amount=Decimal(str(amount or 0)),
                usd_value=Decimal(str(net_amount or 0)),
                status=status if status in dict(Transaction.STATUS_CHOICES) else 'completed',
                metadata={}
            )
            created += 1
        self.stdout.write(self.style.SUCCESS(f'Transactions created: {created}'))

    @transaction.atomic
    def _import_p2p(self, cur):
        self.stdout.write('Importing P2P offers/orders ...')
        # Offers
        cur.execute("""
            SELECT po.user_id, ca.symbol, po.price, po.min_amount, po.max_amount,
                   po.available_amount, po.payment_methods, po.status
            FROM p2p_offers po
            JOIN crypto_assets ca ON ca.id = po.crypto_asset_id
        """)
        offer_rows = cur.fetchall()
        offers_created = 0
        for (user_id, symbol, price, min_amount, max_amount, available, payment_methods, status) in offer_rows:
            cur.execute("SELECT email, username FROM users WHERE id=%s", (user_id,))
            urow = cur.fetchone()
            if not urow:
                continue
            email, username = urow
            try:
                user = User.objects.get(email=email) if email else User.objects.get(username=username)
            except User.DoesNotExist:
                continue
            method = None
            if payment_methods:
                try:
                    import json
                    arr = json.loads(payment_methods)
                    method = (arr[0] if isinstance(arr, list) and arr else None) or 'bank_transfer'
                except Exception:
                    method = 'bank_transfer'
            P2POffer.objects.create(
                user=user,
                currency=symbol,
                price=Decimal(str(price or 0)),
                limit_min=Decimal(str(min_amount or 0)),
                limit_max=Decimal(str(max_amount or 0)),
                available=Decimal(str(available or 0)),
                payment_method=method or 'bank_transfer',
                status='active' if status == 'active' else 'paused'
            )
            offers_created += 1
        self.stdout.write(self.style.SUCCESS(f'P2P offers created: {offers_created}'))

        # Orders → P2PTrade (simplified mapping)
        cur.execute("""
            SELECT buyer_id, seller_id, ca.symbol, crypto_amount, price, fiat_amount, payment_method, status
            FROM p2p_orders o
            JOIN crypto_assets ca ON ca.id = o.crypto_asset_id
        """)
        order_rows = cur.fetchall()
        trades_created = 0
        for (buyer_id, seller_id, symbol, crypto_amount, price, fiat_amount, payment_method, status) in order_rows:
            # Resolve users
            def get_user(uid):
                cur.execute("SELECT email, username FROM users WHERE id=%s", (uid,))
                ur = cur.fetchone()
                if not ur:
                    return None
                email, username = ur
                try:
                    return User.objects.get(email=email) if email else User.objects.get(username=username)
                except User.DoesNotExist:
                    return None
            buyer = get_user(buyer_id)
            seller = get_user(seller_id)
            if not buyer or not seller:
                continue
            P2PTrade.objects.create(
                offer=None,  # can't reliably link to offer without exact id mapping
                buyer=buyer,
                seller=seller,
                currency=symbol,
                amount=Decimal(str(crypto_amount or 0)),
                price=Decimal(str(price or 0)),
                total_usd=Decimal(str(fiat_amount or 0)),
                payment_method=payment_method or 'bank_transfer',
                status='completed' if status in ['completed', 'crypto_released'] else 'pending'
            )
            trades_created += 1
        self.stdout.write(self.style.SUCCESS(f'P2P trades created: {trades_created}'))


