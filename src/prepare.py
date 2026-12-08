import json, os, tarfile, urllib.request
from common import write_jsonl

URL = 'https://amazon-massive-nlu-dataset.s3.amazonaws.com/amazon-massive-dataset-1.1.tar.gz'
TAR = 'data/massive.tar.gz'

os.makedirs('data/raw', exist_ok=True)
if not os.path.exists(TAR):
    urllib.request.urlretrieve(URL, TAR)
with tarfile.open(TAR) as t:
    member = next(m for m in t.getmembers() if m.name.endswith('data/hi-IN.jsonl'))
    rows = [json.loads(line) for line in t.extractfile(member)]

for split, n in [('train', 11514), ('dev', 2033), ('test', 2974)]:
    part = [{'id': r['id'], 'intent': r['intent'], 'D': r['utt']}
            for r in rows if r['partition'] == split]
    assert len(part) == n, (split, len(part))
    write_jsonl('data/raw/%s.jsonl' % split, part)
    print(split, len(part))