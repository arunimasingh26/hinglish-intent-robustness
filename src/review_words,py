import collections
from common import read_jsonl

freq, r0, r1 = collections.Counter(), {}, collections.defaultdict(set)
for r in read_jsonl('data/variants/train.jsonl'):
    d, a, b = r['D'].split(), r['R0'].split(), r['R1'].split()
    if len(d) == len(a) == len(b):
        for w, x, y in zip(d, a, b):
            freq[w] += 1
            r0[w] = x
            r1[w].add(y)

with open('data/review.tsv', 'w', encoding='utf-8') as f:
    for w, _ in freq.most_common(200):
        print(w, r0[w], *sorted(r1[w] - {r0[w]}), file=f)