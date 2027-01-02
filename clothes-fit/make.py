"""Builds Clothes fit: the node groups that put a garment on someone. A garment starts on the standard body, in the same places as the body's 'rest' positions."""
import bpy
from clothes import foot
from human import nodes
from human.files import offer
from human.sums import Sums, X

NAME = 'Clothes fit'
SLOTS=9
def wear(name='Wear'):
    """Carries a garment from the standard body to the wearer, cuts it to fit, and lets it settle: first the whole hang, on a coarse stiff cloth, then the creases, on a finer and softer one."""
    t=nodes.Tree(name); q=Sums(t.g); q.tree=t; V='FLOAT_VECTOR'; N=lambda k,i=None,o=0,**p:t.node(k,i or {},o,**p); v,P=t.v,lambda:N('GeometryNodeInputPosition'); F=lambda n:X(q,t.attr(n,'FLOAT')); S=lambda n:X(q,t[n]); Nor=lambda:N('GeometryNodeInputNormal')
    for n in('Body','Unbent body','Worn over'): t.setting(n,'Object')
    for n,d,a,b in(('Fits the wearer',1.,0,1),('Looseness',1.,.8,1.5),('Fall',.00004,0,.01),('Gap',.006,0,.05),('Grip',.6,0,1),('Squash',.3,0,1),('Floor',1.,0,1),('Sole height',0.,0,.2),('Stiffness',.08,0,.2),('Crease stiffness',.06,0,.2),('Creases',.008,0,.1),('Collar hold',.1,0,1),('Arm push',1.,0,1)): t.setting(n,'Float',d,a,b)
    t.setting('Rounds','Int',500,0,2000); t.setting('Crease rounds','Int',180,0,1000)
    store=lambda g,n,val,k=V,d='POINT':t.node('GeometryNodeStoreNamedAttribute',{'Geometry':g,'Name':n,'Value':val.s if isinstance(val,X) else val},data_type=k,domain=d)
    get=lambda n:N('GeometryNodeObjectInfo',{'Object':t[n]},None,transform_space='RELATIVE').outputs['Geometry']
    on=lambda ss,nm='Value':next(s for s in ss if s.name==nm and s.enabled)
    def near(mesh,val,at,k=V): n=t.node('GeometryNodeSampleNearestSurface',{'Mesh':mesh,'Sample Position':at},None,data_type=k); t.put(val,on(n.inputs)); return on(n.outputs)
    def blur(val,k,n,w=1.): b=t.g.nodes.new('GeometryNodeBlurAttribute'); b.data_type=k; t.put(val,on(b.inputs)); b.inputs['Iterations'].default_value=n; t.put(w,b.inputs['Weight']); return next(s for s in b.outputs if s.enabled)
    fa=lambda val,i,k=V,d='POINT':t.node('GeometryNodeFieldAtIndex',{'Index':i,'Value':val},data_type=k,domain=d)
    def total(f):
        m=None
        for k in range(SLOTS): one=f(k); m=one if m is None else t.add(m,one)
        return m
    # the body in its coarse form. The posed body is finer but begins with the same points, so the coarse one borrows their places
    skin=lambda g:N('GeometryNodeSeparateGeometry',{'Geometry':g,'Selection':(q.math('LESS_THAN',X(q,N('GeometryNodeInputIndex')),13379.5)*q.math('LESS_THAN',q.split(t.attr('rest'))[2],-60.)).s},domain='POINT')
    s=t.node('GeometryNodeSampleIndex',{'Geometry':get('Body'),'Index':N('GeometryNodeInputIndex')},None,data_type=V,domain='POINT'); t.put(P(),on(s.inputs)); plain=skin(get('Unbent body')); body=skin(t.move(get('Unbent body'),next(x for x in s.outputs if x.enabled)))
    # the same place on the skin, and as far off it
    def carry(g,h,wide=None):
        g=store(g,'now',P()); g=store(g,'out',Nor()); flat=t.move(g,t.scale(t.attr('rest'),.001)); at=lambda val:near(flat,val,h); off=X(q,v('DISTANCE',h,at(P()))); return t.add(at(t.attr('now')),t.scale(v('NORMALIZE',at(t.attr('out'))),(off if wide is None else off+wide).s))
    ev=t.g.nodes.new('GeometryNodeInputMeshEdgeVertices'); i1,i2=ev.outputs[0],ev.outputs[1]; span=lambda n:X(q,v('DISTANCE',fa(t.attr(n),i1),fa(t.attr(n),i2)))
    g=store(t['Geometry'],'hem',q.math('LESS_THAN',X(q,N('GeometryNodeInputMeshEdgeNeighbors')),1.5),'FLOAT','EDGE'); g=store(g,'hem',q.math('GREATER_THAN',F('hem'),.01),'FLOAT'); g=store(g,'home',P()); hx,hy,hz=q.split(t.attr('home')); g=store(g,'chest',q.ramp(hz,-.24,-.30)*q.ramp(hz,-.53,-.45)*q.ramp(q.abs(hx),.19,.15)*(1.-F('sleeve')),'FLOAT')
    # where a chest is flatter than the standard one, the cloth starts evenly spread instead of bunched. Worked out on the unbent body, so that a pose changes nothing
    g=store(g,'moved',v('SUBTRACT',carry(plain,t.attr('home')),t.attr('home'))); g=store(g,'fitted',t.add(t.attr('home'),blur(t.attr('moved'),V,40,t.attr('chest','FLOAT'))))
    # how much bigger or smaller the wearer is there than the standard body
    g=store(g,'grow',q.least(q.most(span('fitted')/q.most(span('home'),1e-5),.3),2.),'FLOAT','EDGE'); g=store(g,'grow p',blur(t.attr('grow','FLOAT'),'FLOAT',60),'FLOAT')
    st=t.node('GeometryNodeAttributeStatistic',{'Geometry':g,'Attribute':t.attr('grow','FLOAT')},None,data_type='FLOAT',domain='EDGE'); more=(1./q.most(X(q,st.outputs['Mean']),.2)-1.)*(1.-S('Fits the wearer'))
    g=store(g,'worn',carry(body,t.add(t.attr('home'),t.scale(t.attr('longer'),more.s)),F('round')*q.most(more,0.)))
    s=t.node('GeometryNodeSampleIndex',{'Geometry':store(body,'out',Nor()),'Index':N('GeometryNodeInputIndex')},None,data_type=V,domain='POINT'); t.put(t.attr('out'),on(s.inputs)); both_=store(plain,'out',next(x for x in s.outputs if x.enabled)); s=t.node('GeometryNodeSampleIndex',{'Geometry':body,'Index':N('GeometryNodeInputIndex')},None,data_type=V,domain='POINT'); t.put(P(),on(s.inputs)); both_=store(both_,'posed',next(x for x in s.outputs if x.enabled))
    off=X(q,v('DOT_PRODUCT',v('SUBTRACT',t.attr('fitted'),near(plain,P(),t.attr('fitted'))),v('NORMALIZE',near(plain,Nor(),t.attr('fitted'))))); spread=t.add(near(both_,t.attr('posed'),t.attr('fitted')),t.scale(v('NORMALIZE',near(both_,t.attr('out'),t.attr('fitted'))),off.s))   # each point keeps its own height off the skin
    g=t.move(g,t.add(t.attr('worn'),t.scale(v('SUBTRACT',spread,t.attr('worn')),(q.ramp(F('chest'),0.,.3)*S('Fits the wearer')).s)))
    g=store(g,'start',P())   # a collar stays near its place round the neck
    # the body without its small details, which cloth doesn't follow
    ease=t.m('MULTIPLY',(q.ramp(q.split(t.attr('rest'))[2],-170.,-220.)*q.ramp(q.abs(q.split(t.attr('rest'))[0]),200.,180.)).s,.6); body=store(body,'eased',blur(P(),V,2,ease)); body=store(body,'lost',v('SUBTRACT',P(),t.attr('eased'))); body=store(body,'real',P())
    soft=t.move(body,t.add(t.attr('eased'),blur(t.attr('lost'),V,2,ease))); soft=store(soft,'lack',q.most(X(q,v('DOT_PRODUCT',v('SUBTRACT',t.attr('real'),P()),Nor())),0.),'FLOAT'); soft=t.move(soft,t.add(P(),t.scale(Nor(),q.least(X(q,blur(t.attr('lack','FLOAT'),'FLOAT',2,ease))*1.5,.006).s)))
    # cloth bridges over the shape of a chest and never shows its small details
    rx,ry,rz=q.split(t.attr('rest')); chest=(q.ramp(rz,-280.,-330.)*q.ramp(rz,-580.,-520.)*q.ramp(q.abs(rx),185.,150.)*.9).s; soft=store(soft,'shaped',P()); soft=store(soft,'eased',blur(P(),V,36,chest)); soft=store(soft,'lost',v('SUBTRACT',t.attr('shaped'),t.attr('eased')))
    soft=t.move(soft,t.add(t.attr('eased'),blur(t.attr('lost'),V,36,chest))); soft=store(soft,'lack',q.most(X(q,v('DOT_PRODUCT',v('SUBTRACT',t.attr('shaped'),P()),Nor())),0.),'FLOAT'); soft=t.move(soft,t.add(P(),t.scale(Nor(),q.least(X(q,blur(t.attr('lack','FLOAT'),'FLOAT',36,chest))*1.5,.008).s)))
    low=X(q,t.node('GeometryNodeAttributeStatistic',{'Geometry':body,'Attribute':q.split(t.attr('real'))[2].s},None,data_type='FLOAT',domain='POINT').outputs['Min'])+.003-S('Sole height')
    # arms and the rest of the body, kept apart
    rx,ry,rz=q.split(t.attr('rest')); ax=q.abs(rx); arm=q.math('GREATER_THAN',ax,192.)*q.math('LESS_THAN',rz,-200.)*q.math('GREATER_THAN',rz,-900.)*q.math('GREATER_THAN',ax-200.*q.math('LESS_THAN',rz,-700.),100.); near_arm=q.math('GREATER_THAN',ax,140.)*q.math('GREATER_THAN',rz,-270.)
    part=lambda sel:N('GeometryNodeSeparateGeometry',{'Geometry':soft,'Selection':sel.s},domain='POINT'); trunk,arms,only=part(1.-arm),part(q.most(arm,near_arm)),part(arm)
    # everything wanted from a surface comes from one lookup: the place, the way it faces and one more number
    # Blender blends a matrix as a place and a size, so the direction is kept as the size, two up so that it's never below nothing
    def page(mesh): p,n=q.split(P()),q.split(Nor()); return store(mesh,'page',N('FunctionNodeCombineMatrix',{0:(n[0]+2.).s,5:(n[1]+2.).s,10:(n[2]+2.).s,12:p[0].s,13:p[1].s,14:p[2].s}),'FLOAT4X4','CORNER')
    def look(mesh): return near(mesh,t.attr('page','FLOAT4X4'),P(),'FLOAT4X4')
    def read(name): o=t.node('FunctionNodeSeparateMatrix',(t.attr(name,'FLOAT4X4'),),None).outputs; return t.xyz(o[12],o[13],o[14]),v('SUBTRACT',t.xyz(o[0],o[5],o[10]),(2.,2.,2.))
    def some(g,n,val,sel,k=V): return t.node('GeometryNodeStoreNamedAttribute',{'Geometry':g,'Selection':sel.s,'Name':n,'Value':val.s if isinstance(val,X) else val},data_type=k,domain='POINT')
    far_trunk,far_arm=(X(q,t.node('GeometryNodeProximity',{0:m_,'Sample Position':P()},None,target_element='FACES').outputs['Distance']) for m_ in(trunk,only)); any_arm=X(q,t.node('GeometryNodeProximity',{0:only,'Sample Position':P()},None,target_element='FACES').outputs['Is Valid'])
    trunk,arms=page(trunk),page(arms)
    def touch(name,gap): c,n=read(name); n=v('NORMALIZE',n); hi=X(q,v('DOT_PRODUCT',v('SUBTRACT',P(),c),n)); far=X(q,v('DISTANCE',P(),c)); return n,q.most(gap-hi,0.)*q.ramp(q.abs(hi)/q.most(far,1e-5),.3,.7)
    under=get('Worn over'); close=t.node('GeometryNodeProximity',{0:g,'Sample Position':P()},None,target_element='FACES').outputs['Distance']; under=N('GeometryNodeSeparateGeometry',{'Geometry':under,'Selection':q.math('LESS_THAN',X(q,close),.08).s},domain='POINT')
    under=t.move(under,blur(P(),V,6))   # without its small folds, which would throw the cloth about
    under=page(under)
    band=t.node('GeometryNodeProximity',{0:N('GeometryNodeSeparateGeometry',{'Geometry':get('Worn over'),'Selection':t.m('GREATER_THAN',t.attr('held','FLOAT'),.5)},domain='POINT'),'Sample Position':P()},None,target_element='POINTS'); step=q.ramp(X(q,band.outputs['Distance']),.09,.0)*X(q,band.outputs['Is Valid'])*(1.-F('sleeve')); g=store(g,'step',step*step*(3.-step*2.),'FLOAT')   # a waistband beneath stands out from the skin, and the cloth slopes out to it
    def settle(g,rounds,stiff,fall,squash,full=0.):
        g=store(g,'long',span('home')*(1.+(F('grow p')-1.)*S('Fits the wearer'))*S('Looseness')*(1.+full*(1.-F('held'))),'FLOAT','EDGE')
        for k in range(SLOTS):   # each point remembers its neighbours and how far off they should be
            e=t.g.nodes.new('GeometryNodeEdgesOfVertex'); e.inputs['Sort Index'].default_value=k; i=e.outputs['Edge Index']; has=q.math('GREATER_THAN',X(q,e.outputs['Total']),k+.5); g=store(g,f'n{k}',X(q,fa(i1,i,'INT','EDGE'))+X(q,fa(i2,i,'INT','EDGE'))-X(q,N('GeometryNodeInputIndex')),'INT'); g=store(g,f'l{k}',X(q,fa(t.attr('long','FLOAT'),i,'FLOAT','EDGE'))*has-(1.-has),'FLOAT')
            if k==0: g=store(g,'share',1./X(q,e.outputs['Total']),'FLOAT')
        g=store(g,'rim',q.math('LESS_THAN',X(q,N('GeometryNodeInputMeshEdgeNeighbors')),1.5),'FLOAT','EDGE'); g=store(g,'rim',q.math('GREATER_THAN',F('rim'),.01),'FLOAT')
        # most points can't be reached by an arm or by other clothes, and needn't ask every round. A distance never shrinks faster than the point moves, so each may move that far before it has to
        g=store(g,'by arm push',(1.-F('sleeve'))*q.ramp(q.split(t.attr('home'))[2],-.38,-.46),'FLOAT'); g=store(g,'arm room',q.most((far_arm-far_trunk-.151)*.5,0.)+(1.-any_arm)*1e6,'FLOAT'); g=store(g,'arm from',P()); g=store(g,'room',-1.,'FLOAT'); g=store(g,'from',P())
        g=store(g,'moved by',t.xyz()); g=store(g,'off trunk',t.xyz()); g=store(g,'off arm',t.xyz()); g=store(g,'outward',t.xyz()); g=store(g,'its sleeve',0.,'FLOAT'); by_trunk,by_arm=(q.math(*a) for a in(('LESS_THAN',F('sleeve'),1.),('GREATER_THAN',F('sleeve'),0.)))
        near_=lambda n,k:fa(n,t.attr(f'n{k}','INT')); has=lambda k:q.math('GREATER_THAN',F(f'l{k}'),0.)
        ri,ro=(t.g.nodes.new('GeometryNodeRepeat'+k) for k in('Input','Output')); ri.pair_with_output(ro); t.put(rounds,ri.inputs['Iterations']); t.put(g,ri.inputs['Geometry']); g=ri.outputs['Geometry']; left=1.-X(q,ri.outputs['Iteration'])/q.most(X(q,rounds),1.); free=1.-F('held')
        along_=lambda k:has(k)*(1.-F('rim')*(1.-X(q,fa(t.attr('rim','FLOAT'),t.attr(f'n{k}','INT'),'FLOAT')))); cnt=None
        for k in range(SLOTS): one_=along_(k); cnt=one_ if cnt is None else cnt+one_
        # folds are spread out. Flat or evenly curved cloth is left alone
        g=store(g,'bent',t.scale(total(lambda k:t.scale(v('SUBTRACT',near_(P(),k),P()),along_(k).s)),(1./q.most(cnt,1.)).s)); unbend=t.scale(total(lambda k:t.scale(v('SUBTRACT',near_(t.attr('bent'),k),t.attr('bent')),along_(k).s)),(1./q.most(cnt,1.)).s)
        def one(k): d=v('SUBTRACT',near_(P(),k),P()); l=X(q,v('LENGTH',d)); L=F(f'l{k}'); o=(l-L)/q.most(l,1e-6); o=q.most(o,0.)+q.least(o,0.)*squash; return t.scale(d,(o*.5*has(k)).s)
        step=t.add(t.scale(total(one),(F('share')*1.6*free).s),t.scale(unbend,(stiff*free*-1.).s),t.xyz(0.,0.,(fall*-1.*q.least(left*2.5,1.)*free).s)); g=store(g,'was',P()); g=t.move(g,t.add(P(),step,t.scale(v('SUBTRACT',t.attr('start'),P()),q.most(F('collar')*S('Collar hold')*S('Fits the wearer'),F('pit')*.03).s)))
        # cloth lies between the skin and the inner face of an arm or hand. Measured from the skin outwards, so there is only ever one answer
        g=some(g,'at trunk',look(trunk),by_trunk,'FLOAT4X4'); sk,n0=read('at trunk'); n0=v('NORMALIZE',n0); reach=q.math('GREATER_THAN',F('by arm push'),0.)*q.math('GREATER_THAN',X(q,v('DISTANCE',P(),t.attr('arm from')))+1e-5,F('arm room'))
        ray=N('GeometryNodeRaycast',{'Target Geometry':only,'Source Position':sk,'Ray Direction':n0,'Ray Length':.15},None); inner=X(q,ray.outputs['Hit Distance'])*q.math('LESS_THAN',X(q,v('DOT_PRODUCT',n0,ray.outputs['Hit Normal'])),0.); high=X(q,v('DOT_PRODUCT',v('SUBTRACT',P(),sk),n0))
        p0=q.most(high-q.most(inner-S('Gap'),.004),0.)*X(q,ray.outputs['Is Hit']); g=some(g,'moved by',t.scale(n0,(q.least(p0,.004)*S('Arm push')*-1.*F('by arm push')).s),reach); pushed=reach*q.math('GREATER_THAN',X(q,v('LENGTH',t.attr('moved by'))),0.); g=store(g,'pushed',pushed,'FLOAT')
        g=t.move(g,t.add(P(),t.attr('moved by')),q.math('GREATER_THAN',F('pushed'),0.).s); g=some(g,'at trunk',look(trunk),q.math('GREATER_THAN',F('pushed'),0.),'FLOAT4X4'); g=some(g,'at arm',look(arms),by_arm,'FLOAT4X4')
        (n1,p1),(n2,p2)=touch('at trunk',S('Gap')+F('step')*.009),touch('at arm',S('Gap')); k=F('sleeve'); g=some(g,'off trunk',t.scale(n1,(p1*q.least((1.-k)*2.,1.)).s),by_trunk); g=some(g,'off arm',t.scale(n2,(p2*q.least(k*2.,1.)).s),by_arm); both=t.scale(t.add(t.attr('off trunk'),t.attr('off arm')),(1.-F('pit')*.3).s); hit=q.math('GREATER_THAN',X(q,v('LENGTH',both)),0.); n=v('NORMALIZE',both); new=t.add(P(),both); mv=v('SUBTRACT',new,t.attr('was')); side=v('SUBTRACT',mv,t.scale(n,v('DOT_PRODUCT',mv,n))); g=t.move(g,v('SUBTRACT',new,t.scale(side,(hit*S('Grip')).s)))
        # over what's worn beneath. Sleeves go by the arm and lie over other sleeves, the rest goes by the trunk. It is eased out a little each round: put right at once, the cloth never came to rest, and jumped about in animation
        ask=q.math('GREATER_THAN',X(q,v('DISTANCE',P(),t.attr('from')))+1e-5,F('room')); g=store(g,'ask',ask,'FLOAT'); ask=q.math('GREATER_THAN',F('ask'),0.); g=some(g,'at under',look(under),ask,'FLOAT4X4'); c,n=read('at under'); far=X(q,v('DISTANCE',P(),c)); g=some(g,'room',far-.0451,ask,'FLOAT'); g=some(g,'from',P(),ask)
        close=q.math('LESS_THAN',F('room'),0.); sl=q.math('GREATER_THAN',F('sleeve'),.5); g=some(g,'outward',near(trunk,Nor(),P()),close*(1.-sl)); g=some(g,'outward',near(arms,Nor(),P()),close*sl); g=some(g,'its sleeve',near(under,t.attr('sleeve','FLOAT'),P(),'FLOAT'),close,'FLOAT'); out=v('NORMALIZE',t.attr('outward')); alike=1.-q.abs(F('sleeve')-F('its sleeve')); facing=X(q,v('DOT_PRODUCT',n,out)); n=t.scale(n,(q.math('GREATER_THAN',facing,0.)*2.-1.).s); hi=X(q,v('DOT_PRODUCT',v('SUBTRACT',P(),c),n)); push=q.most(.005-hi,0.)*q.ramp(far,.045,.03)*q.ramp(q.abs(hi)/q.most(far,1e-5),.3,.7)*q.most(alike,0.); push=q.least(push*.3,.003)*q.ramp(q.abs(facing),.1,.5); g=t.move(g,t.add(P(),t.scale(n,push.s)),close.s)
        g=t.move(g,t.add(P(),t.xyz(0.,0.,(q.most(low-q.split(P())[2],0.)*S('Floor')).s)))
        t.put(g,ro.inputs['Geometry']); g=ro.outputs['Geometry']
        for k in range(SLOTS): g=N('GeometryNodeRemoveAttribute',{'Geometry':g,'Name':f'n{k}'}); g=N('GeometryNodeRemoveAttribute',{'Geometry':g,'Name':f'l{k}'})
        for n_ in('by arm push','arm room','arm from','room','from','moved by','off trunk','off arm','outward','its sleeve','at trunk','at arm','at under','pushed','ask'): g=N('GeometryNodeRemoveAttribute',{'Geometry':g,'Name':n_})
        return g
    g=settle(g,t['Rounds'],S('Stiffness'),S('Fall'),S('Squash'))
    g=N('GeometryNodeSubdivideMesh',{'Mesh':g,'Level':1}); nz=N('ShaderNodeTexNoise',{'Vector':t.scale(t.attr('home'),14.),'Scale':1.,'Detail':1.}); g=t.move(g,t.add(P(),t.scale(Nor(),((X(q,nz)-.5)*.006*(1.-F('held'))).s)))   # the same small unevenness every time, for folds to start from
    g=settle(g,t['Crease rounds'],S('Crease stiffness'),S('Fall')*.5,1.,S('Creases'))
    return t.done(g)
