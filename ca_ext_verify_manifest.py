from pathlib import Path
import hashlib,csv
r=Path(__file__).resolve().parent
rows=list(csv.DictReader((r/'ca_ext_MANIFEST_SHA256.csv').open()))
for x in rows: assert hashlib.sha256((r/x['file']).read_bytes()).hexdigest()==x['sha256'],x['file']
print(f'{len(rows)} checks passed')
