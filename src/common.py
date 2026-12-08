import csv, json, os

VARIANTS = ['D', 'R0', 'R1', 'R2', 'R3', 'H']

def read_jsonl(path):
    with open(path, encoding='utf-8') as f:
        return [json.loads(line) for line in f]

def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

def save_preds(out, name, seed, split, rows, preds):
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, '%s_seed%s_%s.csv' % (name, seed, split))
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['id', 'gold'] + list(preds))
        for i, r in enumerate(rows):
            w.writerow([r['id'], r['intent']] + [preds[v][i] for v in preds])