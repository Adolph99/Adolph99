import os,json,hashlib,shutil,importlib.util,m16
sp=importlib.util.spec_from_file_location("a",m16.S+"/m16_a.py");A=importlib.util.module_from_spec(sp);sp.loader.exec_module(A);os.chdir(m16.S);A.S=m16.S
def segn(M,i,p,k0,k1): return f"seg16/{i:02d}_{hashlib.md5(json.dumps([p[2:4],k0,k1,M.W,M.FRE.get(p[3][0],M.FR),M.DIR]).encode()).hexdigest()[:8]}.mp4"
a=[(i,*q) for i,q in enumerate(A.planos()) if q[0][2]=="3"];b=[(i,*q) for i,q in enumerate(m16.planos()) if q[0][2]=="3"]
k=0;R=[]
for y in b:
    while a[k][1][0]!=y[1][0] or a[k][1][3][0]!=y[1][3][0]: k+=1
    x=a[k];k+=1;assert x[3]-x[2]==y[3]-y[2],(x,y);R.append((x,y))
os.rename("f16","f16_v");os.makedirs("f16")
for x,y in R:
    o,n=[f"{z[0]:02d}_{z[1][3][0]}" for z in (x,y)];os.rename("f16_v/"+o,"f16/"+n);so,sn=segn(A,*x),segn(m16,*y)
    if so!=sn and x[1][3]==y[1][3] and os.path.exists(so): shutil.copy2(so,sn)
print("sin usar",os.listdir("f16_v"));[os.rename("f16_v/"+d,"viejo/v2_"+d) for d in os.listdir("f16_v")];os.rmdir("f16_v")
