from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
for line in (root/'docs/IMMUTABLE_SHA256.txt').read_text(encoding='utf-8').splitlines():
    digest,name=line.split('  ',1)
    actual=hashlib.sha256((root/name).read_bytes()).hexdigest()
    if actual!=digest: raise SystemExit(f'MISMATCH {name}')
    print(f'{name}: OK')