def steady(name='Steady'):
    """For animation: the cloth eases from the last frame's folds to the new ones, measured from the moving body, so a fold that changes its mind slides instead of jumping. Ease 0 is off, for stills."""
    t=nodes.Tree(name); V='FLOAT_VECTOR'; N=lambda k,i=None,o=0,**p:t.node(k,i or {},o,**p); v=t.v; P=lambda:N('GeometryNodeInputPosition'); t.setting('Ease','Float',0.,0,.9)
    g=N('GeometryNodeStoreNamedAttribute',{'Geometry':t['Geometry'],'Name':'off','Value':v('SUBTRACT',P(),t.attr('start'))},data_type=V,domain='POINT')
    si,so=(t.g.nodes.new('GeometryNodeSimulation'+k) for k in('Input','Output')); si.pair_with_output(so); t.put(g,si.inputs['Geometry']); last=si.outputs['Geometry']
    s=t.node('GeometryNodeSampleIndex',{'Geometry':last,'Index':N('GeometryNodeInputIndex')},None,data_type=V,domain='POINT'); t.put(t.attr('off'),next(x for x in s.inputs if x.name=='Value' and x.enabled)); old=next(x for x in s.outputs if x.enabled)
    keep=t.m('MULTIPLY',t['Ease'],t.m('LESS_THAN',si.outputs['Delta Time'],.11))   # a jump to another time starts afresh
    now=N('GeometryNodeStoreNamedAttribute',{'Geometry':g,'Name':'off','Value':t.add(t.attr('off'),t.scale(v('SUBTRACT',old,t.attr('off')),keep))},data_type=V,domain='POINT'); t.put(now,so.inputs['Geometry'])
    w=t.node('GeometryNodeSwitch',{},None,input_type='GEOMETRY'); k=[x for x in w.inputs if x.enabled]; t.put(t.m('GREATER_THAN',t['Ease'],0.),k[0]); t.put(t['Geometry'],k[1]); t.put(t.move(so.outputs['Geometry'],t.add(t.attr('start'),t.attr('off'))),k[2])   # for stills nothing is remembered, or a posed build would keep the shape from before the pose
    return t.done(next(x for x in w.outputs if x.enabled))
