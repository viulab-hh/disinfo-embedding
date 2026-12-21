"""Build a static exploratory landscape from immutable upstream UMAP coordinates."""
import argparse, hashlib, json, math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

def prepare(rows):
    points=[]; counts=Counter(); invalid=0
    for i,r in enumerate(rows):
        xy=r['umap_2d']
        if len(xy)!=2 or not all(math.isfinite(v) for v in xy):
            raise ValueError(f'Invalid UMAP coordinate at row {i}')
        stamp=r.get('date')
        date=datetime.fromtimestamp(stamp/1000,timezone.utc) if stamp else None
        week=date.strftime('%G-W%V') if date else 'Undated'
        counts[week]+=1
        points.append({'x':xy[0],'y':xy[1],'text':r.get('text') or '',
            'title':r.get('title') or r.get('subject') or '', 'date':date.isoformat() if date else '',
            'week':week,'source':r.get('source') or 'Unknown','id':r.get('id'),
            'link':r.get('link') or '', 'politician':r.get('Name') or '',
            'party':r.get('Partei') or '', 'language':r.get('language') or '',
            'cluster':r['min_cluster_size_400'],'flag':r.get('contains_narrative'),
            'annotation':r.get('reasoning') or ''})
    return points,counts

def build(source,out):
    import pyarrow.parquet as pq
    rows=[]
    for p in sorted(source.glob('*.parquet')):rows.extend(pq.read_table(p).to_pylist())
    points,counts=prepare(rows)
    out.mkdir(parents=True,exist_ok=True)
    provenance=json.loads((source/'provenance.json').read_text())
    metadata={'source':provenance,'points':len(points),'weekly_counts':dict(sorted(counts.items())),
        'platform_counts':dict(Counter(p['source'] for p in points)),
        'classification_counts':dict(Counter(str(p['flag']) for p in points)),
        'clusters_excluding_noise':len({p['cluster'] for p in points if p['cluster']!=-1}),
        'noise_count':sum(p['cluster']==-1 for p in points),
        'repeated_source_id_pairs':len(points)-len({(p['source'],p['id']) for p in points}),
        'date_min':min(p['date'] for p in points if p['date']),
        'date_max':max(p['date'] for p in points if p['date']),
        'outside_jan_feb_2025':sum(bool(p['date']) and not ('2025-01-01'<=p['date']<'2025-03-01') for p in points),
        'duplicate_text_excess':len(points)-len({p['text'] for p in points}),
        'layout':'Original upstream umap_2d, held fixed across filters. No embedding or projection refit.',
        'selection':'Upstream model-filtered posts, not all political discourse. Labels and clusters are unvalidated here.',
        'density':'Post counts binned on a fixed 128x128 reference grid and smoothed with a separable Gaussian sigma=2 cells, radius=6 cells, zero boundary padding. All views share the all-post maximum scale. All source rows retained; repeated platform/ID pairs are not necessarily duplicate messages because IDs may be channel-local. UMAP density is not semantic-space density, reach or prevalence.',
        'time':'UTC ISO weeks from Unix millisecond timestamps. Slider lists observed weeks; missing weeks are not interpolated. Timestamps outside the nominal January–February 2025 window are retained, and undated rows have a separate option.',
        'display':'Point details are selected original attributes. All original non-embedding columns are retained in the local extracted Parquet files. Full vectors remain upstream.',
        'license':'Dataset card lists MIT. Attribution: Sinclair Schneider, Florian Steuber, Gabi Dreo Rodosek (2026), LLM-based Detection of Manipulative Political Narratives, arXiv:2605.14354.'}
    (out/'points.json').write_text(json.dumps(points,ensure_ascii=False,separators=(',',':')))
    (out/'export.json').write_text(json.dumps(metadata,indent=2))
    (out/'index.html').write_text(HTML)
    print(json.dumps({k:v for k,v in metadata.items() if k!='source'},indent=2))
