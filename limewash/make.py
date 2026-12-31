"""Makes the Limewash materials."""
import bpy
import library
from shades import make, unrepeat

NAME = 'Limewash'
FILES = ('', ' - 4K', ' - 1K')   # one Blender file for each size of picture
COLOUR = (.71, .675, .595)   # old limewash is never pure white
ON = {'wood-pine/Pine wood': {'Pine': 'Limewashed pine', 'Pine end grain': 'Limewashed pine end grain'}, 'stone-weathered/Weathered stone': {'Weathered stone': 'Limewashed stone'}}   # file: its material, and the new name


def coat():
    """The limewash itself, as a node group that goes over any other material."""
    g=bpy.data.node_groups.new('Limewash coat','ShaderNodeTree'); I=g.interface
    def S(n,t,d=None,out=False,tip=''):
        s=I.new_socket(n,in_out='OUTPUT' if out else 'INPUT',socket_type='NodeSocket'+t); s.description=tip
        if d is not None: s.default_value=d
        return s
    S('Color','Color',(.3,.2,.1,1)); S('Roughness','Float',.7); S('Normal','Vector').hide_value=True
    for n,d,tip in(('Coverage',.86,'0 is almost none left, and 1 is freshly painted'),('Thickness',.5,'Thin and streaky, or many coats'),('Brush marks',1.,'Streaks along U'),('Flaking',.35,'Bare patches with sharp edges'),('Age',.4,'Yellowed and stained')): s=S(n,'Float',d,tip=tip); s.min_value,s.max_value,s.subtype=0,1,'FACTOR'
    S('Color','Color',out=True); S('Roughness','Float',out=True); S('Normal','Vector',out=True)
    k=make('',g); i=k.n('NodeGroupInput').outputs; o=k.n('NodeGroupOutput').inputs; M=k.math; mul=lambda a,*r:mul(M('MULTIPLY',a,r[0]),*r[1:]) if r else a; add=lambda a,*r:add(M('ADD',a,r[0]),*r[1:]) if r else a; sub=lambda *a:M('SUBTRACT',*a); cl=lambda v:M('MAXIMUM',M('MINIMUM',v,1.),0.)
    own=k.n('ObjectInfo').outputs['Random']; sh=k.n('CombineXYZ'); k.put(mul(own,37.),sh.inputs[0]); k.put(mul(own,91.),sh.inputs[1]); v=k.n('VectorMath',operation='ADD'); k.put(k.uv,v.inputs[0]); k.put(sh.outputs[0],v.inputs[1]); p=v.outputs[0]   # every board is brushed differently
    bend=k.n('VectorMath',operation='MULTIPLY_ADD'); w=k.n('TexNoise'); k.put(p,w.inputs['Vector']); w.inputs['Scale'].default_value=2.5; k.put(w.outputs['Color'],bend.inputs[0]); k.put((.05,.05,0),bend.inputs[1]); k.put(p,bend.inputs[2]); q=bend.outputs[0]
    brush=k.noise(k.mp(q,0,(5,190,1)),1,5,.68); hairs=k.noise(k.mp(q,0,(14,900,1)),1,3,.6); loads=k.noise(k.mp(q,0,(2.2,7.,1)),1,4,.6); patch=k.noise(p,5.5,7,.62); fine=k.noise(p,260,4,.65)
    streak=add(mul(brush,.62),mul(hairs,.38)); full=add(mul(i['Coverage'],1.55),mul(sub(loads,.5),.55),-.42)
    rub=mul(k.att('wear'),k.rng(k.noise(p,24,6,.7),.30,.62,.35,1.15)); grain=k.n('RGBToBW'); k.put(i['Color'],grain.inputs[0]); held=k.rng(grain.outputs[0],.05,.36,-.26,.16)   # the dark, raised grain loses its white first
    a=cl(k.rng(sub(add(full,mul(sub(i['Thickness'],.5),.5),held,mul(sub(streak,.5),i['Brush marks'],1.9)),mul(rub,1.25)),.36,.98,0,1)); a=mul(a,k.rng(i['Coverage'],0,1,.82,.985))
    edge=add(patch,mul(sub(fine,.5),.045)); gone=M('GREATER_THAN',edge,k.rng(i['Flaking'],0,1,.76,.47)); lip=k.rng(edge,sub(k.rng(i['Flaking'],0,1,.76,.47),.022),k.rng(i['Flaking'],0,1,.76,.47),0.,1.)   # flakes: a hard edge, slightly lifted
    a=mul(a,sub(1.,mul(gone,.93))); cell=k.n('TexVoronoi',feature='DISTANCE_TO_EDGE'); k.put(q,cell.inputs['Vector']); cell.inputs['Scale'].default_value=62; crack=mul(k.rng(cell.outputs[0],.0,.035,1.,0.),k.rng(k.noise(p,3.4,3),.50,.62,0.,1.),i['Thickness']); a=mul(a,sub(1.,mul(crack,.35)))
    c=k.n('RGB',label='Limewash colour',name='Limewash colour'); c.outputs[0].default_value=(*COLOUR,1); c=c.outputs[0]; c=k.mix(k.rng(loads,.35,.7,.22,0.),c,k.mix(1.,c,(.84,.82,.78),'MULTIPLY')); c=k.mix(mul(i['Age'],k.rng(k.noise(p,1.3,6,.65),.38,.68,.05,.95)),c,k.mix(1.,c,(.86,.74,.54),'MULTIPLY'))
    drip=k.noise(k.mp(k.ob,0,(9,9,.7)),1,5,.6); c=k.mix(mul(i['Age'],k.rng(drip,.56,.74,0.,.5)),c,k.mix(1.,c,(.66,.55,.40),'MULTIPLY'))
    c=k.mix(mul(k.att('cavity'),.80),c,(.10,.080,.060)); c=k.mix(mul(k.att('grime'),k.rng(k.noise(k.ob,7,7,.7),.3,.7,.25,1.),.8),c,(.17,.13,.09)); c=k.mix(mul(k.att('soot'),.92),c,(.020,.018,.016))
    k.put(k.mix(a,i['Color'],c),o['Color']); k.put(k.math('ADD',mul(i['Roughness'],sub(1.,a)),mul(a,.93)),o['Roughness'])
    h=add(mul(a,.45),mul(streak,a,i['Brush marks'],.45),mul(lip,sub(1.,gone),.35),mul(fine,a,.10),mul(crack,-.25)); k.put(k.bump(h,.00055,1.,i['Normal']),o['Normal']); return g


