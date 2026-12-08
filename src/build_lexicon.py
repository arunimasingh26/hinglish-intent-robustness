import collections, glob, json, re, unicodedata

root = '/content/dakshina_dataset_v1.0/hi/'
counts = collections.defaultdict(collections.Counter)

def add(native, latin, n):
    latin = latin.lower()
    if re.fullmatch('[a-z]+', latin):
        counts[unicodedata.normalize('NFC', native)][latin] += n

for path in glob.glob(root + 'lexicons/*.tsv'):
    for line in open(path, encoding='utf-8'):
        native, latin, n = line.rstrip('\n').split('\t')
        add(native, latin, int(n))

for line in open(root + 'romanized/hi.romanized.rejoined.aligned.cased_nopunct.tsv', encoding='utf-8'):
    parts = line.rstrip('\n').split('\t')
    if len(parts) == 2:
        add(parts[0], parts[1], 1)

lex = {}
for w, c in counts.items():
    top = c.most_common(1)[0][1]
    lex[w] = [s for i, (s, n) in enumerate(c.most_common())
              if i == 0 or (n >= 2 and n >= 0.1 * top)]
    
json.dump(lex, open('data/dakshina_hi.json', 'w', encoding='utf-8'), ensure_ascii=False)
for w in ['को', 'दो', 'कर', 'बंद', 'है', 'में']:
    print(w, lex.get(w))