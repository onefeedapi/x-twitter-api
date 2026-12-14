"""OneFeedAPI · X (Twitter) post search · Compare replies per 1,000 views"""
import argparse
import json
from pathlib import Path
from uuid import uuid4

OP = 'x.posts.search'
FIELD = 'query'



def count(value):
    if isinstance(value, str) and value.isdecimal():
        value = int(value)
    return value if type(value) is int and value >= 0 else None


def report(items):
    seen = set()
    rows = []
    for item in items:
        post_id = str(item.get("id") or "").strip()
        if post_id:
            if post_id in seen:
                continue
            seen.add(post_id)
        metrics = item.get("metrics") or {}
        replies = count(metrics.get("comments"))
        views = count(metrics.get("views"))
        rate = round(1000 * replies / views, 2) if views and replies is not None else None
        rows.append(dict(id=post_id or None, url=item.get("url"), views=views,
                         replies=replies, replies_per_1000_views=rate))
    return sorted(rows, key=lambda r: (r["replies_per_1000_views"] is None,
                                      -(r["replies_per_1000_views"] or 0)))


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--input', type=Path, help='Saved JSON response')
    mode.add_argument('--live', metavar=FIELD, help='One paid page via the OneFeedAPI Python SDK')
    parser.add_argument('--max-price', help='Maximum USD charge for that page')
    parser.add_argument('--sort', choices=['popular', 'latest'], default='latest')
    args = parser.parse_args()
    if args.live is not None:
        if not args.max_price or not args.live.strip():
            parser.error('Provide a non-empty input and --max-price')
        from onefeedapi import OneFeedAPI, APIError
        try:
            body = OneFeedAPI().call(OP, {FIELD: args.live.strip(), 'sort': args.sort},
                                     max_price=args.max_price, idempotency_key=str(uuid4()))
        except APIError as err:
            parser.exit(1, f'HTTP {err.status} · {err.request_id} · billing {err.billing}\n')
    else:
        file = args.input or Path(__file__).with_name('sample.json')
        body = json.loads(file.read_text(encoding='utf-8'))
    items = (body.get('data') or {}).get('items')
    if not isinstance(items, list) or not all(isinstance(row, dict) for row in items):
        parser.error('Expected data.items. Check the saved response and billing receipt.')
    print(json.dumps({'source': 'live' if args.live else 'file' if args.input else 'demo',
                      'items_received': len(items), 'report': report(items),
                      'has_more': (body.get('page') or {}).get('has_more'),
                      'billing': (body.get('meta') or {}).get('billing')},
                     ensure_ascii=False, indent=2))


if __name__ == '__main__':
    run()