def on_foot(name='On the foot'):
    """Seats a firm shoe on a foot. The heel, both sides of the ball, the instep and the toes are found on the body, and the shoe is turned, sized and bent at the ball to match."""
    t=nodes.Tree(name); q=Sums(t.g); q.tree=t; V='FLOAT_VECTOR'; N=lambda k,i=None,o=0,**p:t.node(k,i or {},o,**p); v,P=t.v,lambda:N('GeometryNodeInputPosition'); F=lambda n:X(q,t.attr(n,'FLOAT'))
    t.setting('Body','Object'); t.setting('Unbent body','Object'); t.setting('Right','Float',0.,0,1); t.setting('Fits the wearer','Float',1.,0,1); t.setting('Far','Float',0.,0,1,tip='1 uses the light version inside the shoe, for when it is far away'); R=X(q,t['Right']); flip=1.-R*2.
    get=lambda n:N('GeometryNodeObjectInfo',{'Object':t[n]},None,transform_space='RELATIVE').outputs['Geometry']; on=lambda ss:next(s for s in ss if s.name=='Value' and s.enabled)
    s=t.node('GeometryNodeSampleIndex',{'Geometry':get('Body'),'Index':N('GeometryNodeInputIndex')},None,data_type=V,domain='POINT'); t.put(P(),on(s.inputs)); body=t.move(t.node('GeometryNodeStoreNamedAttribute',{'Geometry':get('Unbent body'),'Name':'still','Value':P()},data_type=V,domain='POINT'),next(x for x in s.outputs if x.enabled))
    # the body's own places, turned to the foot's: along from the heel, outwards, and up
    ax,ay=float(foot.AX[0]),float(foot.AX[1]); px,py=float(foot.PX[0]),float(foot.PX[1]); cx,cy=map(float,foot.C0)
    def feet(x,y,z): x,y=x-cx,y-cy; return x*ax+y*ay,x*px+y*py,z-float(foot.Z0)
    rx,ry,rz=q.split(t.attr('rest')); L,W,Z=feet(rx*flip*.001,ry*.001,rz*.001); idx=q.math('LESS_THAN',X(q,N('GeometryNodeInputIndex')),13379.5); side=q.math('GREATER_THAN',rx*flip,15.); box=lambda *c:__import__('functools').reduce(lambda a,b:a*b,[q.math('GREATER_THAN',k,lo)*q.math('LESS_THAN',k,hi) for k,lo,hi in c])*idx*side
    marks={'heel':box((L,-.02,.05),(Z,-.02,.04)),'inner':box((L,.12,.165),(Z,-.02,.03),(W,-.09,-.03)),'outer':box((L,.12,.165),(Z,-.02,.03),(W,.012,.06)),'instep':box((L,.075,.11),(Z,.045,.08)),'toes':box((L,.185,.25),(Z,-.02,.05)),'ankle':box((L,-.02,.09),(Z,.062,.085)),'arch':box((L,.035,.075),(Z,.025,.045),(W,-.08,-.030))}
    marks.update({'middle in':box((L,.045,.095),(Z,-.02,.03),(W,-.09,-.02)),'middle out':box((L,.045,.095),(Z,-.02,.03),(W,.008,.06))})
    stat=lambda f,sel,k,out:(lambda n:(t.put(f,next(s for s in n.inputs if s.name=='Attribute' and s.enabled)),next(s for s in n.outputs if s.name==out and s.enabled))[1])(t.node('GeometryNodeAttributeStatistic',{'Geometry':body,'Selection':sel.s},None,data_type=k,domain='POINT'))
    place=lambda f:{k:stat(f,sel,V,'Mean') for k,sel in marks.items()}
    D_=lambda a,b:X(q,v('DOT_PRODUCT',a,b)); sub=lambda a,b:v('SUBTRACT',a,b); unit=lambda a:v('NORMALIZE',a); cross=lambda a,b:v('CROSS_PRODUCT',a,b); tall=lambda a:q.split(a)[2]
    bend=lambda toes,F_:(lambda d:q.math('ARCTAN2',D_(d,F_['z']),D_(d,F_['x'])))(sub(toes,F_['ball'])); ankle=lambda at,F_:(D_(sub(at,F_['heel']),F_['x']),D_(sub(at,F_['heel']),F_['y']))
    def stands(f,hand=None):   # the directions and sizes of a foot that stands on the ground. A sole is flat on the ground there, whatever the shape of the foot
        m=place(f); ground=X(q,stat(tall(f).s,box((L,-.05,.32),(Z,-.04,.03)),'FLOAT','Min'))
        flat=lambda a:(lambda c:t.xyz(c[0].s,c[1].s,ground.s))(q.split(a)); ball=flat(t.scale(t.add(m['inner'],m['outer']),.5)); o=flat(m['heel']); up=t.xyz(0.,0.,1.); x=unit(sub(ball,o)); y=cross(up,x); y=y if hand is None else t.scale(y,hand.s)
        F_=dict(o=o,ball=ball,x=x,y=y,z=up,heel=m['heel']); return m,{**F_,'long':X(q,v('DISTANCE',ball,o)),'wide':D_(sub(m['outer'],m['inner']),y),'high':tall(m['instep'])-ground,'up':tall(m['heel'])-ground,'arch':D_(sub(m['arch'],m['heel']),y),'ank':ankle(m['ankle'],F_),'bend':bend(m['toes'],F_)}
    def firm(m): mid=t.scale(t.add(m['middle in'],m['middle out']),.5); x=unit(sub(mid,m['heel'])); z=unit(cross(x,sub(m['middle out'],m['middle in']))); return x,cross(z,x),z   # the part of a foot that never bends, between the heel and the ball
    _,A=stands(t.v('MULTIPLY',t.scale(t.attr('rest'),.001),t.xyz(flip.s,1.,1.))); still=t.attr('still'); mu,U=stands(still,flip); mp=place(P()); fu,fp=firm(mu),firm(mp)
    turned=lambda d:t.add(*[t.scale(b,D_(d,a).s) for a,b in zip(fu,fp)]); carried=lambda at:t.add(mp['heel'],turned(sub(at,mu['heel'])))   # from the standing foot to the posed one
    B={**U,'o':carried(U['o']),'ball':carried(U['ball']),'heel':mp['heel'],**{k:turned(U[k]) for k in'xyz'}}; B['bend']=A['bend']+bend(mp['toes'],B)-U['bend']; B['ank']=ankle(mp['ankle'],B)
    fit=X(q,t['Fits the wearer']); sx,sy=(1.+(B[k]/A[k]-1.)*fit for k in('long','wide')); sz=1.+(q.abs(B['high'])/q.abs(A['high'])-1.)*fit; sz=q.least(q.most(sz,sx*.85),sx*1.25)
    # the right shoe is the left one in a mirror, so the outward direction stays outward
    d=sub(P(),A['o']); a,b,c=(D_(d,A[k]) for k in'xyz'); home_ball=A['long']; a,b=a*sx,b*sy; bl=home_ball*sx
    # the sole keeps its thickness, whatever the size
    c=q.most(c,0.)*sz+q.least(c,0.)
    # the padded collar gives with the ankle
    cz=c/sz-A['up']; give=q.ramp(cz,.028,.062)*(1.-q.ramp(a/sx,.085,.125)); lim=lambda d:q.least(q.most(d,-.014),.014); a=a+lim(B['ank'][0]-A['ank'][0]*sx)*give; b=b+lim(B['ank'][1]-A['ank'][1]*sy)*give
    turn=q.least(q.most(B['bend']-A['bend'],-.9),.9); up_=q.math('MULTIPLY',turn,1.); past=q.ramp(a/bl,.93,1.14); an=up_*past; u=a-bl; piv=c+.0
    # a fuller foot pushes the inner side out
    b=b+q.most(q.least(B['arch']-A['arch']*sy,0.),-.014)*fit*1.25*q.ramp(cz,.002,.018)*(1.-q.ramp(b/sy,-.022,-.002))*q.ramp(a/sx,-.005,.03)*(1.-q.ramp(a/sx,.085,.125))
    a2=bl+u*q.math('COSINE',an)-piv*q.math('SINE',an); c2=u*q.math('SINE',an)+piv*q.math('COSINE',an)
    g=N('GeometryNodeDeleteGeometry',{'Geometry':t['Geometry'],'Selection':q.math('GREATER_THAN',q.abs(F('far')-X(q,t['Far'])),.5).s},domain='FACE'); g=t.move(g,t.add(B['o'],t.scale(B['x'],a2.s),t.scale(B['y'],b.s),t.scale(B['z'],c2.s)))
    # the top of the tongue rests on the shin, whatever the shape of the leg. Shoes mark it with the attribute tongue, and without one nothing moves
    skin=N('GeometryNodeSeparateGeometry',{'Geometry':get('Body'),'Selection':(side*q.math('LESS_THAN',Z,.2)).s},domain='FACE'); near=lambda val:(lambda n:(t.put(val,on(n.inputs)),next(x for x in n.outputs if x.name=='Value' and x.enabled))[1])(t.node('GeometryNodeSampleNearestSurface',{'Mesh':skin,'Sample Position':P()},None,data_type=V))
    at,out=near(P()),near(N('GeometryNodeInputNormal')); off=D_(sub(P(),at),out); outer=q.math('GREATER_THAN',D_(N('GeometryNodeInputNormal'),out),0.)*(1.-R*2.)+R
    push=q.least(q.most(.0012+outer*.0032-off,0.),.02)*F('tongue'); bl_=t.g.nodes.new('GeometryNodeBlurAttribute'); bl_.data_type='FLOAT_VECTOR'; t.put(t.scale(out,push.s),on(bl_.inputs)); bl_.inputs['Iterations'].default_value=2; g=t.move(g,t.add(P(),next(x for x in bl_.outputs if x.enabled)))
    fl=N('GeometryNodeFlipFaces',{'Mesh':g,'Selection':t.m('GREATER_THAN',R.s,.5)}); return t.done(fl)
