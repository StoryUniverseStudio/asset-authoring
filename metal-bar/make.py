"""Builds two node groups. Bar path works out where a bent bar runs, and Metal bar sweeps a round, square or flat section along it."""
import bpy, math
from shapes import setin

NAME = 'Metal bar'
MATERIALS = {'Metal': ((.10, .10, .105), 1, .55)}   # socket: (base colour, metallic, roughness), plain placeholders only


SHAPES='Straight','Bow','Ring','Hook','S-hook'
H=math.pi/2
def build_path():
    """A path in the XZ plane, made of nine pieces: straight, bend, straight, bend... Reuse this group for anything that follows the same shapes."""
    g=bpy.data.node_groups.new('Bar path','GeometryNodeTree'); I=g.interface
    def S(p,n,t,d=None,lo=None,hi=None,sub=None,tip=''):
        s=I.new_socket(n,in_out='INPUT',socket_type='NodeSocket'+t,parent=p); s.description=tip
        if sub: s.subtype=sub
        if d is not None: s.default_value=d
        if lo is not None: s.min_value=lo
        if hi is not None: s.max_value=hi
        return s
    ms=S(None,'Shape','Menu'); [S(None,n,'Float',d,0,50,'DISTANCE') for n,d in(('Length',.1),('Height',.05),('Corner radius',.015),('Ends out',0.),('Bar width',.01))]; S(None,'Distance','Float',0.,tip='How far along the path'); S(None,'Row','Float',0.,tip='Steps from bend to bend, for the lightest version')
    for n,t in(('Position','Vector'),('Heading','Float'),('Total','Float'),('Row distance','Float'),('Kind','Float')): I.new_socket(n,in_out='OUTPUT',socket_type='NodeSocket'+t)
    X=0
    def N(t,**k):
        nonlocal X
        n=g.nodes.new(t); X+=1; n.location=((X%40)*190,-(X//40)*320)
        for a,b in k.items(): setattr(n,a,b)
        return n
    L=g.links.new; gi=N('NodeGroupInput').outputs
    def put(v,s):
        if isinstance(v,(int,float,tuple)): s.default_value=v
        else: L(v,s)
    def m(op,*a):
        n=N('ShaderNodeMath',operation=op)
        for i,v in enumerate(a): put(v,n.inputs[i])
        return n.outputs[0]
    add=lambda *a:a[0] if len(a)==1 else m('ADD',a[0],add(*a[1:]))
    mul=lambda *a:a[0] if len(a)==1 else m('MULTIPLY',a[0],mul(*a[1:]))
    sub=lambda a,b:m('SUBTRACT',a,b); div=lambda a,b:m('DIVIDE',a,b); ab=lambda a:m('ABSOLUTE',a); mn=lambda a,b:m('MINIMUM',a,b); mx=lambda a,b:m('MAXIMUM',a,b); gt=lambda a,b:m('GREATER_THAN',a,b)
    gauss=lambda t:m('EXPONENT',mul(t,t,-1.)); cl=lambda v,a,b:mn(mx(v,a),b); sw=lambda f,a,b:add(mul(sub(1.,f),a),mul(f,b))
    def xyz(a,b,c):
        n=N('ShaderNodeCombineXYZ'); [put(v,n.inputs[i]) for i,v in enumerate((a,b,c))]; return n.outputs[0]
    def sep(v): n=N('ShaderNodeSeparateXYZ'); L(v,n.inputs[0]); return n.outputs[:3]
    def vadd(a,b): n=N('ShaderNodeVectorMath',operation='ADD'); put(a,n.inputs[0]); put(b,n.inputs[1]); return n.outputs[0]
    def choose(sock,names):
        n=N('GeometryNodeMenuSwitch',data_type='INT'); n.enum_items.clear()
        for i,q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value=i
        L(gi[sock],n.inputs[0]); return n.outputs[0]
    def pick(idx,*v):
        n=N('GeometryNodeIndexSwitch',data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; L(idx,n.inputs[0]); [put(q,n.inputs[i+1]) for i,q in enumerate(v)]; return n.outputs[0]
    sh=choose('Shape',SHAPES); Q=lambda *v:pick(sh,*v); Le,Ht,rho=gi['Length'],gi['Height'],mul(gi['Bar width'],.5); hl=mul(Le,.5)
    out=gt(gi['Ends out'],1e-5); rb=mul(out,mn(mul(rho,2.4),gi['Ends out'])); Rb=mx(mn(mn(gi['Corner radius'],hl),sub(Ht,rb)),mul(rho,.5)); stub=sub(gi['Ends out'],rb); leg=mx(sub(sub(Ht,Rb),rb),0.); oval=mx(sub(Ht,Le),0.); shank=mx(sub(Ht,hl),0.); tall=mx(sub(Ht,Le),0.); tip=mul(hl,.3)
    arc=lambda r:mul(r,H); arc2=lambda r:mul(r,math.pi)
    # length and turn of each piece, for each shape
    Ls=[Q(0.,stub,mul(oval,.5),0.,tip),Q(0.,arc(rb),arc2(hl),0.,arc2(hl)),Q(0.,leg,oval,shank,tall),Q(0.,arc(Rb),arc2(hl),arc2(hl),arc2(hl)),Q(Le,mx(sub(Le,mul(Rb,2.)),0.),mul(oval,.5),mul(hl,.25),tip),Q(0.,arc(Rb),0.,mul(hl,.5),0.),Q(0.,leg,0.,0.,0.),Q(0.,arc(rb),0.,0.,0.),Q(0.,stub,0.,0.,0.)]
    As=[0.,Q(0.,mul(out,-H),math.pi,0.,-math.pi),0.,Q(0.,H,math.pi,math.pi,math.pi),0.,Q(0.,H,0.,-.9,0.),0.,Q(0.,mul(out,-H),0.,0.,0.),0.]
    head=Q(0.,mul(sub(1.,out),-H),H,-H,-H); x=Q(mul(Le,-.5),sub(mul(Le,-.5),gi['Ends out']),hl,0.,Le); z=Q(0.,0.,0.,0.,add(mul(tall,-.5),tip)); s=gi['Distance']; row=gi['Row']; rs=0.; at=0.; nr=0
    for q,(l,A) in enumerate(zip(Ls,As)):
        t=mn(mx(sub(s,at),0.),l) if q<8 else mx(sub(s,at),0.); n=4 if q%2 else 1
        turn=mul(A,div(t,mx(l,1e-9))) if q%2 else 0.; ht=mul(turn,.5) if q%2 else 0.; big=mx(ab(ht),1e-5) if q%2 else 0.
        chord=mul(t,div(m('SINE',big),big)) if q%2 else t; d=add(head,ht) if q%2 else head
        x=add(x,mul(chord,m('COSINE',d))); z=add(z,mul(chord,m('SINE',d))); head=add(head,turn) if q%2 else head; at=add(at,l); rs=add(rs,mul(l,div(cl(sub(row,float(nr)),0.,float(n)),float(n)))); nr+=n
    out_=N('NodeGroupOutput'); [L(v,out_.inputs[q]) for q,v in enumerate((xyz(x,0.,z),head,at,rs,sh))]; ms.default_value='Bow'; return g


def build(path=None):
    path=path or build_path(); g=bpy.data.node_groups.new('Metal bar','GeometryNodeTree'); g.is_modifier=True; I=g.interface
    I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    def S(p,n,t,d=None,lo=None,hi=None,sub=None,tip=''):
        s=I.new_socket(n,in_out='INPUT',socket_type='NodeSocket'+t,parent=p); s.description=tip
        if sub: s.subtype=sub
        if d is not None: s.default_value=d
        if lo is not None: s.min_value=lo
        if hi is not None: s.max_value=hi
        return s
    ms=S(None,'Shape','Menu')
    p=I.new_panel('Size'); S(p,'Length','Float',.1,.004,20,'DISTANCE','Side to side, between the middles of the bar'); S(p,'Height','Float',.05,.002,20,'DISTANCE','Top to bottom. A ring gets longer when this is more than the Length'); S(p,'Corner radius','Float',.02,.001,5,'DISTANCE','For a bow. Half the Length makes it fully round'); S(p,'Ends out','Float',0.,0,1,'DISTANCE','For a bow. Turns the ends outwards, to sit in eyes'); S(p,'Opening','Float',0.,0,5,'DISTANCE','A gap in a ring. 0 is welded shut')
    p=I.new_panel('Bar'); se=S(p,'Section','Menu'); S(p,'Bar width','Float',.01,.001,1,'DISTANCE'); S(p,'Flatness','Float',0.,0,.95,'FACTOR','Thins it on the outside of the bends, for hoops and flat bar'); S(p,'Edge radius','Float',.0008,.0001,.05,'DISTANCE','For a square section'); S(p,'Swell','Float',0.,0,2,'FACTOR','Thicker in the middle, for a grip'); S(p,'Taper','Float',0.,0,.9,'FACTOR','Thinner towards End 2'); S(p,'Twists','Float',0.,-100,100,tip='Full turns. Best with a square section'); S(p,'Twist length','Float',.5,.05,1,'FACTOR','How much of the bar is twisted')
    p=I.new_panel('Ends'); me=[S(p,f'End {k}','Menu') for k in '12']; S(p,'Point length','Float',.02,.001,1,'DISTANCE'); S(p,'Ball size','Float',.018,.001,1,'DISTANCE','Diameter')
    p=I.new_panel('Condition'); S(p,'Seed','Int',1,0,100000,tip='A different bar for each number')
    for n,d,tip in(('Unevenness',.5,'Slightly wavy, from being forged by hand'),('Hammer marks',.5,'Shallow, overlapping dents'),('Edge wear',.4,'Rubbed, softened edges'),('Pitting',.3,'Small rust pits. Hero only')): S(p,n,'Float',d,0,1,'FACTOR',tip)
    p=I.new_panel('Materials'); S(p,'Metal','Material')
    menu=S(None,'Detail','Menu',tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    X=0
    def N(t,**k):
        nonlocal X
        n=g.nodes.new(t); X+=1; n.location=((X%40)*190,-(X//40)*320)
        for a,b in k.items(): setattr(n,a,b)
        return n
    L=g.links.new; gi=N('NodeGroupInput').outputs
    def put(v,s):
        if isinstance(v,(int,float,tuple)): s.default_value=v
        else: L(v,s)
    def m(op,*a):
        n=N('ShaderNodeMath',operation=op)
        for i,v in enumerate(a): put(v,n.inputs[i])
        return n.outputs[0]
    add=lambda *a:a[0] if len(a)==1 else m('ADD',a[0],add(*a[1:]))
    mul=lambda *a:a[0] if len(a)==1 else m('MULTIPLY',a[0],mul(*a[1:]))
    sub=lambda a,b:m('SUBTRACT',a,b); div=lambda a,b:m('DIVIDE',a,b); ab=lambda a:m('ABSOLUTE',a); mn=lambda a,b:m('MINIMUM',a,b); mx=lambda a,b:m('MAXIMUM',a,b); gt=lambda a,b:m('GREATER_THAN',a,b)
    gauss=lambda t:m('EXPONENT',mul(t,t,-1.)); cl=lambda v,a,b:mn(mx(v,a),b); sw=lambda f,a,b:add(mul(sub(1.,f),a),mul(f,b))
    def xyz(a,b,c):
        n=N('ShaderNodeCombineXYZ'); [put(v,n.inputs[i]) for i,v in enumerate((a,b,c))]; return n.outputs[0]
    def sep(v): n=N('ShaderNodeSeparateXYZ'); L(v,n.inputs[0]); return n.outputs[:3]
    def vadd(a,b): n=N('ShaderNodeVectorMath',operation='ADD'); put(a,n.inputs[0]); put(b,n.inputs[1]); return n.outputs[0]
    def rnd(i,a=0.,b=1.):
        c=N('FunctionNodeInputInt'); c.integer=i; n=N('FunctionNodeRandomValue',data_type='FLOAT'); f=[s for s in n.inputs if s.type=='VALUE']; f[0].default_value=a; f[1].default_value=b; L(c.outputs[0],n.inputs['ID']); L(gi['Seed'],n.inputs['Seed']); return [o for o in n.outputs if o.type=='VALUE'][0]
    def choose(sock,names):
        n=N('GeometryNodeMenuSwitch',data_type='INT'); n.enum_items.clear()
        for i,q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value=i
        L(gi[sock],n.inputs[0]); return n.outputs[0]
    def pick(idx,*v):
        n=N('GeometryNodeIndexSwitch',data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; L(idx,n.inputs[0]); [put(q,n.inputs[i+1]) for i,q in enumerate(v)]; return n.outputs[0]
    lvl=choose('Detail',('Hero','Standard','Background')); sec=choose('Section',('Round','Square')); hero=pick(lvl,1.,0.,0.); mid=pick(lvl,1.,1.,0.); back=sub(1.,mid); less=lambda a,b:m('LESS_THAN',a,b); eq=lambda a,b:m('COMPARE',a,b,.1); sin=lambda a:m('SINE',a); cos=lambda a:m('COSINE',a)
    names=('Shape','Length','Height','Corner radius','Ends out','Bar width')
    def along(s,row=0.):
        n=N('GeometryNodeGroup'); n.node_tree=path; [L(gi[q],n.inputs[q]) for q in names]; put(s,n.inputs['Distance']); put(row,n.inputs['Row']); return n.outputs
    total=along(0.)['Total']; ring=eq(along(0.)['Kind'],2.); shut=mul(ring,less(gi['Opening'],1e-5)); trim=mul(ring,mn(gi['Opening'],mul(total,.8)),.5); rho=mul(gi['Bar width'],.5); ends=[choose(f'End {k}',('Cut','Rounded','Point','Ball')) for k in '12']
    nA=pick(lvl,12.,4.,2.); nB=pick(lvl,mx(m('ROUND',div(total,mn(.0011,mul(rho,.3)))),8.),mx(m('ROUND',div(total,mx(mul(rho,.9),.002))),4.),21.); nr=add(mul(nA,2.),nB); nc=pick(lvl,48.,12.,pick(sec,6.,4.))
    gr=N('GeometryNodeMeshGrid'); gr.inputs[0].default_value=1.; gr.inputs[1].default_value=1.; L(add(nr,1.),gr.inputs[2]); L(add(nc,1.),gr.inputs[3])
    px,py,_=sep(N('GeometryNodeInputPosition').outputs[0]); i=m('ROUND',mul(add(px,.5),nr)); j=m('ROUND',mul(add(py,.5),nc))
    def width(s): u=div(s,total); e=div(sub(u,.5),.2); return mul(rho,add(1.,mul(gi['Swell'],gauss(e))),sub(1.,mul(gi['Taper'],u)))
    caps=[]
    for q in(0,1):
        k=i if q==0 else sub(nr,i); t=cl(div(k,nA),0.,1.); w=width(trim if q==0 else sub(total,trim)); f=mn(gi['Edge radius'],mul(w,.35)); B=mx(mul(gi['Ball size'],.5),mul(w,1.02)); aE=sub(math.pi,m('ARCSINE',div(w,B))); a_=mul(t,aE); c=mul(cl(div(sub(t,.25),.75),0.,1.),H); th=mul(t,H); e=mul(ends[q],sub(1.,shut)); room=mul(sub(total,mul(trim,2.)),.45)
        Pl=mn(gi['Point length'],room); rr=pick(e,add(mul(mn(mul(t,4.),1.),sub(w,f)),mul(f,sin(c))),mul(w,sin(th)),mul(w,m('POWER',t,.85)),mul(B,sin(a_))); aa=pick(e,mul(f,sub(1.,cos(c))),mul(w,sub(1.,cos(th))),mul(Pl,t),mul(B,sub(1.,cos(a_)))); full=pick(e,f,w,Pl,mul(B,sub(1.,cos(aE)))); full=mul(full,sub(1.,shut)); caps.append((rr,mul(aa,sub(1.,shut)),full,eq(e,3.),sub(1.,t)))
    (r1,a1,c1,b1,t1),(r2,a2,c2,b2,t2)=caps; first=less(i,sub(nA,.5)); last=less(sub(nr,i),sub(nA,.5)); lo=add(trim,c1); hi=sub(sub(total,trim),c2); bi=sub(i,nA)
    sb=sw(back,add(lo,mul(sub(hi,lo),div(cl(bi,0.,nB),nB))),cl(along(0.,bi)['Row distance'],lo,hi)); sb=sw(eq(i,nA),sb,lo); sb=sw(eq(i,sub(nr,nA)),sb,hi); s=sw(first,sw(last,sb,sub(sub(total,trim),a2)),add(trim,a1)); rr=sw(first,sw(last,width(sb),r2),r1); ball=add(mul(first,b1),mul(last,b2)); capd=mul(sw(first,t2,t1),mx(first,last))
    # around the bar. Columns start on a corner, so square bars keep crisp edges at every level
    raw=add(mul(div(j,nc),4*H),H/2); wrap=add(mul(div(m('MODULO',j,nc),nc),4*H),H/2); f=cl(div(gi['Edge radius'],rho),.02,1.); c_=cos(wrap); s_=sin(wrap); big=mx(ab(c_),ab(s_)); small=mn(ab(c_),ab(s_)); inner=sub(1.,f)
    # a square with rounded corners, in polar form
    flat_=div(1.,big); corner=add(mul(inner,add(big,small)),m('SQRT',mx(sub(mul(f,f),mul(mul(inner,sub(big,small)),mul(inner,sub(big,small)))),0.))); sq=sw(gt(mul(flat_,small),inner),flat_,corner); sq=sw(eq(sec,1.),1.,sw(ball,sq,1.)); edge=mul(eq(sec,1.),sub(1.,ball),gauss(div(sub(big,small),.16)))
    tw=mul(gi['Twists'],4*H,mid); tw=sw(shut,tw,mul(m('ROUND',div(tw,H)),H)); tl=gi['Twist length']; turn=mul(tw,cl(div(sub(div(s,total),sub(.5,mul(tl,.5))),tl),0.,1.)); fl=sw(ball,sub(1.,gi['Flatness']),1.)
    cap=N('GeometryNodeCaptureAttribute',domain='POINT'); vals=dict(s=s,r=mul(rr,sq),wrap=wrap,raw=raw,edge=mul(edge,sub(1.,mx(first,last))),turn=turn,fl=fl,capd=capd,i=i,rr=rr); [cap.capture_items.new('FLOAT',q) for q in vals]; L(gr.outputs[0],cap.inputs[0]); [L(v,cap.inputs[q]) for q,v in vals.items()]; C=cap.outputs
    P_=along(C['s']); a=P_['Heading']; ca=mul(C['r'],cos(C['wrap'])); sa=mul(C['r'],sin(C['wrap'])); un_=mul(add(mul(ca,cos(C['turn'])),mul(sa,sin(C['turn']),-1.)),C['fl']); uy=add(mul(ca,sin(C['turn'])),mul(sa,cos(C['turn'])))
    cx,_,cz=sep(P_['Position']); nx,nz=mul(sin(a),-1.),cos(a); base=(add(cx,mul(nx,un_)),uy,add(cz,mul(nz,un_)))
    off=[rnd(q,0.,60.) for q in(1,2,3)]; un=gi['Unevenness']; k_=mn(1.,div(rho,.004))
    def noise(p,f,det,o=0.):
        n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.; n.inputs['Detail'].default_value=det; L(xyz(*(add(mul(v,f),off[q],o*(q+1)) for q,v in enumerate(p))),n.inputs['Vector']); return mul(sub(n.outputs[0],.5),2.4)
    calm=sub(1.,mul(C['capd'],.7))
    v=N('ShaderNodeTexVoronoi',voronoi_dimensions='3D',feature='SMOOTH_F1'); v.inputs['Scale'].default_value=1.; v.inputs['Randomness'].default_value=.9; v.inputs['Smoothness'].default_value=.2; L(xyz(*(add(div(q,.0105),off[w]) for w,q in enumerate(base))),v.inputs['Vector']); hv=v.outputs['Distance']; ham=mul(sub(mul(hv,hv),.35),mn(.0016,mul(rho,.28)),gi['Hammer marks'],add(.6,mul(noise(base,20.,1.,7.),.6)),mid,calm)
    swell=mul(add(mul(noise(base,30.,2.,3.),.07),mul(noise(base,140.,2.,5.),.012)),rho,un,mid,calm)
    pn=N('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value=1.; pn.inputs['Detail'].default_value=2.; L(xyz(*(add(mul(q,520.),off[w]) for w,q in enumerate(base))),pn.inputs['Vector']); pit=mul(cl(mul(sub(pn.outputs[0],sub(.66,mul(cl(add(.35,noise(base,22.,2.,31.)),0.,1.),.12))),9.),0.,1.),gi['Pitting'],hero,calm)
    grow=sub(add(1.,div(add(swell,ham),rho)),div(mul(pit,.00025),rho)); we=mul(gi['Edge wear'],mx(add(.6,mul(noise(base,45.,2.,9.),.7)),0.)); soft=sub(1.,mul(C['edge'],we,.05))
    lean=mul(noise((cx,cz,0.),9.,0.,12.),un,mn(.0012,mul(rho,.25)),mid); g2=mul(grow,soft)
    c2=N('GeometryNodeCaptureAttribute',domain='POINT'); ns=dict(U=add(C['s'],rnd(21,0.,3.)),V=add(mul(C['raw'],rho),rnd(22,0.,3.)),wear=cl(mul(add(C['edge'],mul(C['capd'],.35)),we,1.4,mid),0.,1.),cav=cl(pit,0.,1.),i=C['i']); [c2.capture_items.new('FLOAT',q) for q in ns]; L(cap.outputs[0],c2.inputs[0]); [L(v,c2.inputs[q]) for q,v in ns.items()]
    sp=N('GeometryNodeSetPosition'); L(c2.outputs[0],sp.inputs['Geometry']); L(xyz(add(cx,mul(nx,un_,g2)),add(mul(uy,g2),lean),add(cz,mul(nz,un_,g2))),sp.inputs['Position']); geo=sp.outputs[0]
    # a welded ring has no ends
    dl=N('GeometryNodeDeleteGeometry',domain='FACE'); L(geo,dl.inputs[0]); fi=N('GeometryNodeFieldOnDomain',data_type='FLOAT',domain='FACE'); L(c2.outputs['i'],fi.inputs[0]); L(gt(mul(shut,add(less(fi.outputs[0],nA),gt(fi.outputs[0],sub(nr,nA)))),.5),dl.inputs[1]); geo=dl.outputs[0]
    for n,val,dt,dom in(('UVMap',xyz(c2.outputs['U'],c2.outputs['V'],0.),'FLOAT2','CORNER'),('wear',c2.outputs['wear'],'FLOAT','POINT'),('cavity',c2.outputs['cav'],'FLOAT','POINT')):
        q=N('GeometryNodeStoreNamedAttribute',data_type=dt,domain=dom); q.inputs['Name'].default_value=n; L(geo,q.inputs['Geometry']); L(val,q.inputs['Value']); geo=q.outputs[0]
    n=N('GeometryNodeMergeByDistance'); L(geo,n.inputs[0]); n.inputs['Distance'].default_value=3e-6; geo=n.outputs[0]
    n=N('GeometryNodeSetMaterial'); L(geo,n.inputs['Geometry']); L(gi['Metal'],n.inputs['Material']); geo=n.outputs[0]
    n=N('GeometryNodeSetShadeSmooth'); L(geo,n.inputs[0]); L(gt(mid,.5),n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo=n.outputs[0]
    n=N('GeometryNodeSetShadeSmooth',domain='EDGE'); L(geo,n.inputs[0]); L(less(N('GeometryNodeInputMeshEdgeAngle').outputs[0],1.),n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); L(n.outputs[0],N('NodeGroupOutput').inputs[0])
    ms.default_value='Bow'; se.default_value='Round'; menu.default_value='Hero'; [q.__setattr__('default_value','Rounded') for q in me]; return g


def new(name,g,col,**k):
    o=bpy.data.objects.new(name,bpy.data.meshes.new(name)); col.objects.link(o); md=o.modifiers.new('Metal bar','NODES'); md.node_group=g; setin(md,**k); return o
