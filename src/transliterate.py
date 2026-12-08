import random, re, sys
from ai4bharat.transliteration import XlitEngine
from common import read_jsonl, write_jsonl

DEVA = re.compile('[\u0900-\u0963\u0971-\u097F\u200c\u200d]+')
LATIN = re.compile('[A-Za-z]+')
cache = {}

def cands(engine, word, k):
    if word not in cache:
        out = engine.translit_word(word, lang_code='hi', topk=k)
        if isinstance(out, dict):
            out = out['hi']
        cache[word] = out or [word]
    return cache[word]

def forward():
    engine = XlitEngine(src_script_type='indic', beam_width=10, rescore=False)
    for split in ['train', 'dev', 'test']:
        rows = read_jsonl('data/raw/%s.jsonl' % split)
        for r in rows:
            rng = random.Random('r1-' + r['id'])
            r['R0'] = DEVA.sub(lambda m: cands(engine, m.group(), 3)[0], r['D'])
            r['R1'] = DEVA.sub(lambda m: rng.choice(
                cands(engine, m.group(), 3)[1:] or cands(engine, m.group(), 3)), r['D'])
        write_jsonl('data/variants/%s.jsonl' % split, rows)
        print(split, rows[0])

def back():
    engine = XlitEngine('hi', beam_width=10, rescore=True)
    for split in ['dev', 'test']:
        rows = read_jsonl('data/variants/%s.jsonl' % split)
        for r in rows:
            for v in ['R0', 'R1', 'R2', 'R3']:
                r[v] = LATIN.sub(lambda m: cands(engine, m.group().lower(), 1)[0], r[v])
        write_jsonl('data/variants/%s_back.jsonl' % split, rows)

if __name__ == '__main__':
    back() if sys.argv[1] == 'back' else forward()