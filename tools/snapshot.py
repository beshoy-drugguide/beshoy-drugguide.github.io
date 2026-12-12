#!/usr/bin/env python3
"""Daily price/catalogue snapshot for Bkam.

Downloads the upstream Egyptian drug dataset, compares it with the last saved
snapshot, writes changes.json (new items, price up, price down) and saves the
new snapshot. Runs from a laptop or a scheduled GitHub Action.

  python3 snapshot.py                      # fetch upstream over HTTPS
  python3 snapshot.py --csv /path/file.csv # use a local copy instead
"""
import argparse
import csv
import datetime
import io
import json
import os
import sys
import urllib.request

SRC = 'https://raw.githubusercontent.com/mahmoudfalous/eg-drugs/main/data/eg_drugs.csv'


def _num(x):
    try:
        v = float(str(x).strip())
        return v if v > 0 else None
    except Exception:
        return None


def load_rows(text):
    out = {}
    for r in csv.DictReader(io.StringIO(text)):
        _id = (r.get('id') or '').strip()
        if not _id:
            continue
        out[_id] = {'p': _num(r.get('price')), 'o': _num(r.get('oldprice')),
                    'n': (r.get('arabic') or r.get('name') or '').strip()}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--csv')
    ap.add_argument('--source', default=SRC)
    ap.add_argument('--state', default='snapshot.json')
    ap.add_argument('--out', default='changes.json')
    ap.add_argument('--min-delta', type=float, default=0.5)
    a = ap.parse_args()

    today = datetime.date.today().isoformat()
    if a.csv:
        text = open(a.csv, encoding='utf-8-sig').read()
    else:
        req = urllib.request.Request(a.source, headers={'User-Agent': 'bkam-snapshot/1.0'})
        with urllib.request.urlopen(req, timeout=120) as fh:
            text = fh.read().decode('utf-8-sig')
    cur = load_rows(text)
    if not cur:
        print('upstream returned no rows; nothing written', file=sys.stderr)
        return 2

    prev = {}
    if os.path.exists(a.state):
        try:
            prev = json.load(open(a.state, encoding='utf-8')).get('prices') or {}
        except Exception:
            prev = {}

    new_ids, up, down = [], [], []
    if prev:
        for _id, row in cur.items():
            old = prev.get(_id)
            if old is None:
                new_ids.append(_id)
                continue
            op, np_ = old.get('p'), row['p']
            if op is None or np_ is None:
                continue
            if abs(np_ - op) >= a.min_delta:
                (up if np_ > op else down).append([_id, op, np_])

    json.dump({'date': today, 'new': sorted(new_ids, key=lambda x: int(x) if x.isdigit() else 0),
               'up': up, 'down': down},
              open(a.out, 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump({'date': today, 'prices': cur}, open(a.state, 'w', encoding='utf-8'),
              ensure_ascii=False)
    print(f'{today}: {len(cur)} items | new {len(new_ids)} | up {len(up)} | down {len(down)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
