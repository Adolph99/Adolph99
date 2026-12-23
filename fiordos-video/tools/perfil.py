import subprocess,numpy as np,m16,sys,cv2
V=sys.argv[1];P=m16.planos()
for i in map(int,sys.argv[2:]):
    p,a,b=P[i];d=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a/24+.02),"-i",V,"-frames:v",str(b-a-2),"-vf","scale=320:180,format=gray","-f","rawvideo","-"],capture_output=True).stdout,np.uint8).reshape(-1,180,320)[::6,18:150]
    print(i,p[3][0],[int(np.hypot(*np.moveaxis(cv2.calcOpticalFlowFarneback(x,y,None,.5,4,21,3,5,1.1,0),2,0)).mean()*12) for x,y in zip(d,d[1:])])
