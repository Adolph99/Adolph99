import sys; sys.path.insert(0,'mapa-realista/src')
import geo, numpy as np, time
t=time.time(); c,h=geo.level(4,0,0,4096,4096); np.savez('mundo4.npz',c=c,h=h); print(c.shape,h.shape,time.time()-t)