def finish(name='Finish'):
    """Turns the settled cloth into a garment: smooth, with fine creases where it is squashed, and thicker at the folded edges."""
    t=nodes.Tree(name); q=Sums(t.g); q.tree=t; N=lambda k,i=None,o=0,**p:t.node(k,i or {},o,**p); P=lambda:N('GeometryNodeInputPosition'); f=lambda n:X(q,t.attr(n,'FLOAT'))
    t.setting('Thickness','Float',.0009,.0001,.01); t.setting('Fineness','Int',1,0,4); t.setting('Material','Material')
    b=t.g.nodes.new('GeometryNodeBlurAttribute'); b.data_type='FLOAT_VECTOR'; on=lambda ss:next(x for x in ss if x.name=='Value' and x.enabled); t.put(P(),on(b.inputs)); b.inputs['Iterations'].default_value=4; t.put(((1.-q.ramp(f('hem'),.02,.5))*.7).s,b.inputs['Weight'])   # the cloth is settled on small triangles, which would show as regular bumps
    s=N('GeometryNodeSubdivisionSurface',{'Mesh':t.move(t['Geometry'],on(b.outputs)),'Level':t['Fineness']},None); s.inputs['UV Smooth'].default_value='None' ; g=s.outputs[0]
    # seams sink in, and the cloth beside them swells a little
    sm=f('seam'); g=t.move(g,t.add(P(),t.scale(N('GeometryNodeInputNormal'),(q.ramp(sm,.72,1.)*-.0016+q.between(sm,.35,.65,.65,.8)*.0005).s)))
    g=t.move(g,t.add(P(),t.scale(N('GeometryNodeInputNormal'),(q.ramp(f('double'),.5,.62)*.0009).s)))
    # puckers along the folded edges
    pk=N('ShaderNodeTexNoise',{'Vector':t.scale(t.attr('home'),160.),'Scale':1.,'Detail':0.}); g=t.move(g,t.add(P(),t.scale(N('GeometryNodeInputNormal'),((X(q,pk)-.5)*q.ramp(f('hem'),.02,.5)*q.ramp(f('hem'),1.,.6)*.0022).s)))
    th=X(q,t['Thickness'])*(1.+q.ramp(f('hem'),.02,.15)*1.); x=t.node('GeometryNodeExtrudeMesh',{'Mesh':g,'Offset':t.node('GeometryNodeInputNormal'),'Offset Scale':th.s,'Individual':False},None); back=N('GeometryNodeFlipFaces',{'Mesh':g}); g=N('GeometryNodeMergeByDistance',{'Geometry':None,'Distance':1e-6},None); jn=t.g.nodes.new('GeometryNodeJoinGeometry'); sf=lambda g,v:N('GeometryNodeStoreNamedAttribute',{'Geometry':g,'Name':'face','Value':v},data_type='FLOAT',domain='FACE'); [t.g.links.new(o,jn.inputs[0]) for o in(sf(x.outputs['Mesh'],x.outputs['Top']),sf(back,0.))]; t.put(jn.outputs[0],g.inputs['Geometry']); g=N('GeometryNodeSetShadeSmooth',{'Geometry':g.outputs[0]})
    return t.done(N('GeometryNodeSetMaterial',{'Geometry':g,'Material':t['Material']}))
