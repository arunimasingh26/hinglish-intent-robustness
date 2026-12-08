import random, re, sys
from ai4bharat.transliteration import XlitEngine
from common import read_jsonl, write_jsonl
import json, os, unicodedata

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

LEX = json.load(open('data/dakshina_hi.json', encoding='utf-8'))
OVER = {}
if os.path.exists('data/overrides.tsv'):
    for line in open('data/overrides.tsv', encoding='utf-8-sig'):
        parts = line.split()
        if len(parts) == 2:
            OVER[unicodedata.normalize('NFC', parts[0])] = parts[1]

def spellings(engine, word):
    word = unicodedata.normalize('NFC', word)
    human = LEX.get(word, [])
    best = OVER.get(word) or (human[0] if human else cands(engine, word, 3)[0])
    others = [s for s in (human or cands(engine, word, 3)) if s != best][:2]
    return best, others or [best]

def forward():
    engine = XlitEngine(src_script_type='indic', beam_width=10, rescore=False)
    for split in ['train', 'dev', 'test']:
        rows = read_jsonl('data/raw/%s.jsonl' % split)
        for r in rows:
            rng = random.Random('r1-' + r['id'])
            r['R0'] = DEVA.sub(lambda m: spellings(engine, m.group())[0], r['D'])
            r['R1'] = DEVA.sub(lambda m: rng.choice(spellings(engine, m.group())[1]), r['D'])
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