"""edificios reales alrededor de Mónaco, el Vaticano y Malé (Overture Maps) → cache/edificios.pkl"""
import pyarrow.fs as fs, pyarrow.parquet as pq, pyarrow as pa, pyarrow.compute as pc, pickle, os
from concurrent.futures import ThreadPoolExecutor
pa.set_io_thread_count(32)
B={'monaco':(7.365,43.700,7.500,43.795),'vaticano':(12.395,41.865,12.515,41.955),'male':(73.49,4.16,73.56,4.25)}
kw={}
if os.environ.get('HTTPS_PROXY'): kw['proxy_options']=os.environ['HTTPS_PROXY']
S=fs.S3FileSystem(anonymous=True,region='us-west-2',tls_ca_file_path='/root/.ccr/ca-bundle.crt',**kw)
R='overturemaps-us-west-2/release/2026-12-16.0/theme=buildings/type=building/'
F=[f.path for f in S.get_file_info(fs.FileSelector(R)) if f.size>0]; print(len(F),flush=True)
def scan(p):
    o=[]
    try:
        f=pq.ParquetFile(p,filesystem=S); m=f.metadata; ix={m.schema.column(i).path:i for i in range(m.num_columns)}
        for g in range(m.num_row_groups):
            q=[m.row_group(g).column(ix['bbox.'+k]).statistics for k in('xmin','xmax','ymin','ymax')]
            for n,(a,b,c,d) in B.items():
                if q[0].min<=c and q[1].max>=a and q[2].min<=d and q[3].max>=b: o.append((n,p,g))
    except Exception as e: print(p[-20:],str(e)[:100],flush=True)
    return o
with ThreadPoolExecutor(32) as ex: hit=sum(ex.map(scan,F),[])
print(len(hit),flush=True); pickle.dump(hit,open('cache/hit.pkl','wb'))
def lee(h):
    n,p,g=h; a,b,c,d=B[n]; t=pq.ParquetFile(p,filesystem=S).read_row_group(g,columns=['geometry','height','num_floors','bbox']); x=pc.struct_field(t['bbox'],'xmin'); X=pc.struct_field(t['bbox'],'xmax'); y=pc.struct_field(t['bbox'],'ymin'); Y=pc.struct_field(t['bbox'],'ymax')
    k=pc.and_(pc.and_(pc.greater(X,a),pc.less(x,c)),pc.and_(pc.greater(Y,b),pc.less(y,d))); return n,t.filter(k).select(['geometry','height','num_floors']).to_pydict()
o={n:[] for n in B}
with ThreadPoolExecutor(8) as ex:
    for n,d in ex.map(lee,hit): o[n]+=list(zip(d['geometry'],d['height'],d['num_floors']))
for n in o: print(n,len(o[n]),sum(h is not None for _,h,_ in o[n]),sum(f is not None for *_,f in o[n]),flush=True)
pickle.dump(o,open('cache/edificios.pkl','wb')); print('FIN')