def on_cloth(name,stitch):
    """Things drawn on the flat pattern, put on the garment as it is worn. Stitching follows lines; patches lie on top."""
    t=nodes.Tree(name); q=Sums(t.g); q.tree=t; N=lambda k,i=None,o=0,**p:t.node(k,i or {},o,**p); P=lambda:N('GeometryNodeInputPosition'); t.setting('Garment','Object'); t.setting('Material','Material'); t.setting('Thickness','Float',.0009,0,.02); t.setting('Lift','Float',.0001,0,.02)
    cl=N('GeometryNodeObjectInfo',{'Object':t['Garment']},None,transform_space='RELATIVE').outputs['Geometry']; cl=N('GeometryNodeSeparateGeometry',{'Geometry':cl,'Selection':t.m('GREATER_THAN',t.attr('face','FLOAT'),.5)},domain='FACE')
    def at(val):
        n=t.node('GeometryNodeSampleUVSurface',{'Mesh':cl,'UV Map':t.attr('UVMap'),'Sample UV':P()},None,data_type='FLOAT_VECTOR'); t.put(val,n.inputs['Value']); return n.outputs['Value'],n.outputs['Is Valid']
    p,ok=at(P()); no,_=at(N('GeometryNodeInputNormal')); g=t['Geometry']
    st=lambda g,n,v,k='FLOAT_VECTOR':t.node('GeometryNodeStoreNamedAttribute',{'Geometry':g,'Name':n,'Value':v},data_type=k,domain='POINT')
    if stitch: t.setting('Stitch length','Float',.0032,.001,.02); c=N('GeometryNodeMeshToCurve',{'Mesh':g}); rs=t.node('GeometryNodeResampleCurve',{'Curve':c,'Length':t['Stitch length']},None); rs.inputs['Mode'].default_value='Length'; g=N('GeometryNodeCurveToPoints',{'Curve':rs.outputs[0]},None,mode='EVALUATED'); g=g.outputs['Points']; g=st(g,'next',t.add(P(),t.scale(t.attr('tangent'),.0015)))
    if stitch:
        # each stitch runs from its own place to just short of the next
        def at2(val,uv): n=t.node('GeometryNodeSampleUVSurface',{'Mesh':cl,'UV Map':t.attr('UVMap'),'Sample UV':uv},None,data_type='FLOAT_VECTOR'); t.put(val,n.inputs['Value']); return n.outputs['Value'],n.outputs['Is Valid']
        nx,ok2=at2(P(),t.attr('next')); g=st(g,'dir',t.v('SUBTRACT',nx,p)); g=st(g,'nor',no); g=N('GeometryNodeStoreNamedAttribute',{'Geometry':g,'Name':'ok','Value':t.m('MULTIPLY',ok,ok2)},data_type='FLOAT',domain='POINT'); g=t.move(g,t.add(p,t.scale(no,t.m('ADD',t.m('MULTIPLY',t.attr('over','FLOAT'),.00105),.00005))))
        g=N('GeometryNodeDeleteGeometry',{'Geometry':g,'Selection':t.m('LESS_THAN',t.attr('ok','FLOAT'),.5)},domain='POINT')
        rot=N('FunctionNodeAxesToRotation',{0:t.attr('dir'),1:t.attr('nor')},primary_axis='X',secondary_axis='Z'); b=t.node('GeometryNodeMeshUVSphere',{'Segments':6,'Rings':4,'Radius':1.}); g=N('GeometryNodeInstanceOnPoints',{'Points':g,'Instance':b,'Rotation':rot,'Scale':t.xyz(.00135,.00027,.00022)}); g=N('GeometryNodeRealizeInstances',{'Geometry':g})
    else:
        g=st(g,'nor',no); g=N('GeometryNodeStoreNamedAttribute',{'Geometry':g,'Name':'ok','Value':ok},data_type='FLOAT',domain='POINT'); g=t.move(g,t.add(p,t.scale(no,t['Lift']))); g=N('GeometryNodeDeleteGeometry',{'Geometry':g,'Selection':t.m('LESS_THAN',t.attr('ok','FLOAT'),.5)},domain='POINT'); x=t.node('GeometryNodeExtrudeMesh',{'Mesh':g,'Offset':t.attr('nor'),'Offset Scale':t['Thickness'],'Individual':False},None); g=x.outputs['Mesh']
    return t.done(N('GeometryNodeSetMaterial',{'Geometry':N('GeometryNodeSetShadeSmooth',{'Geometry':g}),'Material':t['Material']}))
