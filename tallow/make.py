"""Makes the Tallow materials."""
import bpy
from shades import make, tools


def tallow(name,pale,dull,dirt):
    """Candle fat: soft, slightly see-through and a little greasy. Reads the soot and grime attributes."""
    k=make(name); M,mul,add,sub=tools(k); p=k.ob; cloud=k.noise(p,38,5,.6); fine=k.noise(p,420,4,.6); band=k.noise(k.mp(p,0,(12,12,150)),1,3,.6)
    c=k.mix(k.rng(cloud,.32,.68,0.,1.),pale,dull); c=k.mix(k.rng(band,.45,.75,0.,.30),c,tuple(v*.80 for v in dull)); c=k.mix(mul(k.att('grime'),k.rng(k.noise(p,130,5,.7),.35,.7,.1,1.),dirt),c,(.20,.145,.085)); c=k.mix(mul(k.att('soot'),k.rng(fine,.25,.65,.45,1.)),c,(.055,.035,.018)); k.put(c,k.b.inputs['Base Color'])
    k.put(add(k.rng(cloud,.3,.7,.36,.52),mul(sub(fine,.5),.12)),k.b.inputs['Roughness']); b=k.b.inputs; b['Subsurface Weight'].default_value=.65; b['Subsurface Radius'].default_value=(1.,.62,.28); b['Subsurface Scale'].default_value=.0045; b['Specular IOR Level'].default_value=.45; b['IOR'].default_value=1.45; k.put(k.bump(add(mul(cloud,.7),mul(fine,.16)),.00022,.6),b['Normal']); k.m.diffuse_color=(*pale,1)


def wick():
    """Cotton wick, charred where the soot attribute is high."""
    k=make('Wick'); M,mul,add,sub=tools(k); p=k.ob; f=k.noise(p,2400,4,.7); burnt=k.rng(add(k.att('soot'),mul(sub(f,.5),.35)),.35,.75,0.,1.); c=k.mix(k.rng(f,.3,.7,0.,1.),(.56,.49,.37),(.36,.29,.19)); c=k.mix(burnt,c,k.mix(k.rng(f,.4,.7,0.,1.),(.007,.0065,.006),(.030,.026,.023))); k.put(c,k.b.inputs['Base Color']); k.b.inputs['Roughness'].default_value=.92; k.b.inputs['Specular IOR Level'].default_value=.15; k.put(k.bump(f,.00025,.9),k.b.inputs['Normal']); k.m.diffuse_color=(.05,.045,.04,1)


NAME = 'Tallow'


def build():
    tallow('Tallow',(.74,.635,.415),(.61,.475,.255),.55)
    tallow('New tallow',(.80,.73,.55),(.71,.61,.40),.35)
    tallow('Beeswax',(.66,.40,.115),(.50,.265,.060),.45)
    wick()
    for m in bpy.data.materials: m.asset_mark(); m.use_fake_user = True
