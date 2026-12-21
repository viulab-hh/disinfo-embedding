import io, json, urllib.request, time, hashlib, ssl, argparse
from pathlib import Path
import pyarrow.parquet as pq
import pyarrow as pa
parser=argparse.ArgumentParser(description='Download original metadata and UMAP coordinates, without the 4096-dimensional vectors.')
parser.add_argument('--out',type=Path,default=Path('data/raw/manipulation'))
parser.add_argument('--revision',default='26198ce30b1c580310b70d5091e83e8152fa477c')
args=parser.parse_args();ROOT=args.out;ROOT.mkdir(parents=True,exist_ok=True)
REV=args.revision
REPO='SinclairSchneider/tweets_about_german_politicians_jan_feb_2025_reddit_telegram_classified_embed_reduced_clustered'
context=ssl.create_default_context(cafile='/etc/ssl/cert.pem') if Path('/etc/ssl/cert.pem').exists() else ssl.create_default_context()
with urllib.request.urlopen(f'https://huggingface.co/api/datasets/{REPO}/tree/{REV}?recursive=true',context=context) as response:
    inventory=json.load(response)

class Remote(io.RawIOBase):
    def __init__(self,url,size): self.url=url; self.size=size; self.pos=0
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos
    def seek(self,offset,whence=0):
        self.pos=offset if whence==0 else self.pos+offset if whence==1 else self.size+offset
        return self.pos
    def read(self,n=-1):
        if n<0: n=self.size-self.pos
        n=min(n,self.size-self.pos)
        if n<=0:return b''
        req=urllib.request.Request(self.url,headers={'Range':f'bytes={self.pos}-{self.pos+n-1}'})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req,timeout=120,context=context) as r:
                    if r.status!=206: raise ValueError(f'Expected partial response, got {r.status}')
                    data=r.read()
                if len(data)!=n: raise ValueError(f'Range mismatch {len(data)} != {n}')
                self.pos+=len(data); return data
            except Exception:
                if attempt==3: raise
                time.sleep(2**attempt)
if (ROOT/'provenance.json').exists():
    previous=json.loads((ROOT/'provenance.json').read_text())
    if previous['revision']!=REV: raise ValueError('Use a new output directory for a different source revision')
files=[x for x in inventory if x['path'].endswith('.parquet')]
for f in files:
    dest=ROOT/Path(f['path']).name
    if dest.exists(): continue
    remote=Remote(f'https://huggingface.co/datasets/{REPO}/resolve/{REV}/{f["path"]}',f['size'])
    parquet=pq.ParquetFile(remote)
    columns=[n for n in parquet.schema_arrow.names if n!='embeddings']
    table=parquet.read(columns=columns)
    temporary=dest.with_suffix('.partial')
    pq.write_table(table,temporary)
    temporary.replace(dest)
    print(dest.name,table.num_rows, 'rows',dest.stat().st_size,'bytes',flush=True)
(ROOT/'provenance.json').write_text(json.dumps({'repository':REPO,'revision':REV,'source_files':files,'extraction':'All original columns except the 4096-dimensional embeddings; original umap_2d and umap_5d retained. HTTP column-range reads, no projection refit.','files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.glob('*.parquet')}},indent=2))