def covered(name='Covered'):
    """Takes away the parts of a layer that are out of sight under a garment, apart from a margin at the garment's edges."""
    t=nodes.Tree(name); q=Sums(t.g); q.tree=t; t.setting('Garment','Object'); t.setting('Margin','Float',.03,0,.2); t.setting('Depth','Float',.05,0,.2); t.setting('Snug','Float',0.,0,.05)
    g=t.node('GeometryNodeObjectInfo',{'Object':t['Garment']},None,transform_space='RELATIVE').outputs['Geometry']; P=lambda:t.node('GeometryNodeInputPosition')
    face=t.node('GeometryNodeSeparateGeometry',{'Geometry':g,'Selection':t.m('GREATER_THAN',t.attr('face','FLOAT'),.5)},domain='FACE'); nr=t.node('GeometryNodeInputNormal')
    ray=t.node('GeometryNodeRaycast',{'Target Geometry':face,'Source Position':t.v('SUBTRACT',P(),t.scale(nr,t['Depth'])),'Ray Direction':nr,'Ray Length':.19},None); hit=t.m('MULTIPLY',ray.outputs['Is Hit'],t.m('GREATER_THAN',t.v('DOT_PRODUCT',nr,ray.outputs['Hit Normal']),0.)); sn=t.node('GeometryNodeSampleNearestSurface',{'Mesh':face,'Sample Position':P()},None,data_type='FLOAT'); t.put(t.attr('deep','FLOAT'),next(s for s in sn.inputs if s.name=='Value' and s.enabled)); firm=t.m('GREATER_THAN',t['Snug'],0.); hit=t.pick(firm,hit,t.m('MULTIPLY',t.m('GREATER_THAN',next(s for s in sn.outputs if s.name=='Value' and s.enabled),.5),t.m('LESS_THAN',t.node('GeometryNodeProximity',{0:face,'Sample Position':P()},None,target_element='FACES').outputs['Distance'],t['Snug'])))   # a firm item hides what lies deep in it
    # only what the garment was made to cover. A hand resting on the trousers isn't, because on the standard body it is nowhere near them
    hm=t.node('GeometryNodeSampleNearestSurface',{'Mesh':face,'Sample Position':ray.outputs['Hit Position']},None,data_type='FLOAT_VECTOR'); t.put(t.attr('home'),next(s for s in hm.inputs if s.name=='Value' and s.enabled)); there=next(s for s in hm.outputs if s.name=='Value' and s.enabled); rest=t.scale(t.attr('rest'),.001); none=q.math('LESS_THAN',X(q,t.v('LENGTH',rest)),1e-6)
    here=t.add(rest,t.scale(t.attr('home'),none.s)); far=q.math('GREATER_THAN',X(q,t.v('DISTANCE',here,there)),.08)*q.math('GREATER_THAN',X(q,t.v('LENGTH',there)),1e-6)*q.math('GREATER_THAN',X(q,t.v('LENGTH',here)),1e-6); loose=(X(q,hit)*(1.-far)*q.math('GREATER_THAN',X(q,ray.outputs['Hit Distance'])-X(q,t['Depth']),-.015)*q.math('LESS_THAN',X(q,ray.outputs['Hit Distance'])-X(q,t['Depth']),.035)).s; hit=t.pick(firm,loose,hit)   # cloth further off than this can't be poked through, so there's nothing to hide; nor is skin that stands well outside the cloth, such as an elbow bent over the edge of a sleeve
    edge=t.node('GeometryNodeSeparateGeometry',{'Geometry':g,'Selection':t.m('GREATER_THAN',t.attr('hem','FLOAT'),.95)},domain='POINT'); near=t.node('GeometryNodeProximity',{0:edge,'Sample Position':P()},None,target_element='POINTS').outputs['Distance']
    # skin that stands outside the cloth, where the garment covers it on the standard body: the fold of an armpit under a raised arm. The cloth is then found inwards from the skin. Skin inside an open sleeve has the cloth outside it, so it stays
    soft=lambda g: t.pick(firm,g,None,'GEOMETRY'); back_in=t.node('GeometryNodeRaycast',{'Target Geometry':face,'Source Position':P(),'Ray Direction':t.scale(nr,-1.),'Ray Length':.09},None); out=X(q,back_in.outputs['Is Hit'])*q.math('GREATER_THAN',X(q,t.v('DOT_PRODUCT',nr,back_in.outputs['Hit Normal'])),0.)
    at_home=X(q,t.node('GeometryNodeProximity',{0:t.move(soft(face),t.attr('home')),'Sample Position':here},None,target_element='FACES').outputs['Distance'])
    proud=out*q.math('LESS_THAN',at_home,.07)*(1.-X(q,firm))*q.math('GREATER_THAN',X(q,t.v('LENGTH',here)),1e-6)
    edge=t.move(edge,t.attr('home')); at_edge=X(q,t.node('GeometryNodeProximity',{0:edge,'Sample Position':here},None,target_element='POINTS').outputs['Distance']); proud=proud*q.math('GREATER_THAN',at_edge,at_home*2.)   # a bare arm beyond its sleeve is as near to the edge as to the cloth
    near=q.least(X(q,near),at_edge).s   # on the standard body too, because a bent elbow leaves the edge of its sleeve
    hid=t.node('GeometryNodeStoreNamedAttribute',{'Geometry':t['Geometry'],'Name':'hid','Value':q.most(X(q,hit)*q.math('GREATER_THAN',X(q,near),X(q,t['Margin'])),proud*q.math('GREATER_THAN',X(q,near),q.least(X(q,t['Margin']),.05))).s},data_type='FLOAT',domain='POINT'); inn=t.node('GeometryNodeSetPosition',{'Geometry':hid,'Offset':t.scale(t.node('GeometryNodeInputNormal'),(X(q,hit)*-.014).s)})
    back=t.node('GeometryNodeRaycast',{'Target Geometry':face,'Source Position':P(),'Ray Direction':t.scale(nr,-1.),'Ray Length':.014},None); press=X(q,t.m('MULTIPLY',back.outputs['Is Hit'],t.m('GREATER_THAN',t.v('DOT_PRODUCT',nr,back.outputs['Hit Normal']),.2)))*X(q,firm)
    move=X(q,hit)*.014*q.ramp(X(q,ray.outputs['Hit Distance'])-X(q,t['Depth']),.03,.015)*q.most(X(q,firm),q.ramp(X(q,near),.004,.04)); move=q.most(move,press*(X(q,back.outputs['Hit Distance'])+.003)); inn=t.node('GeometryNodeSetPosition',{'Geometry':hid,'Offset':t.scale(t.node('GeometryNodeInputNormal'),(move*-1.).s)})   # a firm edge presses in what stands outside it
    return t.done(t.node('GeometryNodeDeleteGeometry',{'Geometry':inn,'Selection':t.m('GREATER_THAN',t.attr('hid','FLOAT'),.5)},domain='POINT'))

