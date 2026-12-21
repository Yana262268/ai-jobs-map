"""Verify the public snapshot against private state before publishing."""
import json, re, sys
from datetime import date, datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlsplit
from collections import Counter

root = Path(__file__).resolve().parents[1]
raw = (root / 'dist/data.js').read_text(encoding='utf-8')
match = re.fullmatch(r'window\.JOB_DATA=(.*);\s*', raw)
def check(ok, reason):
    if not ok:
        raise SystemExit(reason)
check(match and '<' not in raw, 'Invalid snapshot wrapper')
data = json.loads(match[1])
state = json.loads((root / 'scripts/state.json').read_text(encoding='utf-8'))
jobs = data['jobs']
check(set(data) == {'jobs','date'}, 'Unexpected public metadata')
stamp = date.fromisoformat(data['date'])
if '--today' in sys.argv:
    check(stamp == datetime.now(timezone(timedelta(hours=8))).date(), 'No current snapshot')
check(len(jobs) >= 50, 'Too few records')
check(len({r['url'] for r in jobs}) == len(jobs), 'Duplicate links')
check(len(state['ids']) == len(jobs) and set(state['ids']) == {j['id'] for j in jobs}, 'IDs do not match')
for j in jobs:
    check('s' not in j and 'source' not in j and '校招项目' != j['category'], 'Private field or old category')
    check(j['title'].strip() and j['company'].strip() and isinstance(j['types'],list), 'Incomplete job')
    for link in [j['url']] + ([j['apply']] if j.get('apply') else []):
        u = urlsplit(link)
        check(u.scheme == 'https' and u.hostname and not u.username and not u.password, 'Invalid job link')
    if j.get('date'):
        check(0 <= (stamp-date.fromisoformat(j['date'])).days <= 180, 'Invalid date for '+j['id'])
counts = Counter(state['ids'].values())
for i, src in enumerate(state['sources']):
    print(src['name'],counts[i],src.get('checked',''), 'cached' if src.get('cached') else 'partial' if src.get('partial') else '')
print(stamp, len(jobs), 'records,', len({j['company'] for j in jobs}), 'companies,', sum('实习' in j['types'] for j in jobs), 'internships')
