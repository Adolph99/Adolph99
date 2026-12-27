"""Descarga de OpenStreetMap (Overpass) lo que usa tools/geometria.py, en la carpeta actual; lo que ya está no se repite."""
import urllib.request,urllib.parse,time,json,os
H="https://overpass.kumi.systems/api/interpreter"
Q=[(f"rel{i}",f'[out:json][timeout:50];rel({i});out geom;') for i in (5740656,5740657,11924323,16791070,3256775,10377668)]
V='["highway"~"^(motorway|trunk|primary)(_link)?$"]'
for n,b in enumerate(((8.05,-78.5,8.7,-77.6),(8.6,-79.3,9.4,-78.4),(8.8,-80.0,9.3,-79.3),(8.2,-80.8,9.0,-80.0))): Q.append((f"pan{n}",f'[out:json][timeout:50];way{b}{V};out geom tags;'))
for n,b in enumerate(((7.9,-76.9,8.3,-76.5),(7.4,-76.9,7.9,-76.3),(6.8,-76.6,7.4,-75.9),(6.2,-76.2,6.8,-75.4))): Q.append((f"col{n}",f'[out:json][timeout:50];way{b}{V};out geom tags;'))
Q.append(("pueblos",'[out:json][timeout:40];node(7.0,-78.5,8.8,-76.4)["place"~"^(town|village|city)$"]["name"];out;'))
Q.append(("tramo",'[out:json][timeout:50];way(7.5,-77.0,7.8,-76.6)["highway"~"^(secondary|tertiary|unclassified|track|construction|proposed)$"];out geom tags;'))
Q += [(f"rel{i}", f'[out:json][timeout:50];rel({i});out geom;') for i in (16791166, 16791102)]
Q += [("pan4", '[out:json][timeout:50];way(8.55,-78.6,9.15,-77.9)["highway"~"^(trunk|primary)$"];out geom tags;')]
Q += [(f"alaska{n}", f'[out:json][timeout:50];way{b}["highway"~"^(trunk|primary)$"]["ref"~"97"];out geom tags;') for n, b in enumerate(((58.0,-126.0,60.1,-121.5),(55.6,-124.0,58.0,-119.5)))]
for v in range(12):
    F=[q for q in Q if not os.path.exists(q[0]+".json")]
    if not F: break
    for k,q in F:
        try: b=urllib.request.urlopen(urllib.request.Request(H,urllib.parse.urlencode({"data":q}).encode(),{"User-Agent":"map-video-script/1.0"}),timeout=60).read(); d=json.loads(b); assert "remark" not in d,d.get("remark"); open(k+".json","wb").write(b); print(k,len(b),len(d["elements"]),flush=True); time.sleep(1.5)
        except Exception as e: print(k,repr(e)[:90],flush=True); time.sleep(6)
print("fin",[q[0] for q in Q if not os.path.exists(q[0]+".json")])
