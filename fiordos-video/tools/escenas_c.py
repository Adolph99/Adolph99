# cierre con detalle de roca y brezal de cerca (lo que el satelite de 10 m no tiene); mismo movimiento de camara
import os
S=os.path.dirname(os.path.abspath(__file__));src=open(S+'/escenas.py').read();i=src.index('if __name__=="__main__":')
extra='''
_c0=cierre
def cierre():
    f=_c0();m=bpy.data.materials["terreno"];n,l=m.node_tree.nodes,m.node_tree.links
    for q in n:
        if q.type=='MAP_RANGE' and abs(q.inputs["From Max"].default_value-.60)<1e-4 and abs(q.inputs["From Min"].default_value-.84)<1e-4: q.inputs["From Min"].default_value=1.0;q.inputs["From Max"].default_value=.72
    b=n["Principled BSDF"];ent=b.inputs["Base Color"].links[0].from_socket;g=[q for q in n if q.type=='NEW_GEOMETRY'][0]
    ult=ent
    for esc,lo,hi in ((55,.62,1.42),(260,.70,1.32)):   # manchas de ~20 m y ~4 m
        t=n.new("ShaderNodeTexNoise");t.inputs["Scale"].default_value=esc;t.inputs["Detail"].default_value=5;t.inputs["Roughness"].default_value=.66;l.new(g.outputs["Position"],t.inputs["Vector"])
        r=n.new("ShaderNodeMapRange");r.inputs["From Min"].default_value=.32;r.inputs["From Max"].default_value=.68;r.inputs["To Min"].default_value=lo;r.inputs["To Max"].default_value=hi;l.new(t.outputs[0],r.inputs[0])
        v=n.new("ShaderNodeVectorMath");v.operation='SCALE';l.new(ult,v.inputs[0]);l.new(r.outputs[0],v.inputs["Scale"]);ult=v.outputs[0]
    l.new(ult,b.inputs["Base Color"]);return f
ESC["cierre"]=(cierre,ESC["cierre"][1])
'''
exec(compile(src[:i]+extra+src[i:],S+'/escenas.py','exec'))
