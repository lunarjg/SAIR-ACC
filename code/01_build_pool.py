"""Step 1: join the official AC problems with the public snapshot and tag each presentation
as AK(n), MS(n) (Miller-Schupp) or other.

Usage: python3 -I code/01_build_pool.py DATA_DIR      (writes DATA_DIR/pool.json)
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import from_ints, ak_n, ms_normal_form  # noqa: E402


def main(data):
    manifest = json.load(open(os.path.join(data, 'official/competition/tools/verifier/data/manifest.json')))
    snap = json.load(open(os.path.join(data, 'snap_ac.json')))['data']
    status = {i['challengeId']: i for i in snap['items']}
    rows = []
    for c in manifest['challenges']:
        if not c['challenge_id'].startswith('ac-'):
            continue
        r0, r1 = (from_ints(w) for w in c['initial_relators'])
        s = status[c['challenge_id']]
        row = dict(id=c['challenge_id'], r0=r0, r1=r1, L=len(r0) + len(r1),
                   status=s['status'], best=s['currentBestLength'])
        k = ak_n(r0, r1)
        if k:
            row['type'] = ['AK', k]
        else:
            ms = ms_normal_form(r0, r1)
            row['type'] = ['MS', ms[0]] if ms else ['other']
        rows.append(row)
    json.dump(dict(snapshot=snap['generatedAt'], rows=rows), open(os.path.join(data, 'pool.json'), 'w'))
    print('snapshot', snap['generatedAt'], '| problems', len(rows),
          dict(collections.Counter(r['status'] for r in rows)))
    tab = collections.Counter((r['type'][0] if r['type'][0] != 'MS' or r['type'][1] > 1 else 'MS(1)',
                               r['status']) for r in rows)
    for k in sorted(tab):
        print(k, tab[k])


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'data')
