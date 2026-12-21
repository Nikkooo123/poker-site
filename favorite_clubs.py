"""Stable, account-scoped club bookmarks independent of short-lived table IDs."""
import hashlib
import json
import re
import unicodedata
from html import escape

NETWORKS = {'clubgg', 'pokerbros', 'pppoker', 'xpoker', 'unknown'}


def club_record(source):
    name = str(source.get('club_name') or source.get('club') or '').strip()[:120]
    if not name or name == '***':
        return None
    network = re.sub(r'[^a-z0-9]', '', str(source.get('network') or source.get('application') or source.get('platform') or '').lower())
    network = network if network in NETWORKS else 'unknown'
    linked = source.get('club_subscription_id') or source.get('subscription_id')
    try:
        linked = int(linked)
    except (TypeError, ValueError):
        linked = 0
    normalized = ' '.join(unicodedata.normalize('NFKC', name).casefold().split())
    key = 'club:' + str(linked) if linked > 0 else 'legacy:' + hashlib.sha256((network + '\0' + normalized).encode()).hexdigest()
    return dict(key=key, name=name, network=network)


def normalize_favorite_clubs(value):
    if not isinstance(value, list) or len(value) > 100:
        raise ValueError('Choose up to 100 clubs per list.')
    result, seen = [], set()
    for item in value:
        if not isinstance(item, dict) or set(item) != {'key', 'name', 'network'}:
            raise ValueError('Invalid favorite club.')
        key, name, network = item['key'], item['name'], item['network']
        if not isinstance(key, str) or not re.fullmatch(r'(?:club:[1-9][0-9]{0,18}|legacy:[a-f0-9]{64})', key):
            raise ValueError('Invalid club identifier.')
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 120 or not all(c.isprintable() for c in name):
            raise ValueError('Invalid club name.')
        if not isinstance(network, str) or network not in NETWORKS or key in seen:
            raise ValueError('Invalid or duplicate club.')
        seen.add(key)
        result.append(dict(key=key, name=name.strip(), network=network))
    return result


def club_catalogue(tables, clubs=()):
    records = {}
    for source in [*tables, *clubs]:
        record = club_record(source)
        if record:
            records[record['key']] = record
    return sorted(records.values(), key=lambda x: (x['name'].casefold(), x['network'], x['key']))


def catalogue_attribute(records):
    return escape(json.dumps(records, ensure_ascii=True), quote=True)
