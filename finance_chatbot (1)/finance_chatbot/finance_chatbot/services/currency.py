import datetime
import requests

from utils.json_store import load_json, save_json


CONVERSIONS_STORE_PATH = 'data/conversions.json'
LOCAL_RATES_PATH = 'data/fx_rates.json'


def _record_conversion(user, from_currency, to_currency, amount, converted, rate, timestamp_iso):
    data = load_json(CONVERSIONS_STORE_PATH)
    user_list = data.setdefault(user, [])
    user_list.append({
        'from': from_currency,
        'to': to_currency,
        'amount': amount,
        'converted': converted,
        'rate': rate,
        'timestamp': timestamp_iso,
    })
    # Keep last 10 conversions per user
    if len(user_list) > 10:
        data[user] = user_list[-10:]
    save_json(CONVERSIONS_STORE_PATH, data)


def get_last_conversions(user):
    data = load_json(CONVERSIONS_STORE_PATH)
    return data.get(user, [])[-5:]


def convert_currency(user, from_currency, to_currency, amount):
    from_c = (from_currency or '').upper()
    to_c = (to_currency or '').upper()
    if not from_c or not to_c:
        raise ValueError('Both from_currency and to_currency are required')
    if amount < 0:
        raise ValueError('Amount must be non-negative')

    converted = None
    rate = None
    timestamp_iso = datetime.datetime.utcnow().isoformat() + 'Z'
    try:
        # Use exchangerate.host (free, no API key)
        url = 'https://api.exchangerate.host/convert'
        resp = requests.get(url, params={'from': from_c, 'to': to_c, 'amount': amount}, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            if data.get('success'):
                converted = float(data.get('result', 0.0))
                rate = float(data.get('info', {}).get('rate', 0.0))
    except Exception:
        # fall back to local rates
        pass

    if converted is None or rate is None or rate == 0.0:
        # Offline fallback using local rates table (base: USD or as provided)
        rates = load_json(LOCAL_RATES_PATH) or {}
        base = rates.get('base', 'USD')
        table = rates.get('rates', {})
        if not table:
            raise RuntimeError('FX service not available and no local rates found')
        # compute cross rate
        def to_usd(val_code):
            if val_code == base:
                return 1.0
            v = table.get(val_code)
            if not v:
                raise RuntimeError('Currency not supported offline')
            return float(v)
        try:
            # If base is USD and table is rates per USD:
            usd_to_from = to_usd(from_c)
            usd_to_to = to_usd(to_c)
            # from_c -> USD -> to_c
            rate = usd_to_to / usd_to_from
            converted = float(amount) * rate
        except Exception:
            raise RuntimeError('Offline conversion failed')

    _record_conversion(user, from_c, to_c, amount, converted, rate, timestamp_iso)

    return converted, rate, timestamp_iso


