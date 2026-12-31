"""Short names for making materials out of shader nodes. Every material's make.py uses this.

Changing something here changes every material that uses it, so make them all again and compare them.
"""


import bpy, os


KNOTS = ((.213, .020, .05), (.325, .022, .05), (.298, .060, .05), (.184, .073, .05), (.240, .183, .11), (.230, .390, .11), (.312, .525, .08), (.285, .602, .05), (.205, .643, .05), (.176, .693, .05), (.230, .800, .11), (.298, .973, .06))   # every knot in the wood picture: across, down, and how much grain bends around it


class Shade:   # short names for shader nodes
    def __init__(self, t): self.t, self.n = t, 0
    def N(self, kind, **k):
        n = self.t.nodes.new(kind); n.location = ((self.n % 14) * 190, -(self.n // 14) * 330); self.n += 1; [setattr(n, a, b) for a, b in k.items()]; return n
    def put(self, v, s): self.t.links.new(v, s) if hasattr(v, 'links') else setattr(s, 'default_value', v)
    def m(self, op, *a, clamp=False):
        n = self.N('ShaderNodeMath', operation=op, use_clamp=clamp); [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def cl(self, v): return self.m('ADD', v, 0., clamp=True)
    def ramp(self, v, a, b, lo=0., hi=1.): n = self.N('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); [self.put(x, n.inputs[i]) for i, x in enumerate((v, a, b, lo, hi))]; return n.outputs[0]
    def at(self, p, scale): n = self.N('ShaderNodeVectorMath', operation='MULTIPLY'); self.put(p, n.inputs[0]); n.inputs[1].default_value = scale if isinstance(scale, tuple) else (scale,) * 3; return n.outputs[0]
    def noise(self, p, scale, detail=3., rough=.55): n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; self.put(self.at(p, scale), n.inputs['Vector']); return n.outputs[0]
    def cells(self, p, scale, feature='F1'): n = self.N('ShaderNodeTexVoronoi', feature=feature); n.inputs['Scale'].default_value = 1.; self.put(self.at(p, scale), n.inputs['Vector']); return n
    def mix(self, f, a, b, kind='MIX'):
        n = self.N('ShaderNodeMix', data_type='RGBA', blend_type=kind); self.put(f, n.inputs[0]); c = [s for s in n.inputs if s.type == 'RGBA']; [self.put(v if hasattr(v, 'links') else (*v, 1.), s) for v, s in zip((a, b), c)]; return next(o for o in n.outputs if o.type == 'RGBA')


def vec(q, v): n = q.N('ShaderNodeCombineColor'); [q.put(v, n.inputs[i]) for i in range(3)]; return n.outputs[0]


def make(name,T=None):   # short names for adding nodes, in a new material or in a node group
    m=None
    if T is None: m=bpy.data.materials.new(name); T=m.node_tree
    N=T.nodes; L=T.links.new; b=N.get('Principled BSDF'); x=[0]
    class K: pass
    k=K(); k.m,k.b,k.L,k.N=m,b,L,N
    def n(t,**kw):
        q=N.new(('' if t.startswith('NodeGroup') else 'ShaderNode')+t); x[0]+=1; q.location=(-2400+(x[0]%8)*240,500-(x[0]//8)*330)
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
    def hsv(c,s,v): q=n('HueSaturation'); q.inputs['Saturation'].default_value=s; q.inputs['Value'].default_value=v; put(c,q.inputs['Color']); return q.outputs[0]
    def bump(h,dist,st=1.,nrm=None):
        q=n('Bump'); q.inputs['Strength'].default_value=st; q.inputs['Distance'].default_value=dist; put(h,q.inputs['Height'])
        if nrm is not None: L(nrm,q.inputs['Normal'])
        return q.outputs[0]
    k.n,k.put,k.math,k.rng,k.mix,k.att,k.noise,k.mp,k.hsv,k.bump=n,put,math,rng,mix,att,noise,mp,hsv,bump
    k.ob=n('TexCoord').outputs['Object']; k.uv=n('UVMap',uv_map='UVMap').outputs[0]; return k


def tools(k):   # short names for the sums
    M=k.math; mul=lambda a,*r:mul(M('MULTIPLY',a,r[0]),*r[1:]) if r else a; add=lambda a,*r:add(M('ADD',a,r[0]),*r[1:]) if r else a; return M,mul,add,(lambda *a:M('SUBTRACT',*a))


def varied():
    """The wood picture is 70 cm wide, and all its knots are in one strip. This builds each board from the clear part, shuffled, and then places knots one at a time."""
    g=bpy.data.node_groups.new('Varied grain','ShaderNodeTree'); I=g.interface; I.new_socket('Vector',in_out='INPUT',socket_type='NodeSocketVector'); s=I.new_socket('Knots',in_out='INPUT',socket_type='NodeSocketFloat'); s.default_value=.4; s.min_value,s.max_value,s.subtype=0,1,'FACTOR'; s.description='How many knots. Some boards always have more than others'
    for n,t in(('Vector A','Vector'),('Vector B','Vector'),('Blend','Float'),('Knot','Vector'),('Knot blend','Float'),('Side A','Vector'),('Side B','Vector'),('Knot side','Vector')): I.new_socket(n,in_out='OUTPUT',socket_type='NodeSocket'+t)
    k=make('',g); M=k.math; i=k.n('NodeGroupInput').outputs; o=k.n('NodeGroupOutput').inputs; own=k.n('ObjectInfo').outputs['Random']; mul=lambda a,b:M('MULTIPLY',a,b); add=lambda a,*r:add(M('ADD',a,r[0]),*r[1:]) if r else a; sub=lambda a,b:M('SUBTRACT',a,b)
    def xyz(*a): q=k.n('CombineXYZ'); [k.put(v,q.inputs[j]) for j,v in enumerate(a)]; return q.outputs[0]
    def sep(v): q=k.n('SeparateXYZ'); k.put(v,q.inputs[0]); return q.outputs
    def rnd(a,b,c): q=k.n('TexWhiteNoise',noise_dimensions='3D'); k.put(xyz(a,b,add(mul(own,977.),c)),q.inputs['Vector']); return sep(q.outputs['Color'])
    flip=lambda r:sub(mul(M('GREATER_THAN',r,.5),2.),1.)
    u,v,_=sep(i[0]); wob=k.noise(i[0],9.,3); fuzz=k.noise(i[0],34.,3); t=add(mul(u,2.),mul(own,13.))
    for j,half in enumerate((0.,.5)):   # clear wood, in overlapping lengths of 35 cm
        cell=M('FLOOR',add(t,half)); at=sub(M('FRACT',add(t,half)),.5); r=rnd(cell,j*41.,0.); z=rnd(cell,j*41.,5.); fu,fv=flip(z[0]),flip(z[1]); k.put(xyz(add(mul(mul(at,fu),.5),.68,mul(r[0],.06)),add(mul(v,fv),r[1]),0.),o[('Vector A','Vector B')[j]]); k.put(xyz(fu,fv,1.),o[('Side A','Side B')[j]])
    far=add(M('ABSOLUTE',sub(M('FRACT',t),.5)),mul(sub(wob,.5),.16)); q=k.n('MapRange',interpolation_type='SMOOTHSTEP'); [k.put(w,q.inputs[z]) for z,w in enumerate((far,.19,.33,0.,1.))]; k.put(q.outputs[0],o['Blend'])
    LU,LV=.75,.17; a=add(M('DIVIDE',u,LU),mul(own,31.)); ring=M('FLOOR',a); w=rnd(ring,3.,11.); b=add(M('DIVIDE',v,LV),mul(w[1],7.),mul(own,17.)); row=M('FLOOR',b); r=rnd(ring,row,23.); z=rnd(ring,row,37.); p=rnd(ring,row,53.)   # branches grow in rings, so knots do too
    size=k.rng(z[0],0,1,.72,1.22); du=mul(sub(M('FRACT',a),add(.28,mul(w[0],.44),mul(sub(p[0],.5),.12))),LU); dv=mul(sub(M('FRACT',b),add(.5,mul(sub(r[2],.5),.36))),LV); fu,fv=flip(z[1]),flip(z[2])
    ramp=k.n('ValToRGB'); e=ramp.color_ramp; e.interpolation='CONSTANT'
    while len(e.elements)<len(KNOTS): e.elements.new(.5)
    for j in range(len(KNOTS)): e.elements[j].position=j/len(KNOTS)
    for j,(x,y,far_) in enumerate(KNOTS): e.elements[j].color=(x,1-y,far_,1)
    k.put(r[1],ramp.inputs[0]); c=k.n('SeparateColor'); k.put(ramp.outputs[0],c.inputs[0]); c=c.outputs; k.put(xyz(add(c[0],M('DIVIDE',mul(du,fu),size)),add(c[1],M('DIVIDE',mul(dv,fv),size)),0.),o['Knot']); k.put(xyz(fu,fv,1.),o['Knot side'])
    d=M('SQRT',add(M('POWER',M('DIVIDE',du,mul(c[2],size)),2.),M('POWER',M('DIVIDE',dv,mul(size,.034)),2.))); q=k.n('MapRange',interpolation_type='SMOOTHSTEP'); [k.put(w_,q.inputs[n]) for n,w_ in enumerate((add(d,mul(sub(fuzz,.5),.35)),.50,.94,1.,0.))]
    many=mul(i['Knots'],k.rng(rnd(1.,2.,71.)[0],0,1,.25,1.75)); k.put(mul(q.outputs[0],M('LESS_THAN',r[0],many)),o['Knot blend']); return g


def unrepeat(m,knots=.66):
    """Swaps each wood picture for a shuffled one."""
    T=m.node_tree; g=bpy.data.node_groups.get('Varied grain') or varied(); q=T.nodes.new('ShaderNodeGroup'); q.node_tree=g; q.name=q.label='Varied grain'; q.inputs['Knots'].default_value=knots; L=T.links.new; pics=[x for x in T.nodes if x.type=='TEX_IMAGE']; L(pics[0].inputs[0].links[0].from_socket,q.inputs[0]); q.location=(pics[0].location.x-240,pics[0].location.y)
    for x in pics:
        out=[l.to_socket for l in x.outputs[0].links]; got=[]
        for j,(v,side) in enumerate((('Vector A','Side A'),('Vector B','Side B'),('Knot','Knot side'))):
            y=x if not j else T.nodes.new('ShaderNodeTexImage'); y.image=x.image; y.interpolation=x.interpolation; y.location=(x.location.x,x.location.y-280*j); L(q.outputs[v],y.inputs[0]); c=y.outputs[0]
            if 'Normal' in x.image.name:   # a flipped piece of wood needs its bumps flipped back
                h=T.nodes.new('ShaderNodeVectorMath'); h.operation='MULTIPLY_ADD'; L(q.outputs[side],h.inputs[0]); h.inputs[1].default_value=(-.5,-.5,-.5); h.inputs[2].default_value=(.5,.5,.5); n=T.nodes.new('ShaderNodeVectorMath'); n.operation='MULTIPLY_ADD'; L(c,n.inputs[0]); L(q.outputs[side],n.inputs[1]); L(h.outputs[0],n.inputs[2]); c=n.outputs[0]
            got.append(c)
        a=got[0]
        for f,b in(('Blend',got[1]),('Knot blend',got[2])): mix=T.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; L(q.outputs[f],mix.inputs[0]); L(a,mix.inputs[6]); L(b,mix.inputs[7]); a=mix.outputs[2]
        [L(a,z) for z in out]


def family(name, settings, looks, outputs, body, attributes=('wear', 'cavity', 'grime', 'damp'), tile=1., finish=None):
    """Makes one shader group and a material for every look. `settings` is a list of (name, type, value), and the first is the main colour. A fourth item is the highest value, where that isn't 1. `body` gets (q, settings, attributes, map moved by a random amount for each object, map) and returns a value for each of `outputs`."""
    g = bpy.data.node_groups.new(name, 'ShaderNodeTree'); I = g.interface
    for n, t, d, *top in settings:
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t); s.default_value = d
        if t == 'Float': s.min_value, s.max_value = 0., top[0] if top else 1.; s.subtype = 'NONE' if top else 'FACTOR'
    kinds = {'Base Color': ('Colour', 'Color'), 'Metallic': ('Metal', 'Float'), 'Roughness': ('Roughness', 'Float'), 'Normal': ('Normal', 'Vector'), 'Coat Weight': ('Varnish', 'Float'), 'Sheen Weight': ('Sheen', 'Float'), 'Specular IOR Level': ('Reflection', 'Float')}
    for o in outputs: I.new_socket(kinds[o][0], in_out='OUTPUT', socket_type='NodeSocket' + kinds[o][1])
    q = Shade(g); gi = q.N('NodeGroupInput').outputs; out = q.N('NodeGroupOutput'); at = {a: q.N('ShaderNodeAttribute', attribute_name=a).outputs['Fac'] for a in attributes}
    uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; off = q.N('ShaderNodeVectorMath', operation='SCALE'); off.inputs[0].default_value = (13.7 * tile, 5.9 * tile, 3.1 * tile); q.put(q.N('ShaderNodeObjectInfo').outputs['Random'], off.inputs['Scale']); j = q.N('ShaderNodeVectorMath', operation='ADD'); q.put(uv, j.inputs[0]); q.put(off.outputs[0], j.inputs[1])
    for i, v in enumerate(body(q, gi, at, j.outputs[0], uv)): q.put(v, out.inputs[i])
    for look, vals in looks.items():
        m = bpy.data.materials.new(look); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = name; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, w in zip(n.inputs, vals): s.default_value = (*w, 1) if isinstance(w, tuple) else w
        for s, d in zip(n.outputs, outputs): t.links.new(s, bs.inputs[d])
        if finish: finish(m, bs)
        m.asset_mark(); m.use_fake_user = True


def lift(q, high):   # turns heights in metres into bumps
    b = q.N('ShaderNodeBump'); b.inputs['Strength'].default_value = 1.; b.inputs['Distance'].default_value = 1.; q.put(high, b.inputs['Height']); return b.outputs[0]


def scratches(q, p, kinds):   # thin straight scratches. Each kind is (size along and across, turn, how many)
    s = 0.
    for size, turn, few in kinds: t = q.N('ShaderNodeVectorRotate', rotation_type='Z_AXIS'); q.put(p, t.inputs['Vector']); t.inputs['Angle'].default_value = turn; s = q.m('MAXIMUM', s, q.mul(q.ramp(q.noise(t.outputs[0], (*size, 1.), 2.), few, few + .08), q.ramp(q.noise(t.outputs[0], 14., 2.), .50, .66)))
    return s
