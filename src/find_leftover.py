import collections, re, sys, unicodedata
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'src')
from common import read_jsonl

DEVA = re.compile('[\u0900-\u097F]')
cnt, ex = collections.Counter(), {}
for s in ['train', 'dev', 'test']:
    for r in read_jsonl('data/variants/%s.jsonl' % s):
        for v in ['R0', 'R1', 'R2', 'R3']:
            for ch in DEVA.findall(r[v]):
                cnt[ch] += 1
                ex.setdefault(ch, (r['D'], r[v]))
for ch, n in cnt.most_common():
    print(hex(ord(ch)), unicodedata.name(ch, '?'), n)
    print('   ', ex[ch][0])
    print('   ', ex[ch][1])