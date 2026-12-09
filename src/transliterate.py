import random, re, sys
from ai4bharat.transliteration import XlitEngine
from common import read_jsonl, write_jsonl
import json, os, unicodedata
import json, os, random, re, sys, unicodedata

FIX = {0x966 + i: str(i) for i in range(10)}
FIX.update({0x964: '.', 0x965: '.'})

DEVA = re.compile('[\u0900-\u0963\u0971-\u097F\u200c\u200d]+')
LATIN = re.compile('[A-Za-z]+')
CACHE = os.environ.get('XLIT_CACHE', 'data/xlit_cache.json')
cache = json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}
new = [0]

def save_cache():
    os.makedirs(os.path.dirname(CACHE) or '.', exist_ok=True)
    json.dump(cache, open(CACHE + '.tmp', 'w', encoding='utf-8'), ensure_ascii=False)
    os.replace(CACHE + '.tmp', CACHE)

def cands(engine, word, k):
    if word not in cache:
        out = engine.translit_word(word, lang_code='hi', topk=k)
        if isinstance(out, dict):
            out = out['hi']
        cache[word] = out or [word]
        new[0] += 1
        if new[0] % 500 == 0:
            save_cache()
    return cache[word]

LEX = json.load(open('data/dakshina_hi.json', encoding='utf-8'))
OVER = {}
if os.path.exists('data/overrides.tsv'):
    for line in open('data/overrides.tsv', encoding='utf-8-sig'):
        parts = line.split()
        if len(parts) >= 2:
            OVER[unicodedata.normalize('NFC', parts[0])] = parts[1:]

def spellings(engine, word):
    word = unicodedata.normalize('NFC', word)
    if word in OVER:
        return OVER[word][0], OVER[word][1:] or OVER[word][:1]
    forms = LEX.get(word) or cands(engine, word, 3)
    return forms[0], forms[1:3] or forms[:1]

def forward():
    engine = XlitEngine(src_script_type='indic', beam_width=10, rescore=False)
    for split in ['train', 'dev', 'test']:
        rows = read_jsonl('data/raw/%s.jsonl' % split)
        for r in rows:
            rng = random.Random('r1-' + r['id'])
            r['R0'] = DEVA.sub(lambda m: spellings(engine, m.group())[0], r['D'])
            r['R1'] = DEVA.sub(lambda m: rng.choice(spellings(engine, m.group())[1]), r['D'])
            r['R0'] = r['R0'].translate(FIX)
            r['R1'] = r['R1'].translate(FIX)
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
    save_cache()