"""Makes the Lime mortar materials."""
import bpy
from shades import make

NAME = 'Lime mortar'
MATERIALS = [('Lime mortar', (.50, .455, .375), .55), ('Clay mortar', (.265, .175, .105), .15)]   # name, colour, how many white lumps of lime


def mortar(name,colour,lime):
    k=make(name); M=k.math; mul=lambda a,*r:mul(M('MULTIPLY',a,r[0]),*r[1:]) if r else a; add=lambda a,*r:add(M('ADD',a,r[0]),*r[1:]) if r else a; sub=lambda *a:M('SUBTRACT',*a); tint=lambda c,t:k.mix(1.,c,t,'MULTIPLY')
    q=k.n('RGB',label='Mortar colour',name='Mortar colour'); q.outputs[0].default_value=(*colour,1); d=q.outputs[0]; p=k.uv
    def grains(scale,lo): v=k.n('TexVoronoi',feature='F1'); k.put(p,v.inputs['Vector']); v.inputs['Scale'].default_value=scale; s=k.n('SeparateColor'); k.put(v.outputs['Color'],s.inputs[0]); up=k.rng(v.outputs['Distance'],.10,.48,1.,0.); return s.outputs,mul(up,M('GREATER_THAN',s.outputs[0],lo))
    def warp(sc,by): w=k.n('TexNoise'); k.put(p,w.inputs['Vector']); w.inputs['Scale'].default_value=sc; w.inputs['Detail'].default_value=3; e=k.n('VectorMath',operation='MULTIPLY_ADD'); k.put(w.outputs['Color'],e.inputs[0]); k.put((by,by,0),e.inputs[1]); k.put(p,e.inputs[2]); return e.outputs[0]
    flat=p; p=warp(95,.017); sand,s1=grains(820,.35); grit,s2=grains(260,.86); lumps,s3=grains(88,.965); p=flat; broad=k.noise(p,4.5,6,.6); rough=k.noise(p,55,7,.68); pit=k.rng(k.noise(p,135,3,.5),.64,.72,0.,1.); drag=k.noise(k.mp(p,.25,(10,85,1)),1,4,.6)
    c=k.mix(k.rng(broad,.32,.68,0.,1.),tint(d,(.80,.77,.72)),tint(d,(1.14,1.13,1.10))); c=k.mix(k.rng(rough,.35,.68,.40,0.),c,tint(c,(.66,.62,.56)))
    c=k.mix(mul(s1,.55),c,k.mix(sand[1],tint(d,(.52,.44,.36)),tint(d,(1.45,1.40,1.30)))); c=k.mix(mul(s2,.75),c,k.mix(grit[1],(.13,.105,.085),(.46,.38,.29))); c=k.mix(mul(k.rng(s3,.15,.35,0.,1.),lime),c,(.74,.71,.64)); c=k.mix(mul(pit,.7),c,tint(d,(.32,.28,.25)))
    c=k.mix(mul(k.att('wear'),.45),c,tint(d,(1.30,1.28,1.24))); c=k.mix(mul(k.att('cavity'),.75),c,tint(d,(.26,.23,.20))); c=k.mix(mul(k.att('grime'),k.rng(k.noise(k.ob,7,7,.7),.3,.7,.25,1.),.75),c,(.13,.10,.07)); c=k.mix(mul(k.att('damp'),.6),c,tint(c,(.42,.39,.36)))
    s=M('MINIMUM',k.att('soot'),1.); ow=tint(c,(.46,.40,.33)); c=k.mix(k.rng(s,0.,.5,0.,.92),c,ow); c=k.mix(k.rng(s,.35,1.,0.,.93),c,k.mix(.35,(.015,.014,.013),tint(c,(.10,.095,.09))))
    k.L(c,k.b.inputs['Base Color']); k.put(k.rng(k.att('damp'),0,1,.94,.60),k.b.inputs['Roughness']); k.b.inputs['Specular IOR Level'].default_value=.25
    n=k.bump(add(mul(broad,.5),mul(drag,.18)),.010,.7); n=k.bump(sub(rough,mul(pit,.9)),.0030,.85,n); n=k.bump(add(mul(s1,.4),s2,mul(s3,.8)),.00075,.9,n); k.L(n,k.b.inputs['Normal']); k.m.diffuse_color=(*colour,1); return k.m


def build():
    for a in MATERIALS: mortar(*a)
    for m in bpy.data.materials: m.asset_mark(); m.use_fake_user = True
