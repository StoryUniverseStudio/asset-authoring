"""Makes the Worn paint materials."""
import bpy
import library
from shades import make, unrepeat

NAME = 'Worn paint'
FILES = ('', ' - 4K', ' - 1K')   # one Blender file for each size of picture
COLOURS = {'Green': (.022, .058, .036), 'Black': (.012, .0115, .011), 'Red': (.165, .030, .018), 'Yellow': (.47, .285, .075)}   # colours people bought around 1800


def coat():
    """The paint itself, as a node group that goes over any other material."""
    g=bpy.data.node_groups.new('Worn paint','ShaderNodeTree'); I=g.interface
    def S(n,t,d=None,out=False,tip=''):
        s=I.new_socket(n,in_out='OUTPUT' if out else 'INPUT',socket_type='NodeSocket'+t); s.description=tip
        if d is not None: s.default_value=d
        return s
    S('Color','Color',(.3,.2,.1,1)); S('Roughness','Float',.7); S('Normal','Vector').hide_value=True; S('Paint colour','Color',(.022,.058,.036,1))
    for n,d,tip in(('Rubbed through',.7,'How easily the wood shows where the model is worn'),('Chips',.25,'Small bare spots, anywhere'),('Cracks',.35,'Fine cracks along the grain'),('Shine',.45,'From flat to polished by hands'),('Fading',.3,'Paler and uneven')): s=S(n,'Float',d,tip=tip); s.min_value,s.max_value,s.subtype=0,1,'FACTOR'
    S('Color','Color',out=True); S('Roughness','Float',out=True); S('Normal','Vector',out=True)
    k=make('',g); i=k.n('NodeGroupInput').outputs; o=k.n('NodeGroupOutput').inputs; M=k.math; mul=lambda a,*r:mul(M('MULTIPLY',a,r[0]),*r[1:]) if r else a; add=lambda a,*r:add(M('ADD',a,r[0]),*r[1:]) if r else a; sub=lambda *a:M('SUBTRACT',*a); cl=lambda v:M('MAXIMUM',M('MINIMUM',v,1.),0.); tint=lambda c,t:k.mix(1.,c,t,'MULTIPLY')
    own=k.n('ObjectInfo').outputs['Random']; sh=k.n('CombineXYZ'); k.put(mul(own,37.),sh.inputs[0]); k.put(mul(own,91.),sh.inputs[1]); v=k.n('VectorMath',operation='ADD'); k.put(k.uv,v.inputs[0]); k.put(sh.outputs[0],v.inputs[1]); p=v.outputs[0]
    brush=k.noise(k.mp(p,0,(6,260,1)),1,4,.62); streak=k.noise(k.mp(p,0,(30,700,1)),1,4,.65); patch=k.noise(p,9,6,.62); fine=k.noise(p,190,5,.68); wood=k.n('RGBToBW'); k.put(i['Color'],wood.inputs[0])
    worn=add(mul(k.att('wear'),1.35),mul(sub(streak,.5),.75),mul(sub(fine,.5),.55),mul(k.att('cavity'),-.6)); bare=k.rng(worn,sub(1.08,mul(i['Rubbed through'],.62)),sub(1.22,mul(i['Rubbed through'],.62)),0.,1.)
    chip=k.rng(add(k.noise(p,62,5,.7),mul(sub(patch,.5),.45)),sub(.90,mul(i['Chips'],.20)),sub(.915,mul(i['Chips'],.20)),0.,1.); cr=k.n('TexVoronoi',feature='DISTANCE_TO_EDGE'); k.put(k.mp(p,0,(26,230,1)),cr.inputs['Vector']); crack=mul(k.rng(cr.outputs[0],0.,.045,1.,0.),k.rng(patch,.42,.60,0.,1.),i['Cracks']); bare=M('MAXIMUM',bare,chip); a=mul(sub(1.,bare),sub(1.,mul(crack,.7)))
    c=i['Paint colour']; pale=k.mix(.35,tint(c,(1.7,1.7,1.7)),(.10,.10,.09)); c=k.mix(mul(i['Fading'],k.rng(patch,.30,.70,.0,1.)),c,pale); c=k.mix(k.rng(brush,.35,.65,.16,0.),c,tint(c,(.62,.62,.62))); thin=mul(cl(k.rng(worn,.25,.62,0.,1.)),sub(1.,bare)); c=k.mix(mul(thin,.35),c,tint(i['Color'],(.55,.50,.45)))   # nearly rubbed through
    c=k.mix(mul(k.att('cavity'),.65),c,(.020,.016,.012)); c=k.mix(mul(k.att('grime'),k.rng(k.noise(k.ob,16,6,.7),.3,.7,.2,1.),.45),c,(.085,.066,.046)); under=k.mix(.45,i['Color'],tint(i['Color'],(.48,.42,.36)))   # bare wood is dark from hands
    k.put(k.mix(a,under,c),o['Color']); shine=k.rng(add(mul(fine,.5),mul(brush,.5)),.3,.7,-.07,.07); k.put(k.math('ADD',mul(i['Roughness'],sub(1.,a),.78),mul(a,add(sub(.86,mul(i['Shine'],.62)),shine,mul(k.att('wear'),-.10)))),o['Roughness'])
    h=add(mul(a,1.),mul(brush,a,.35),mul(crack,-.5)); k.put(k.bump(h,.00022,.9,i['Normal']),o['Normal']); return g


def over(m,name,g,colour):
    m.name=name; T=m.node_tree; b=T.nodes['Principled BSDF']; q=T.nodes.new('ShaderNodeGroup'); q.node_tree=g; q.name=q.label='Worn paint'; q.location=(b.location.x-60,b.location.y+260); b.location.x+=220; T.nodes['Material Output'].location.x+=260; q.inputs['Paint colour'].default_value=(*colour,1); m.diffuse_color=(*colour,1)
    for a,z in(('Base Color','Color'),('Roughness','Roughness'),('Normal','Normal')): l=b.inputs[a].links[0]; T.links.new(l.from_socket,q.inputs[z]); T.links.new(q.outputs[z],b.inputs[a])


def build(end):
    g = coat()
    for name, colour in COLOURS.items():
        wood, ends = library.copy('wood-pine/Pine wood' + end, 'materials', ['Pine', 'Pine end grain']); unrepeat(wood, .25); over(wood, f'{name} paint', g, colour); over(ends, f'{name} paint end grain', g, colour)
    for m in bpy.data.materials: m.asset_mark(); m.use_fake_user = True
