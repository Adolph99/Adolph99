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
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
for a,b,x in M["sub"]: A+=f"Dialogue: 0,{ts(a)},{ts(b)},{'R' if x[0]=='@' else 'S'},,0,0,0,,"+("{\\fad(350,250)}"+x[1:] if x[0]=="@" else x)+"\n"
open("sub.ass","w").write(A);open("lista.txt","w").write("".join(f"file '{os.path.abspath(s)}'\n" for s in M["segs"]))
mus="/home/user/Adolph99/granjero-omaha-video/public/memorias.ogg"
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","lista.txt","-stream_loop","-1","-i",mus,"-t",str(T),"-vf","eq=saturation=1.04:contrast=1.03,vignette=PI/6.5,ass=sub.ass","-af",f"volume=0.55,afade=t=in:d=1.5,afade=t=out:st={T-3.5}:d=3.5","-c:v","libx264","-preset","medium","-crf","25","-c:a","aac","-b:a","112k","-movflags","+faststart","-shortest",sys.argv[1] if len(sys.argv)>1 else "borrador.mp4"],check=True)