def together(name='Together'):
    """Joins up to three pieces, so that the next layer has one thing to go over."""
    t=nodes.Tree(name); K=('First','Second','Third'); [t.setting(k,'Object') for k in K]; j=t.g.nodes.new('GeometryNodeJoinGeometry'); [t.g.links.new(t.node('GeometryNodeObjectInfo',{'Object':t[k]},None,transform_space='RELATIVE').outputs['Geometry'],j.inputs[0]) for k in K]; return t.done(t.node('GeometryNodeSetShadeSmooth',{'Geometry':j.outputs[0]}))


KINDS = 8
def materials(name='Materials'):
    """Gives each part of a model its own material, in the order of the model's material slots. Set as many as the model has."""
    t=nodes.Tree(name); q=Sums(t.g); [t.setting(f'Material {i+1}','Material') for i in range(KINDS)]
    g=t.node('GeometryNodeStoreNamedAttribute',{'Geometry':t['Geometry'],'Name':'kind','Value':t.node('GeometryNodeInputMaterialIndex')},data_type='INT',domain='FACE')   # kept first, because the slots change as materials are set
    for i in range(KINDS): g=t.node('GeometryNodeSetMaterial',{'Geometry':g,'Selection':t.m('COMPARE',t.attr('kind','INT'),float(i),.5),'Material':t[f'Material {i+1}']})
    return t.done(t.node('GeometryNodeRemoveAttribute',{'Geometry':g,'Name':'kind'}))


