"""une segmentos, subtitulos, rotulos y musica -> borrador ligero"""
import json,subprocess,os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)));M=json.load(open("montaje.json"));T=M["total"]
def ts(x): return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
A="""[Script Info]
PlayResX: 540
PlayResY: 960
WrapStyle: 0
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: S,Liberation Sans,31,&H00FFFFFF,&H00FFFFFF,&H70201408,&H90000000,1,0,0,0,100,100,0,0,1,2.2,1.2,2,46,46,215,1
Style: R,Liberation Sans,20,&H00FFFFFF,&H00FFFFFF,&H70201408,&H90000000,0,0,0,0,100,100,1.2,0,1,1.4,.8,7,30,30,92,1
Style: E,Liberation Sans,25,&H00FFFFFF,&H00FFFFFF,&H50201408,&H90000000,1,0,0,0,100,100,0,0,1,1.8,1,5,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
for a,b,x in M["sub"]: A+=f"Dialogue: 0,{ts(a)},{ts(b)},{'R' if x[0]=='@' else 'S'},,0,0,0,,"+("{\\fad(350,250)}"+x[1:] if x[0]=="@" else x)+"\n"
def fl(x): return int(x*100+1e-6)/100
import numpy as np
for t0,n,e,u0,u1 in M["etq"]:
    if not os.path.exists(f"etq/{e}.json"): continue
    for tx,dx,dy,P in json.load(open(f"etq/{e}.json")):
        P=np.array(P);an=max(len(q) for q in tx.split("|"))*6.6+14;vis=[]
        for k in range(n):
            u=u0+(u1-u0)*k/max(1,n-1)
            if P[0,0]<=u<=P[-1,0]:
                x,y=np.interp(u,P[:,0],P[:,1]),np.interp(u,P[:,0],P[:,2])
                if 25<x<515 and 60<y<905: vis.append((k,x,y))
        if len(vis)<12: continue
        a,b=vis[0][0],vis[-1][0]
        for k,x,y in vis:
            op=min(1,(k-a)/8,(b-k)/8);al=f"\\alpha&H{int(255*(1-op)):02X}&";X=min(max(x+dx,an+18),522-an);Y=y+dy;c=(t0*24+k)/24;ti=f"{ts(fl(c))},{ts(fl(c+1/24))}"
            li=Y+(17*(1+tx.count('|')) if dy<0 else -17*(1+tx.count('|')))
            g=1.1;A+=f"Dialogue: 1,{ti},E,,0,0,0,,{{\\an7\\pos(0,0)\\bord0\\shad0\\1c&HFFFFFF&{al}\\p4}}m {X*8-g*8:.0f} {li*8:.0f} l {X*8+g*8:.0f} {li*8:.0f} {x*8+g*8:.0f} {y*8:.0f} {x*8-g*8:.0f} {y*8:.0f}\n"
            r=5*8;K=r*.55;x8,y8=x*8,y*8
            A+=f"Dialogue: 1,{ti},E,,0,0,0,,{{\\an7\\pos(0,0)\\bord0\\shad0\\1c&H30B4FF&{al}\\p4}}m {x8:.0f} {y8-r:.0f} b {x8+K:.0f} {y8-r:.0f} {x8+r:.0f} {y8-K:.0f} {x8+r:.0f} {y8:.0f} {x8+r:.0f} {y8+K:.0f} {x8+K:.0f} {y8+r:.0f} {x8:.0f} {y8+r:.0f} {x8-K:.0f} {y8+r:.0f} {x8-r:.0f} {y8+K:.0f} {x8-r:.0f} {y8:.0f} {x8-r:.0f} {y8-K:.0f} {x8-K:.0f} {y8-r:.0f} {x8:.0f} {y8-r:.0f}\n"
            A+=f"Dialogue: 2,{ti},E,,0,0,0,,{{\\pos({X:.2f},{Y:.2f}){al}}}{tx.replace('|',chr(92)+'N')}\n"
open("sub.ass","w").write(A);open("lista.txt","w").write("".join(f"file '{os.path.abspath(s)}'\n" for s in M["segs"]))
AU=sys.argv[2] if len(sys.argv)>2 else "mezcla.wav"
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","lista.txt","-i",AU,"-map","0:v","-map","1:a","-t",str(T),"-vf","eq=saturation=1.05:contrast=1.02:gamma=1.05,vignette=PI/11,ass=sub.ass","-c:v","libx264","-preset","medium","-crf","30","-c:a","aac","-b:a","96k","-movflags","+faststart","-shortest",sys.argv[1] if len(sys.argv)>1 else "borrador.mp4"],check=True)
