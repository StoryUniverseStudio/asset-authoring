"""Makes the Window glass materials."""
import bpy
from shades import make

NAME = 'Window glass'
MATERIALS = [('Window glass', 1., .5), ('Dirty window glass', 1., 1.), ('Clear window glass', .22, .08)]   # name, how uneven, how dirty


def glass(name,uneven,dirt):
    k=make(name); M=k.math; mul=lambda a,*r:mul(M('MULTIPLY',a,r[0]),*r[1:]) if r else a; add=lambda a,*r:add(M('ADD',a,r[0]),*r[1:]) if r else a; sub=lambda *a:M('SUBTRACT',*a)
    own=k.n('ObjectInfo').outputs['Random']; at=k.n('CombineXYZ'); k.put(mul(own,53.),at.inputs[0]); k.put(mul(own,17.),at.inputs[1]); v=k.n('VectorMath',operation='ADD'); k.put(k.uv,v.inputs[0]); k.put(at.outputs[0],v.inputs[1]); p=v.outputs[0]
    # crown glass was spun into a disc, so each pane has faint rings, all from a middle somewhere outside it
    mid=k.n('CombineXYZ'); k.put(k.rng(k.math('FRACT',mul(own,7.31)),0,1,-.42,.42),mid.inputs[0]); k.put(k.rng(k.math('FRACT',mul(own,3.17)),0,1,.30,.55),mid.inputs[1]); d=k.n('VectorMath',operation='DISTANCE'); k.put(k.uv,d.inputs[0]); k.put(mid.outputs[0],d.inputs[1]); r=add(d.outputs['Value'],mul(k.noise(p,6,3),.03))
    ring=k.noise(k.mp(r,0,(30,1,1)),1,0,.5); wave=k.noise(p,7,0,.4); ripple=k.noise(k.mp(p,.5,(18,46,1)),1,0,.4)
    b=k.n('TexVoronoi',feature='F1'); stretch=k.mp(p,.7,(48,88,1)); k.put(stretch,b.inputs['Vector']); few=k.n('SeparateColor'); k.put(b.outputs['Color'],few.inputs[0]); seed=mul(k.rng(b.outputs['Distance'],.0,.085,1.,0.),k.math('GREATER_THAN',few.outputs[0],.93))   # small stretched bubbles, called seeds
    n=k.bump(add(mul(wave,.80),mul(ring,.18),mul(ripple,.02)),.00085*uneven,1.); n=k.bump(seed,.0006*uneven,.9,n)
    film=mul(add(mul(k.rng(k.noise(p,14,7,.68),.35,.72,.0,.30),1.),mul(k.att('grime'),k.rng(k.noise(p,38,6,.7),.25,.65,.25,1.))),dirt); streak=mul(k.rng(k.noise(k.mp(p,0,(60,3.2,1)),1,4,.6),.55,.75,0.,.22),dirt); film=k.math('MINIMUM',add(film,streak),.92)
    k.b.inputs['Base Color'].default_value=(.885,.945,.905,1); k.b.inputs['IOR'].default_value=1.52; k.b.inputs['Transmission Weight'].default_value=1.; k.put(k.rng(film,0,1,.012,.10),k.b.inputs['Roughness']); k.L(n,k.b.inputs['Normal'])
    haze=k.n('BsdfDiffuse'); haze.inputs['Color'].default_value=(.36,.33,.28,1); m1=k.n('MixShader'); k.put(mul(film,.55),m1.inputs[0]); k.L(k.b.outputs[0],m1.inputs[1]); k.L(haze.outputs[0],m1.inputs[2])
    clear=k.n('BsdfTransparent'); k.put(k.mix(film,(.90,.95,.92),(.50,.47,.41)),clear.inputs[0]); lp=k.n('LightPath'); see=M('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']); m2=k.n('MixShader'); k.L(see,m2.inputs[0]); k.L(m1.outputs[0],m2.inputs[1]); k.L(clear.outputs[0],m2.inputs[2]); k.L(m2.outputs[0],k.N['Material Output'].inputs['Surface'])   # daylight goes straight through, so rooms light up properly
    k.m.diffuse_color=(.75,.85,.82,.35); return k.m


def build():
    for a in MATERIALS: glass(*a)
    for m in bpy.data.materials: m.asset_mark(); m.use_fake_user = True