ABOUT = {   # what each setting does, for everyone who opens the file
    'Body': 'The posed body, which the garment goes on', 'Unbent body': 'The same body before it is posed, with its points in the same order', 'Worn over': 'What is already on. Leave it empty for the first layer', 'Garment': 'The garment this goes with',
    'Fits the wearer': '1 makes it to measure. 0 keeps its own size', 'Looseness': 'How much bigger the cloth is than its pattern', 'Fall': 'How far the cloth falls in each round', 'Gap': 'How far the cloth stays off the skin', 'Grip': 'How much the cloth holds on to what it rests on', 'Squash': 'How much the cloth resists being squashed',
    'Floor': '1 keeps the cloth above the floor', 'Sole height': 'How thick the soles are that the wearer stands on', 'Stiffness': 'How much the whole garment resists folding', 'Crease stiffness': 'How much small creases are smoothed', 'Creases': 'How much spare cloth there is for small creases', 'Collar hold': 'How firmly a collar stays round the neck',
    'Arm push': 'How much an arm or hand pushes the cloth in', 'Rounds': 'How long the whole garment takes to settle', 'Crease rounds': 'How long the creases take to settle', 'Ease': 'How much of the last frame is kept. 0 is off, for stills', 'Fineness': 'How finely the cloth is divided. 2 is for close-ups',
    'Thickness': 'How thick it is', 'Lift': 'How far it stands off the garment', 'Stitch length': 'From the start of one stitch to the next', 'Material': 'What it is made of', 'Margin': 'How much skin is kept inside the edges of the garment', 'Depth': 'How far under the skin to start looking for the garment', 'Snug': 'For firm things such as shoes: hides what lies this close inside them. 0 is for cloth',
    **{f'Material {i+1}': f'For the parts in material slot {i+1}' for i in range(KINDS)},
    'Right': '1 makes the right shoe', 'First': 'A piece to join', 'Second': 'A piece to join', 'Third': 'A piece to join'}
LENGTHS = ('Gap', 'Sole height', 'Thickness', 'Lift', 'Stitch length', 'Margin', 'Depth', 'Snug', 'Fall')


def described(g):
    for s in g.interface.items_tree:
        if s.item_type == 'SOCKET' and s.in_out == 'INPUT' and s.name in ABOUT:
            s.description = s.description or ABOUT[s.name]
            if s.name in LENGTHS: s.subtype = 'DISTANCE'
    return g


def build():
    offer('Puts a soft garment on someone and lets it hang', described(wear())); offer('For animation: folds slide from one frame to the next', described(steady())); offer('Gives settled cloth its thickness, edges and seams', described(finish())); offer('Stitching that follows a garment', described(on_cloth('Stitching', True))); offer('Pockets, loops and buttons that lie on a garment', described(on_cloth('Patches', False)))
    offer('Takes away the skin that a garment hides', described(covered())); offer('Seats a firm shoe on a foot', described(on_foot())); offer('Joins pieces for the next layer to go over', described(together())); offer('Gives each part of a model its own material', described(materials()))
