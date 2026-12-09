import json, os, random, re, sys, unicodedata
sys.path.insert(0, 'src')
from common import read_jsonl
sys.stdout.reconfigure(encoding='utf-8')

DEVA = re.compile('[\u0900-\u097F]')
LATIN = re.compile('[A-Za-z]')
WORD = re.compile('[\u0900-\u0963\u0971-\u097F\u200c\u200d]+')
V = ['R0', 'R1', 'R2', 'R3']
ok = True

def check(cond, msg):
    global ok
    print(('PASS  ' if cond else 'FAIL  ') + msg)
    ok = ok and bool(cond)

nfc = lambda w: unicodedata.normalize('NFC', w)
data = {s: read_jsonl('data/variants/%s.jsonl' % s) for s in ['train', 'dev', 'test']}

print('--- sizes and fields')
for s, n in [('train', 11514), ('dev', 2033), ('test', 2974)]:
    check(len(data[s]) == n, '%s has %d rows' % (s, len(data[s])))
    check(len({r['id'] for r in data[s]}) == n, '%s ids are unique' % s)
    check(all(r.get(k, '').strip() for r in data[s] for k in ['D'] + V),
          '%s: no missing or empty text' % s)
    check(not any(DEVA.search(r[v]) for r in data[s] for v in V),
          '%s: no Devanagari left in Roman variants' % s)
train_intents = {r['intent'] for r in data['train']}
check(len(train_intents) == 60, '60 intents in train')
check({r['intent'] for r in data['test']} <= train_intents, 'test intents all seen in train')

print('--- how often each variant differs from R0')
for s in data:
    rows = data[s]
    for v in ['R1', 'R2', 'R3']:
        pct = 100 * sum(r[v] != r['R0'] for r in rows) / len(rows)
        print('      %s %s differs from R0: %.1f%%' % (s, v, pct))
        check(pct > 5, '%s %s is not nearly identical to R0' % (s, v))

print('--- word alignment and overrides')
over = {}
if os.path.exists('data/overrides.tsv'):
    for line in open('data/overrides.tsv', encoding='utf-8-sig'):
        p = line.split()
        if len(p) >= 2:
            over[nfc(p[0])] = p[1]
aligned = bad = 0
for s in data:
    for r in data[s]:
        d, x = r['D'].split(), r['R0'].split()
        if len(d) == len(x):
            aligned += 1
            for w, t in zip(d, x):
                if nfc(w) in over and t != over[nfc(w)]:
                    bad += 1
total = sum(len(data[s]) for s in data)
check(aligned / total > 0.9, 'D and R0 have the same word count in %.1f%% of rows' % (100 * aligned / total))
check(bad == 0, 'override words appear in R0 as specified (%d overrides, %d mismatches)' % (len(over), bad))

print('--- where R0 spellings came from (word tokens, all splits)')
lex = json.load(open('data/dakshina_hi.json', encoding='utf-8'))
src = {'override': 0, 'Dakshina': 0, 'IndicXlit': 0}
for s in data:
    for r in data[s]:
        for w in WORD.findall(r['D']):
            w = nfc(w)
            src['override' if w in over else 'Dakshina' if w in lex else 'IndicXlit'] += 1
n = sum(src.values())
for k, c in src.items():
    print('      %s: %.1f%%' % (k, 100 * c / n))

print('--- back-transliteration files')
for s in ['dev', 'test']:
    path = 'data/variants/%s_back.jsonl' % s
    check(os.path.exists(path), '%s exists' % path)
    if os.path.exists(path):
        b = read_jsonl(path)
        check(len(b) == len(data[s]), '%s_back has the same rows as %s' % (s, s))
        check(all(x['D'] == y['D'] for x, y in zip(b, data[s])), '%s_back keeps D unchanged' % s)
        check(not any(LATIN.search(x[v]) for x in b for v in V), '%s_back has no Latin letters' % s)
        print('      %s round trip, R0 back equals D: %.1f%%' %
              (s, 100 * sum(x['R0'] == x['D'] for x in b) / len(b)))

if os.path.exists('data/variants/human.jsonl'):
    h = read_jsonl('data/variants/human.jsonl')
    check(all(r['H'].strip() and not DEVA.search(r['H']) for r in h),
          'human set: %d rows, all Roman and non-empty' % len(h))

print('--- random test rows to read by eye')
for r in random.Random(1).sample(data['test'], 8):
    print(r['D'])
    for v in V:
        print('   ', v, r[v])
print('--- random back-transliterated rows')
if os.path.exists('data/variants/test_back.jsonl'):
    b = read_jsonl('data/variants/test_back.jsonl')
    for r in random.Random(2).sample(b, 4):
        print('   ', r['D'], '|', r['R0'], '|', r['R3'])

print('\nALL CHECKS PASSED' if ok else '\nSOME CHECKS FAILED, fix before freezing')
sys.exit(0 if ok else 1)