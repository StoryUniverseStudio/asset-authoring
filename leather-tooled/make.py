"""Makes the Tooled leather materials.

The carving is drawn by draw_pattern.py. Run that first if you change it.
"""
import bpy, math, os
import library

NAME = 'Tooled leather'
FILES = {'': '8K', ' - 4K': '4K', ' - 1K': '1K'}   # one Blender file for each size of picture
REPEAT, TURN, DEPTH = .26, .35, .0021   # size of one repeat of the carving, how far it is turned, and how deep it is
MATERIALS = [   # name, colour, carved
    ('Tooled leather', (.36, .205, .105), True),
    ('Dark tooled leather', (.22, .110, .050), True),
    ('Smooth tan leather', (.235, .115, .054), False),
    ('Black leather', (.012, .010, .009), False),
]
THREADS = [('White thread', (.80, .77, .70), (.62, .58, .50)), ('Cream thread', (.72, .62, .45), (.52, .43, .29)), ('Brown thread', (.20, .085, .040), (.11, .045, .022))]   # name, light colour, dark colour


def make(name,tex,maps):
    m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; N=T.nodes; L=T.links.new; b=N['Principled BSDF']; x=[0]
    class K: pass
    k=K(); k.m,k.b,k.L,k.N,k.maps=m,b,L,N,maps
    def n(t,**kw):
        q=N.new('ShaderNode'+t); x[0]+=1; q.location=(-2400+(x[0]%8)*240,500-(x[0]//8)*330)
        for a,v in kw.items(): setattr(q,a,v)
        return q
    def put(v,s):
        if isinstance(v,(int,float)): s.default_value=v
        elif isinstance(v,tuple): s.default_value=(*v,1) if len(s.default_value)==4 else v
        else: L(v,s)
    def math(op,*a,clamp=False):
        q=n('Math',operation=op,use_clamp=clamp); [put(v,q.inputs[i]) for i,v in enumerate(a)]; return q.outputs[0]
    def rng(v,a,c,d,e): q=n('MapRange'); [put(w,q.inputs[i]) for i,w in enumerate((v,a,c,d,e))]; return q.outputs[0]
    def mix(f,a,c,mode='MIX'): q=n('Mix',data_type='RGBA',blend_type=mode); put(f,q.inputs[0]); put(a,q.inputs[6]); put(c,q.inputs[7]); return q.outputs[2]
    def att(a): q=n('Attribute',attribute_name=a); return q.outputs[2]
    def noise(v,sc,det=4,r=.6): q=n('TexNoise'); put(v,q.inputs['Vector']); q.inputs['Scale'].default_value=sc; q.inputs['Detail'].default_value=det; q.inputs['Roughness'].default_value=r; return q.outputs[0]
    def mp(v,rot,sc): q=n('Mapping'); put(v,q.inputs[0]); q.inputs[2].default_value=(0,0,rot); q.inputs[3].default_value=sc; return q.outputs[0]
    def img(kind,v,box=0):
        q=n('TexImage'); q.image=bpy.data.images.load(f'{maps}/{tex}_{kind}.jpg',check_existing=True); q.image.colorspace_settings.name='sRGB' if kind=='Color' else 'Non-Color'; put(v,q.inputs[0])
        if box: q.projection='BOX'; q.projection_blend=box
        return q.outputs[0]
    def hsv(c,s,v): q=n('HueSaturation'); q.inputs['Saturation'].default_value=s; q.inputs['Value'].default_value=v; put(c,q.inputs['Color']); return q.outputs[0]
    def bump(h,dist,st=1.,nrm=None):
        q=n('Bump'); q.inputs['Strength'].default_value=st; q.inputs['Distance'].default_value=dist; put(h,q.inputs['Height'])
        if nrm is not None: L(nrm,q.inputs['Normal'])
        return q.outputs[0]
    k.n,k.put,k.math,k.rng,k.mix,k.att,k.noise,k.mp,k.img,k.hsv,k.bump=n,put,math,rng,mix,att,noise,mp,img,hsv,bump
    k.ob=n('TexCoord').outputs['Object']; k.uv=n('UVMap',uv_map='UVMap').outputs[0]; return k


def dirty(k,c,r,col=(.17,.125,.08),amt=.8):
    g=k.math('MULTIPLY',k.att('grime'),k.rng(k.noise(k.ob,6,8,.7),.3,.7,.25,1.)); return k.mix(k.math('MULTIPLY',g,amt),c,col),k.mix(g,r,(.95,.95,.95))


def leather(maps,name,dye,carved):
    k=make(name,'brown_leather',maps); R=.40; v1=k.mp(k.uv,0,(1/R,1/R,1)); a=k.n('Mapping'); k.L(k.uv,a.inputs[0]); a.inputs[1].default_value=(.41,.23,0); a.inputs[2].default_value=(0,0,1.9); a.inputs[3].default_value=(1/R/1.09,1/R/1.09,1); v2=a.outputs[0]; f=k.rng(k.noise(k.uv,5,3),.45,.55,0,1)   # two copies, blended in patches, so that the repeat doesn't show
    def pair(kind): return k.mix(f,k.img(kind,v1),k.img(kind,v2))
    q=k.n('RGB',label='Leather colour',name='Leather colour'); q.outputs[0].default_value=(*dye,1); d=q.outputs[0]
    bw=k.hsv(pair('Color'),0.,1.); mul=lambda c,t,fac=1.:k.mix(fac,c,t,'MULTIPLY'); c=k.mix(k.rng(bw,.03,.28,0,1),mul(d,(.50,.46,.42)),mul(d,(1.5,1.45,1.35))); c=k.mix(k.rng(k.noise(k.uv,3.1,6),.35,.68,0,.6),c,mul(c,(.55,.50,.46))); c=k.mix(k.math('MULTIPLY',k.att('tone'),.25),c,mul(c,(.6,.55,.5)))
    edge=k.att('edge'); wear=k.math('MULTIPLY',k.att('wear'),k.rng(k.noise(k.uv,26,6,.7),.35,.65,.2,1.)); c=k.mix(k.math('MULTIPLY',edge,.75),c,mul(d,(.22,.20,.18))); c=k.mix(k.math('MULTIPLY',wear,.55),c,mul(k.mix(.35,d,(.30,.18,.10)),(1.55,1.5,1.4))); c=k.mix(k.math('MULTIPLY',k.att('cavity'),.8),c,mul(d,(.16,.14,.13)))
    scratch=k.rng(k.noise(k.mp(k.uv,.5,(14,320,1)),1,3,.6),.66,.72,0,.35); c=k.mix(scratch,c,mul(k.mix(.3,d,(.30,.18,.10)),(1.5,1.5,1.5)))
    r=k.rng(pair('Roughness'),0,1,.30,.80); r=k.mix(k.math('MULTIPLY',edge,.6),r,(.30,.30,.30)); r=k.mix(k.math('MULTIPLY',wear,.5),r,(.34,.34,.34)); c,r=dirty(k,c,r,(.14,.10,.065),.55); c=k.mix(k.math('MULTIPLY',k.att('damp'),.6),c,mul(d,(.3,.28,.26))); r=k.mix(k.math('MULTIPLY',k.att('damp'),.8),r,(.22,.22,.22)); c=k.mix(k.math('MULTIPLY',k.att('soot'),.9),c,(.014,.013,.012))
    k.L(c,k.b.inputs['Base Color']); k.L(r,k.b.inputs['Roughness']); k.b.inputs['Specular IOR Level'].default_value=.45
    n=k.n('NormalMap'); n.uv_map='UVMap'; n.inputs[0].default_value=1.1; k.L(pair('NormalGL'),n.inputs[1]); k.L(k.bump(k.noise(k.uv,420,4,.6),.0002,.35,n.outputs[0]),k.b.inputs['Normal']); return carve(k) if carved else k.m


def fibre(name,light,dark):
    k=make(name,'',''); f=k.noise(k.mp(k.uv,0,(60,1500,1)),1,5,.65); c=k.mix(k.rng(f,.32,.68,0,1),dark,light); c=k.mix(k.rng(k.noise(k.ob,7,5),.35,.7,0,.4),c,tuple(a*.72 for a in light)); c=k.mix(k.math('MULTIPLY',k.att('cavity'),.8),c,tuple(a*.22 for a in dark)); r=(.85,.85,.85); c,r=dirty(k,c,r,(.10,.075,.05),.75); c=k.mix(k.math('MULTIPLY',k.att('wear'),.4),c,tuple(min(a*1.25,1) for a in light)); c=k.mix(k.math('MULTIPLY',k.att('damp'),.55),c,tuple(a*.35 for a in dark)); c=k.mix(k.math('MULTIPLY',k.att('soot'),.9),c,(.014,.013,.012))
    k.L(c,k.b.inputs['Base Color']); k.L(r,k.b.inputs['Roughness']); k.b.inputs['Specular IOR Level'].default_value=.25; k.b.inputs['Sheen Weight'].default_value=.1; k.L(k.bump(f,.0003,.8),k.b.inputs['Normal']); return k.m


def carve(k):   # presses the pattern in and darkens the background. The plain attribute leaves it out
    b=k.b; v=k.mp(k.uv,TURN,(1/REPEAT,1/REPEAT,1)); q=k.n('TexImage'); q.image=bpy.data.images.load(k.maps+'/scroll_Height.png',check_existing=True); q.image.colorspace_settings.name='Non-Color'; q.interpolation='Cubic'; k.L(v,q.inputs[0])
    plain=k.att('plain'); h=k.math('ADD',k.math('MULTIPLY',q.outputs[0],k.math('SUBTRACT',1.,plain)),k.math('MULTIPLY',plain,.75)); c,r,n=(b.inputs[i].links[0].from_socket for i in ('Base Color','Roughness','Normal'))
    s=k.n('VectorMath',operation='SCALE'); k.L(c,s.inputs[0]); k.L(k.rng(h,.02,.72,.30,1.),s.inputs['Scale']); k.L(s.outputs[0],b.inputs['Base Color'])
    k.L(k.math('ADD',r,k.rng(h,.05,.5,.16,0.),clamp=True),b.inputs['Roughness']); k.L(k.bump(h,DEPTH,1.,n),b.inputs['Normal']); return k.m


def build(end):
    maps = os.path.join(library.FOLDER, 'leather-tooled', 'maps', FILES[end])
    for name, colour, carved in MATERIALS: m = leather(maps, name, colour, carved); m.asset_mark(); m.use_fake_user = True; m.diffuse_color = (*colour, 1)
    for name, light, dark in THREADS: m = fibre(name, light, dark); m.asset_mark(); m.use_fake_user = True; m.diffuse_color = (*light, 1)
