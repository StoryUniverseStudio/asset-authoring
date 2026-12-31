"""Makes the Silver materials."""
import bpy
from shades import make, tools


def metal(name,bright,warm,dirt,tarnish,rough,film):
    """A soft precious metal that has been handled for years. Reads wear, cavity and grime."""
    k=make(name); M,mul,add,sub=tools(k); p=k.ob; big=k.noise(p,55,5,.6); mid=k.noise(p,420,4,.6); fine=k.noise(p,5200,3,.65)
    lines=[k.rng(k.noise(k.mp(k.mp(p,r,(1,1,1)),0,(s,s*w,s*w)),1,2,.5),lo,lo+.08,0.,1.) for r,s,w,lo in ((.35,6500,.07,.71),(1.35,5200,.06,.72),(2.25,7600,.08,.71),(2.95,5800,.06,.73),(.85,3600,.040,.74),(1.90,4400,.05,.73))]; hair=lines[0]
    for l in lines[1:]: hair=M('MAXIMUM',hair,l)
    wear,cav,gr=k.att('wear'),k.att('cavity'),k.att('grime'); blot=k.rng(big,.35,.70,0.,1.)
    dull=mul(add(mul(blot,.60),mul(k.rng(mid,.35,.7,0.,1.),.30),.12),film,sub(1.,mul(wear,.9))); c=k.mix(k.rng(mid,.3,.7,0.,.5),bright,warm); c=k.mix(dull,c,tarnish); dark=k.rng(add(mul(cav,.95),mul(gr,.45),mul(sub(mid,.5),.45)),.22,.70,0.,1.); c=k.mix(mul(dark,.95),c,dirt); k.put(c,k.b.inputs['Base Color'])
    k.put(sub(1.,mul(dark,.80)),k.b.inputs['Metallic']); k.put(add(rough,mul(dull,.20),mul(dark,.35),mul(wear,-.09),mul(sub(mid,.5),.22),mul(hair,.04)),k.b.inputs['Roughness']); grain=k.noise(p,1700,4,.65); k.b.inputs['Specular IOR Level'].default_value=.25; k.put(k.bump(add(mul(hair,-.38),mul(fine,.35),mul(grain,1.2),mul(mid,2.2)),.000014,1.),k.b.inputs['Normal']); k.m.diffuse_color=(*bright,1)


NAME = 'Silver'


def build():
    metal('Handled silver',(.80,.775,.725),(.72,.68,.615),(.032,.026,.020),(.42,.375,.315),.30,.75)
    metal('Bright silver',(.90,.885,.85),(.86,.835,.785),(.10,.085,.065),(.62,.58,.52),.20,.35)
    metal('Dark silver',(.62,.59,.545),(.52,.48,.425),(.016,.013,.011),(.17,.145,.125),.33,1.)
    for m in bpy.data.materials: m.asset_mark(); m.use_fake_user = True