HTML=r'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Manipulation landscape · exploratory</title>
<style>*{box-sizing:border-box}body{margin:0;font:14px system-ui;background:#f6f7fb;color:#20283c}header{padding:16px 22px;background:white;border-bottom:1px solid #dce0ea}h1{font-size:22px;margin:0 0 6px}p{margin:5px 0;line-height:1.45}a{color:#5542a8}.controls{display:flex;gap:14px;align-items:center;flex-wrap:wrap;padding:12px 22px}select,button,input{font:inherit;padding:5px}main{display:grid;grid-template-columns:1fr 340px;height:calc(100vh - 220px);min-height:450px}#plot{position:relative;overflow:hidden;background:#fafbff}canvas{width:100%;height:100%;display:block;touch-action:none}aside{padding:18px;background:white;overflow:auto;border-left:1px solid #dce0ea}#detail{white-space:pre-wrap;overflow-wrap:anywhere}#tip{display:none;position:absolute;pointer-events:none;max-width:330px;background:white;padding:12px;border:1px solid #bbc1d4;border-radius:6px;box-shadow:0 4px 20px #0002;white-space:pre-wrap;font-size:12px}#tip strong{display:block;margin-bottom:5px}small{color:#59627a}#status{padding:0 22px 10px}@media(max-width:800px){main{grid-template-columns:1fr;height:auto}#plot{height:60vh}aside{min-height:200px}}</style>
<header><h1>Manipulation landscape <small>· exploratory</small></h1><p>Posts flagged by the source’s language-model classifier. Coordinates and clusters are reused from the published dataset; they do not establish intent, foreign involvement or coordination.</p><small>All supplied dates retained, including records outside January–February 2025. Blue: full corpus context · Purple: selected post density · Fixed positions and density scale · <a href="export.json">Method & attribution</a> · <a href="https://arxiv.org/abs/2605.14354">Source paper</a></small></header>
<div class="controls"><label>Observed week <input id="week" aria-label="Week" type="range" min="0" value="0"><output id="weekLabel">All weeks</output></label><label>Platform <select id="source"><option value="">All</option></select></label><label>Cluster <select id="cluster"><option value="">All</option></select></label><label>Search <input id="search" type="search" placeholder="Post text or politician"></label><button id="reset">Reset view</button></div><div id="status" role="status">Loading published coordinates…</div>
<main><div id="plot"><canvas id="map" aria-label="Semantic landscape; use the filters and click a point to inspect a post"></canvas><div id="tip"></div></div><aside><h3>Inspect a post</h3><div id="detail">Zoom with the mouse wheel, drag to pan, and click a point. Cluster numbers are exploratory groups, not validated narratives.</div></aside></main>
<script>
'use strict';
const $=id=>document.getElementById(id),canvas=$('map'),ctx=canvas.getContext('2d'),N=128;
let points=[],selected=[],weeks=[],bounds,base,overlay,maxDensity,zoom=1,panX=0,panY=0,W=1,H=1,drag=null,raf=0;
function smooth(ids){let a=new Float64Array(N*N);const [xmin,xmax,ymin,ymax]=bounds;
for(const p of ids){const x=Math.min(N-1,Math.max(0,Math.floor((p.x-xmin)/(xmax-xmin)*N))),y=Math.min(N-1,Math.max(0,Math.floor((ymax-p.y)/(ymax-ymin)*N)));a[y*N+x]++;}
let k=[],sum=0;for(let i=-6;i<=6;i++){let v=Math.exp(-i*i/8);k.push(v);sum+=v;}k=k.map(v=>v/sum);let b=new Float64Array(a.length),c=new Float64Array(a.length);
for(let y=0;y<N;y++)for(let x=0;x<N;x++)for(let d=-6;d<=6;d++){if(x+d>=0&&x+d<N)b[y*N+x]+=a[y*N+x+d]*k[d+6];}
for(let y=0;y<N;y++)for(let x=0;x<N;x++)for(let d=-6;d<=6;d++){if(y+d>=0&&y+d<N)c[y*N+x]+=b[(y+d)*N+x]*k[d+6];}return c;}
function surface(a,rgb){let c=document.createElement('canvas');c.width=c.height=N;let cctx=c.getContext('2d'),img=cctx.createImageData(N,N);for(let i=0;i<a.length;i++){let v=a[i]/maxDensity;if(v<.002)continue;let band=Math.ceil(v*10)/10;img.data[i*4]=rgb[0];img.data[i*4+1]=rgb[1];img.data[i*4+2]=rgb[2];img.data[i*4+3]=Math.min(255,band*255);}cctx.putImageData(img,0,0);return c;}
function geometry(){const [a,b,c,d]=bounds,s=Math.min((W-50)/(b-a),(H-50)/(d-c))*zoom;return {s,x:W/2+panX,y:H/2+panY,cx:(a+b)/2,cy:(c+d)/2};}
function pos(p,g){return [g.x+(p.x-g.cx)*g.s,g.y-(p.y-g.cy)*g.s];}
function draw(){const ratio=devicePixelRatio||1;W=canvas.clientWidth;H=canvas.clientHeight;if(canvas.width!==Math.round(W*ratio)||canvas.height!==Math.round(H*ratio)){canvas.width=Math.round(W*ratio);canvas.height=Math.round(H*ratio);}ctx.setTransform(ratio,0,0,ratio,0,0);ctx.clearRect(0,0,W,H);if(!bounds)return;let g=geometry(),[x,y]=pos({x:bounds[0],y:bounds[3]},g),w=(bounds[1]-bounds[0])*g.s,h=(bounds[3]-bounds[2])*g.s;ctx.imageSmoothingEnabled=true;ctx.globalAlpha=.35;ctx.drawImage(base,x,y,w,h);ctx.globalAlpha=1;ctx.drawImage(overlay,x,y,w,h);ctx.fillStyle='#522d83';ctx.globalAlpha=.45;for(const p of selected){let [px,py]=pos(p,g);if(px>=0&&py>=0&&px<W&&py<H)ctx.fillRect(px,py,zoom>3?2:1,zoom>3?2:1);}ctx.globalAlpha=1;}
function filter(){let wk=weeks[+$('week').value-1],source=$('source').value,cl=$('cluster').value,q=$('search').value.toLocaleLowerCase();$('weekLabel').textContent=wk||'All weeks';selected=points.filter(p=>(!wk||p.week===wk)&&(!source||p.source===source)&&(cl===''||String(p.cluster)===cl)&&(!q||(p.text+' '+p.politician).toLocaleLowerCase().includes(q)));overlay=surface(smooth(selected),[118,61,163]);$('status').textContent=`${selected.length.toLocaleString()} / ${points.length.toLocaleString()} posts · ${wk||'All weeks'} · Density = smoothed documented post counts; not reach or prevalence`;$('tip').style.display='none';draw();}
function nearest(e){let r=canvas.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top,g=geometry(),best=null,dist=100;for(let p of selected){let [px,py]=pos(p,g),d=(px-x)**2+(py-y)**2;if(d<dist){dist=d;best=p;}}return {p:best,x,y};}
function title(p){return p.title||[p.source,p.politician,p.date.slice(0,10)].filter(Boolean).join(' · ');}
function show(p){let target=$('detail');target.replaceChildren();let strong=document.createElement('strong');strong.textContent=title(p);target.append(strong,document.createElement('br'),document.createElement('br'),document.createTextNode(p.text));let meta=document.createElement('p');meta.textContent=`${p.date}\nCluster ${p.cluster===-1?'−1 (noise)':p.cluster} · ${p.party} · ${p.language}`;target.append(meta);if(p.link){try{let url=new URL(p.link);if(['http:','https:'].includes(url.protocol)){let a=document.createElement('a');a.href=url.href;a.target='_blank';a.rel='noopener noreferrer';a.textContent='Original source';target.append(a);}}catch{}}let heading=document.createElement('h4');heading.textContent='Source model’s annotation (unverified)';let annotation=document.createElement('p');annotation.textContent=p.annotation;target.append(heading,annotation);}
canvas.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,moved:false};canvas.setPointerCapture(e.pointerId);});canvas.addEventListener('pointerup',e=>{if(drag&&!drag.moved){let {p}=nearest(e);if(p)show(p);}drag=null;});canvas.addEventListener('pointercancel',()=>drag=null);
canvas.addEventListener('pointermove',e=>{if(drag){let dx=e.clientX-drag.x,dy=e.clientY-drag.y;panX+=dx;panY+=dy;drag.moved=drag.moved||Math.abs(dx)+Math.abs(dy)>2;drag.x=e.clientX;drag.y=e.clientY;$('tip').style.display='none';draw();return;}cancelAnimationFrame(raf);raf=requestAnimationFrame(()=>{let {p,x,y}=nearest(e),tip=$('tip');tip.replaceChildren();if(!p){tip.style.display='none';return;}let strong=document.createElement('strong');strong.textContent=title(p);tip.append(strong,document.createTextNode(p.text.slice(0,320)));tip.style.display='block';tip.style.left=Math.max(0,Math.min(x+15,W-345))+'px';tip.style.top=Math.max(0,Math.min(y+15,H-tip.offsetHeight-10))+'px';});});
canvas.addEventListener('pointerleave',()=>{$('tip').style.display='none';});canvas.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.max(.5,Math.min(30,zoom*Math.exp(-e.deltaY*.001)));draw();},{passive:false});$('reset').onclick=()=>{zoom=1;panX=panY=0;draw();};for(let id of ['week','source','cluster'])$(id).addEventListener('input',filter);let timer;$('search').addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(filter,180);});new ResizeObserver(draw).observe($('plot'));
fetch('points.json').then(r=>{if(!r.ok)throw Error(r.status);return r.json();}).then(data=>{points=data;if(!points.length)throw Error('Empty dataset');let xmin=Infinity,xmax=-Infinity,ymin=Infinity,ymax=-Infinity;for(let p of points){xmin=Math.min(xmin,p.x);xmax=Math.max(xmax,p.x);ymin=Math.min(ymin,p.y);ymax=Math.max(ymax,p.y);}let dx=(xmax-xmin)*.03||1,dy=(ymax-ymin)*.03||1;bounds=[xmin-dx,xmax+dx,ymin-dy,ymax+dy];weeks=[...new Set(points.map(p=>p.week))].sort();$('week').max=weeks.length;for(let name of [...new Set(points.map(p=>p.source))].sort())$('source').add(new Option(name,name));for(let n of [...new Set(points.map(p=>p.cluster))].sort((a,b)=>a-b))$('cluster').add(new Option(n===-1?'−1 · Noise':String(n),String(n)));let density=smooth(points);maxDensity=Math.max(...density)||1;base=surface(density,[44,122,184]);filter();}).catch(e=>{$('status').textContent='Could not load landscape: '+e.message;});
</script></html>'''
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args();build(a.source,a.out)
