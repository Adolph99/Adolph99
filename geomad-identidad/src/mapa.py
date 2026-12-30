import sys; sys.path.insert(0,'mapa-realista/src')
from PIL import Image
import geo; geo.countries=lambda:{}
from engine import Cam, Engine, Frame
def main(n,lon,lat,w,inc):
    cam=Cam([(0,lon,lat,w,inc,0),(1,lon,lat,w,inc,0,"l")]); e=Engine(1); e.load(cam,0,1); v=cam.at(.5); f=Frame(e,v); f.dim,f.desat,f.borders=.8,.15,.0
    Image.fromarray(e.frame(v,f,.5)).save(f'out/{n}.png')
if __name__=="__main__": main(sys.argv[1],*map(float,sys.argv[2:]))
