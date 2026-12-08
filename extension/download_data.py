"""Download the exact manifests and verify the bytes against the measured run."""
import hashlib, json, pathlib, urllib.request, shutil
ROOT=pathlib.Path(__file__).resolve().parent
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024), b''):h.update(block)
    return h.hexdigest()
for key,folder in [('primary','primary'),('fall','fall')]:
    expected=json.loads((ROOT/(key+'_results.json')).read_text())
    out=ROOT/'data'/folder;out.mkdir(parents=True,exist_ok=True)
    for item in expected['files']:
        p=out/item['name']
        if p.exists() and p.stat().st_size==item['bytes'] and digest(p)==item['sha256']:continue
        tmp=p.with_suffix('.tmp')
        with urllib.request.urlopen(item['url'],timeout=120) as src,tmp.open('wb') as dst:shutil.copyfileobj(src,dst)
        if tmp.stat().st_size!=item['bytes'] or digest(tmp)!=item['sha256']:raise RuntimeError(f'Download differs from verified run: {p.name}')
        tmp.replace(p);print('Verified',p,flush=True)
