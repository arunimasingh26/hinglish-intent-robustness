import random, re
from common import read_jsonl, write_jsonl

SEEN = [
    lambda w: w.replace('aa', 'a'),
    lambda w: w.replace('ee', 'i'),
    lambda w: w.replace('oo', 'u'),
    lambda w: w.translate(str.maketrans('vw', 'wv')),
    lambda w: re.sub('(?:(?<=ai)|(?<=hi)|(?<=ei))n$', '', w),
]
UNSEEN = [
    lambda w: w.replace('z', 'j'),
    lambda w: w.replace('ph', 'f'),
    lambda w: w.replace('chh', 'ch'),
    lambda w: re.sub('^([^aeiou]+)a([^aeiou])', r'\1\2', w),
]

def apply_rules(text, rules, rng, p=0.5):
    def change(m):
        w = m.group()
        for rule in rules:
            new = rule(w)
            if new != w and rng.random() < p:
                w = new
        return w
    return re.sub('[A-Za-z]+', change, text)

if __name__ == '__main__':
    for split in ['train', 'dev', 'test']:
        rows = read_jsonl('data/variants/%s.jsonl' % split)
        for r in rows:
            r['R2'] = apply_rules(r['R0'], SEEN, random.Random('r2-' + r['id']))
            r['R3'] = apply_rules(r['R0'], UNSEEN, random.Random('r3-' + r['id']))
        write_jsonl('data/variants/%s.jsonl' % split, rows)
        for v in ['R1', 'R2', 'R3']:
            same = sum(r[v] == r['R0'] for r in rows) / len(rows)
            print(split, v, 'identical to R0: %.1f%%' % (100 * same))