def over(m,name,g):
    """Puts the coat between a material's textures and its surface."""
    m.name=name; T=m.node_tree; b=T.nodes['Principled BSDF']; q=T.nodes.new('ShaderNodeGroup'); q.node_tree=g; q.name=q.label='Limewash coat'; q.location=(b.location.x-60,b.location.y+260); b.location.x+=220; T.nodes['Material Output'].location.x+=260
    for a,z in(('Base Color','Color'),('Roughness','Roughness'),('Normal','Normal')):
        l=b.inputs[a].links[0]; T.links.new(l.from_socket,q.inputs[z]); T.links.new(q.outputs[z],b.inputs[a])
    return q


def plain(g):
    k=make('Limewash'); q=k.n('Group'); q.node_tree=g; q.name=q.label='Limewash coat'; q.inputs['Color'].default_value=(.44,.385,.30,1); q.inputs['Roughness'].default_value=.95; q.inputs['Coverage'].default_value=.95; q.inputs['Thickness'].default_value=.9; q.inputs['Flaking'].default_value=.2; q.inputs['Brush marks'].default_value=.5
    lumps=k.math('ADD',k.noise(k.uv,7,5,.55),k.math('MULTIPLY',k.noise(k.uv,90,4,.6),.12)); k.L(k.bump(lumps,.010,.55),q.inputs['Normal']); [k.L(q.outputs[z],k.b.inputs[a]) for a,z in(('Base Color','Color'),('Roughness','Roughness'),('Normal','Normal'))]; k.b.inputs['Specular IOR Level'].default_value=.2


def build(end):
    g = coat(); plain(g)
    for path, names in ON.items():
        for m, new in zip(library.copy(path + end, 'materials', names), names.values()):
            unrepeat(m) if new == 'Limewashed pine' else None; q = over(m, new, g)
            if new == 'Limewashed stone': q.inputs['Flaking'].default_value = .30; q.inputs['Coverage'].default_value = .84; q.inputs['Brush marks'].default_value = .25
    for m in bpy.data.materials: m.asset_mark(); m.use_fake_user = True
