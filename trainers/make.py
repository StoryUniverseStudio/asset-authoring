"""Builds the Trainers: a low shoe for the standard left foot. On the foot, in Clothes fit, puts it on someone and mirrors it for the right one."""
import bpy, bmesh, numpy as np
import library
from clothes.foot import C0, Z0, home
from human.files import offer

NAME = 'Trainers'
MATERIALS = {'leather': ('leather/Leather', 'Shoe leather'), 'overlay': ('suede/Suede', 'Suede'), 'rubber': ('plastic/Plastic', 'White soft plastic'), 'lace': ('cotton-fabric/Cotton fabric', 'White cotton'), 'lining': ('cotton-fabric/Cotton fabric', 'Grey jersey'), 'metal': ('zinc-plated-steel/Zinc-plated steel', 'Zinc-plated steel'), 'thread': ('canvas/Canvas', 'Linen thread')}


def loop(pts,n):   # a smooth closed line through points, n places per step
    P=np.array(pts,float); m=len(P); out=[]
    for i in range(m):
        a,b,c,d=P[(i-1)%m],P[i],P[(i+1)%m],P[(i+2)%m]; t=np.arange(n)[:,None]/n; out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.concatenate(out)
# the edge of the sole, and the edge of the opening, step by step round the foot: heel, inner side, toe, outer side
EDGE=[(-.008,-.017),(.007,-.043),(.040,-.049),(.072,-.049),(.105,-.050),(.135,-.054),(.167,-.056),(.203,-.050),(.231,-.024),(.226,.006),(.200,.025),(.165,.035),(.130,.036),(.095,.029),(.060,.020),(.030,.014),(.006,.006)]
OPEN=[(.004,-.018,.078),(.014,-.042,.068),(.040,-.051,.058),(.066,-.053,.062),(.088,-.045,.073),(.110,-.030,.060),(.130,-.026,.049),(.147,-.020,.0425),(.153,-.011,.041),(.147,-.003,.042),(.130,.003,.047),(.110,.007,.056),(.088,.011,.067),(.066,.014,.058),(.040,.011,.053),(.020,.007,.060),(.008,-.002,.071)]
N_=10; M=len(EDGE)*N_
def smooth(c,k):
    for _ in range(k): c=.5*c+.25*(np.roll(c,1,0)+np.roll(c,-1,0))
    return c
E_=smooth(loop(EDGE,N_),12); O_=smooth(loop(OPEN,N_),8)
def at(c,u): u=np.asarray(u)%M; i=np.floor(u).astype(int); f=(u-i)[...,None]; return c[i%M]*(1-f)+c[(i+1)%M]*f
def upper(u,v):   # the shoe's upper: v is 0 at the sole and 1 at the opening
    u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); e,o=at(E_,u),at(O_,u); p0=np.concatenate([e*1.,np.zeros(e.shape[:-1]+(1,))],-1); h=p0-o; h=h*[1,1,0]; far=np.linalg.norm(h,axis=-1,keepdims=True); z3=o[...,2:]
    p1=p0+np.concatenate([np.zeros(e.shape),np.minimum(z3*.62,.027)],-1)+h/np.maximum(far,1e-6)*.0045; p2=o+h*.62+np.concatenate([np.zeros(e.shape),-z3*.34*np.clip(1-far/.055,0,1)-.008*np.clip((far-.03)/.05,0,1)],-1); t=v[...,None]; return (1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*o
def nrm(u,v,e=1e-2): a=upper(np.add(u,.3),v)-upper(np.add(u,-.3),v); b=upper(u,np.minimum(np.add(v,e),1))-upper(u,np.maximum(np.add(v,-e),0)); n=np.cross(a,b); n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9); return n
PARTS=[]   # name of material, points, faces, flat places
TONGUE={}
def add(mat,v,f,uv=None,hem=None): PARTS.append((mat,np.asarray(v,float),[tuple(map(int,x)) for x in f],np.asarray(uv if uv is not None else np.c_[v[:,0],v[:,1]],float),np.zeros(len(v)) if hem is None else np.asarray(hem,float)))
def sheet(mat,us,v0,v1,nv,lift,thick,closed=False,hem=False,puff=0.):   # a piece of the upper between two lines, with its edges turned in
    us=np.asarray(us,float); nu=len(us); v0,v1=np.broadcast_to(v0,nu),np.broadcast_to(v1,nu); t=np.linspace(0,1,nv); V=v0[:,None]+(v1-v0)[:,None]*t; U=np.repeat(us[:,None],nv,1); p=upper(U,V); n=nrm(U,V); s=1. if (n[0,nv//2,:2]@(at(E_,us[0])-at(O_,us[0])[:2]))>=0 or n[:,0,2].mean()>0 else -1.
    cen=np.array([.10,-.01,.02]); s=np.sign(((p-cen)*n).sum(-1).mean()); n=n*s; out=p+n*(lift+thick+puff*np.sin(np.pi*t)[None,:,None]); inn=p+n*lift; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,nv//2],axis=0),axis=1))]; K=np.linalg.norm(np.diff(p,axis=1),axis=2).cumsum(1); K=np.c_[np.zeros(nu),K]; uv=np.stack([np.repeat(L[:,None],nv,1),K],-1).reshape(-1,2)
    I=lambda i,j,k:(i%nu)*nv+j+k*nu*nv; f=[]; rn=nu if closed else nu-1
    for i in range(rn):
        for j in range(nv-1): q=(I(i,j,0),I(i+1,j,0),I(i+1,j+1,0),I(i,j+1,0)); r=tuple(x+nu*nv for x in q[::-1]); f+=[q,r]
        for j,fl in((0,1),(nv-1,0)): q=(I(i,j,0),I(i+1,j,0),I(i+1,j,1),I(i,j,1)); f.append(q[::-1] if fl else q)
    if not closed:
        for i,fl in((0,0),(nu-1,1)):
            for j in range(nv-1): q=(I(i,j,0),I(i,j+1,0),I(i,j+1,1),I(i,j,1)); f.append(q[::-1] if fl else q)
    v=np.r_[out.reshape(-1,3),inn.reshape(-1,3)]; a,b,c=v[f[0][0]],v[f[0][1]],v[f[0][2]]; fn=np.cross(b-a,c-a); f=f if fn@n[0,0]>0 else [x[::-1] for x in f]; h=np.zeros(len(v)); 
    if hem: h[np.arange(nu)*nv+nv-1]=1
    add(mat,v,f,np.r_[uv,uv+[0,.3]],h)
def tube(mat,c,r,n=8,closed=False,flat=1.,ups=None):   # a cord or band along a line
    c=np.asarray(c,float); m=len(c); t=(np.roll(c,-1,0)-np.roll(c,1,0)) if closed else np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; up=np.array([0,0,1.]) if ups is None else np.asarray(ups); up=np.broadcast_to(up,c.shape); a=np.cross(t,up); a/=np.maximum(np.linalg.norm(a,axis=1),1e-9)[:,None]; b=np.cross(a,t); th=np.arange(n)*2*np.pi/n; r=np.broadcast_to(r,m)
    v=(c[:,None]+a[:,None]*(np.cos(th)[None,:,None]*r[:,None,None])+b[:,None]*(np.sin(th)[None,:,None]*r[:,None,None]*flat)).reshape(-1,3); k=m if closed else m-1; f=[(i*n+j,i*n+(j+1)%n,((i+1)%m)*n+(j+1)%n,((i+1)%m)*n+j) for i in range(k) for j in range(n)]
    if not closed: f+=[tuple(range(n))[::-1],tuple((m-1)*n+j for j in range(n))]
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; A,B,C=v[f[0][0]],v[f[0][1]],v[f[0][2]]; fn=np.cross(B-A,C-A); f=f if fn@((A+B)/2-c[0])>0 else [x[::-1] for x in f]; add(mat,v,f,np.c_[np.repeat(L,n),np.tile(th*.004,m)])
def spring(L): return .009*np.clip((L-.155)/.07,0,2)**2+.004*np.clip((.02-L)/.03,0,2)**2
def stitch(us,vs,lift):   # a row of stitches on the upper
    p=upper(us,vs); n=nrm(us,vs); n*=np.sign(((p-[.10,-.01,.02])*n).sum(-1))[...,None]; p=p+n*lift; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; q=np.arange(.002,s[-1]-.002,.0032); g=lambda x:np.stack([np.interp(x,s,p[:,k]) for k in range(3)],1); gn=np.stack([np.interp(q,s,n[:,k]) for k in range(3)],1); a,b=g(q-.0011),g(q+.0011); V,Fa=[],[]
    for x,y,m in zip(a,b,gn):
        t=(y-x)/np.linalg.norm(y-x); w=np.cross(t,m); z=len(V); V+=[x,(x+y)/2+w*.0004,y,(x+y)/2-w*.0004,(x+y)/2+m*.0004]; Fa+=[(z,z+1,z+4),(z+1,z+2,z+4),(z+2,z+3,z+4),(z+3,z,z+4)]
    V=np.array(V); add('thread',V,Fa)
def upper_and_sole():
    k=N_; U=np.arange(M)*1.; un=lambda a,b,n:np.linspace(a*k,b*k,n)   # steps of the outlines
    sheet('leather',U,0.,1.,18,-.0016,.0016,closed=True,hem=True)
    # laid on top: toe guard, heel counter, and the two lace stays
    t=un(5.2,11.3,70); x=np.linspace(-1,1,70); hi=np.maximum(.50*(1-np.abs(x)**2.6)**.7,.02); sheet('overlay',t,0.,hi,7,0.,.0012); k_=hi>.12; stitch(t[k_],hi[k_]-.045,.0013)
    t=un(-2.4,2.4,60)%M; t=un(-2.4,2.4,60); x=np.linspace(-1,1,60); lo_=.93-.62*(1-np.abs(x)**3)*0-.0; hi=np.maximum(.92*(1-np.abs(x)**2.8)**.7,.02); sheet('overlay',t,0.,hi,8,0.,.0012); k_=hi>.12; stitch(t[k_],hi[k_]-.05,.0013)
    for a,b in((3.75,12.25),):
        t=un(a,b,110); far=np.linalg.norm(upper(t,np.ones(110))-upper(t,np.zeros(110)),axis=1); lo_=1-.0165/np.maximum(far,.02); sheet('overlay',t,lo_,.985,5,0.,.0013); stitch(t[1:-1],lo_[1:-1]+.035,.0014)
    # padding round the ankle
    c=at(O_,np.r_[un(12.3,17,48),un(0,3.7,38)[1:]]); dn=np.zeros_like(c); inw=np.array([.035,-.018,0])-c*[1,1,0]; inw/=np.linalg.norm(inw,axis=1)[:,None]; x=np.linspace(0,1,len(c)); tube('lining',c+inw*.0022+[0,0,-.0015],.0042*np.clip(np.minimum(x,1-x)*14,.35,1),10,flat=1.25)
    # tongue
    Ls=np.array([.153,.142,.126,.109,.094,.083,.076,.072]); Zs=np.array([.0385,.0415,.048,.057,.068,.080,.090,.096]); Ws=np.array([.010,.014,.018,.021,.0235,.025,.026,.025]); tt=np.r_[np.linspace(0,.70,24),1-.30*(1-np.sin(np.linspace(0,np.pi/2,13)[1:]))]; s=np.linspace(0,1,8); g=lambda y:np.interp(tt,s,y); Ls,Zs,Ws=(smooth_open(g(y)) for y in(Ls,Zs,Ws)); Ws=Ws*np.sqrt(1-.985*np.clip((tt-.70)/.30,0,1)**2); w=np.linspace(-1,1,15); dz=np.gradient(Zs,tt); dl=np.gradient(Ls,tt); nl=np.c_[-dz,dl]*-1; nl/=np.linalg.norm(nl,axis=1)[:,None]; nl*=np.sign(nl[:,1:2])
    P=np.stack([Ls[:,None]+0*w,-.0115+Ws[:,None]*w,Zs[:,None]-.0065*(w**2)*np.minimum(1,Ws[:,None]/.02)-.0015],-1); up=np.stack([nl[:,0][:,None]+0*w,.5*w[None]+0*Ls[:,None],nl[:,1][:,None]+0*w],-1); up/=np.linalg.norm(up,axis=-1,keepdims=True); edge=np.clip((1-np.abs(w))*5,0,1)[None,:]*np.clip((1-tt)*9,0,1)[:,None]; th=.0015+.0035*edge; a,b=P.shape[:2]; v=np.r_[(P+up*th[...,None]).reshape(-1,3),(P-up*.0015).reshape(-1,3)]; I=lambda i,j,q:i*b+j+q*a*b; f=[]
    for i in range(a-1):
        for j in range(b-1): q=(I(i,j,0),I(i+1,j,0),I(i+1,j+1,0),I(i,j+1,0)); f+=[q,tuple(z+a*b for z in q[::-1])]
    for i in range(a-1): f+=[(I(i,0,1),I(i+1,0,1),I(i+1,0,0),I(i,0,0)),(I(i,b-1,0),I(i+1,b-1,0),I(i+1,b-1,1),I(i,b-1,1))]
    for j in range(b-1): f+=[(I(a-1,j,1),I(a-1,j+1,1),I(a-1,j+1,0),I(a-1,j,0)),(I(0,j,0),I(0,j+1,0),I(0,j+1,1),I(0,j,1))]
    A,B,C=v[f[0][0]],v[f[0][1]],v[f[0][2]]; f=f if np.cross(B-A,C-A)[2]>0 else [x[::-1] for x in f]; add('leather',v,f,np.r_[np.stack([P[...,0],P[...,1]],-1).reshape(-1,2)]*1. if False else np.tile(np.stack([P[...,0],P[...,1]],-1).reshape(-1,2),(2,1)),np.tile(np.repeat(tt>.62,b),2)*1.); x=np.clip((tt-.48)/.20,0,1); TONGUE[len(PARTS)-1]=np.tile(np.repeat(x*x*(3-2*x),b),2)   # how freely each row of the tongue moves with the shin
    # eyelets and laces
    ui=un(4.05,6.95,6); uo=un(11.95,9.05,6); ey=[]
    for us in(ui,uo):
        far=np.linalg.norm(upper(us,np.ones(6))-upper(us,np.zeros(6)),axis=1); v_=1-.0075/far; p=upper(us,v_); n=nrm(us,v_); n*=np.sign(((p-[.10,-.01,.02])*n).sum(-1))[:,None]; ey.append((p+n*.0016,n))
        for q,m in zip(*ey[-1]): a=np.cross(m,[0,1,.2]); a/=np.linalg.norm(a); b_=np.cross(m,a); th=np.arange(14)*2*np.pi/14; tube('metal',q+(a[None]*np.cos(th)[:,None]+b_[None]*np.sin(th)[:,None])*.0027,.0008,6,closed=True,ups=m)
    (pi,ni),(po,no)=ey
    def band(a,b,na,nb,up): t=np.linspace(0,1,15)[:,None]; c=a*(1-t)+b*t+np.array([0,0,1.])*np.sin(np.pi*t)**.7*up; c[0]-=na*.002; c[-1]-=nb*.002; m=(na*(1-t)+nb*t); return c,m/np.linalg.norm(m,axis=1)[:,None]
    for i in range(6):
        c,m=band(pi[i],po[i],ni[i],no[i],.0058 if i else .0052); tube('lace',c,.0031,8,flat=.17,ups=m) if i in(0,5) else None
        if i<5:
            for (a,na),(b,nb),h in(((pi[i+1],ni[i+1]),(po[i],no[i]),.0062),((po[i+1],no[i+1]),(pi[i],ni[i]),.0078)): c,m=band(a,b,na,nb,h); tube('lace',c,.0031,8,flat=.17,ups=m)
    k0=(pi[0]+po[0])/2+[0.001,0,.0072]; th=np.linspace(0,2*np.pi,17)[:-1]; tube('lace',k0+np.c_[.0035*np.cos(th),.0045*np.sin(th),0*th],.0030,8,closed=True,flat=.8)
    for s in(-1,1):   # the bow: two loops and two ends, lying on the shoe
        t=np.linspace(0,1,30); lp=np.c_[.010*np.sin(2*np.pi*t)*1.0+.014*np.sin(np.pi*t),s*(.040*np.sin(np.pi*t)),-.016*np.sin(np.pi*t)**2+.0015*np.cos(np.pi*t)]; tube('lace',k0+lp,.0030,8,flat=.2)
        t=np.linspace(0,1,24); en=np.c_[.030*t+.006*np.sin(5*t),s*(.030*t+.006*np.sin(np.pi*t)),-.034*t**1.5+.006*np.sin(np.pi*t)]; tube('lace',k0+en,np.r_[np.full(20,.0029),np.full(4,.0016)],8,flat=.2)
    # sole: a cup the upper sits in
    c=np.array([.10,-.008]); e=E_; t=np.roll(e,-1,0)-np.roll(e,1,0); t/=np.linalg.norm(t,axis=1)[:,None]; on=np.c_[t[:,1],-t[:,0]]; on*=np.sign(((e-c)*on).sum(1).mean())
    prof=[(-.002,.0040),(.0008,.0056),(.0020,.0056),(.0026,.0049),(.0028,.0022),(.0023,.0018),(.0023,.0011),(.0029,.0007),(.0031,-.0055),(.0031,-.0098),(.0026,-.0103),(.0026,-.0110),(.0031,-.0115),(.0031,-.0148),(.0026,-.0157),(.0012,-.0160)]; V=[]
    for o,z in prof: q=e+on*o; V.append(np.c_[q,z+spring(q[:,0])*np.clip((.0056-z)/.0216,0,1)+.004*np.clip((q[:,0]-.19)/.035,0,1)**2*(z>0)])
    for r in(.97,.9,.7,.4,.12): q=c+(e+on*.001-c)*r; V.append(np.c_[q,np.full(M,-.0160)+spring(q[:,0])+.0016*(r<.95)])
    V=np.concatenate(V); rn=len(prof)+5; f=[(r*M+i,r*M+(i+1)%M,(r+1)*M+(i+1)%M,(r+1)*M+i) for r in range(rn-1) for i in range(M)]; f.append(tuple((rn-1)*M+i for i in range(M))); A,B,C=V[f[4*M][0]],V[f[4*M][1]],V[f[4*M][2]]; f=f if np.cross(B-A,C-A)[:2]@on[0]>0 else [x[::-1] for x in f]; per=np.r_[0,np.cumsum(np.linalg.norm(np.diff(e,axis=0),axis=1))]; add('rubber',V,f,np.c_[np.tile(per,rn),np.repeat(np.arange(rn)*.003,M)])
def tread():
    # raised wavy bars across the underside, inside a plain rim
    V,Fa=[],[]
    for L in np.arange(.002,.228,.0078):
        x=[]; e=E_; f=np.roll(e,-1,0)
        for p,q in zip(e,f):
            if (p[0]-L)*(q[0]-L)<0: x.append(p[1]+(q[1]-p[1])*(L-p[0])/(q[0]-p[0]))
        if len(x)<2 or max(x)-min(x)<.018: continue
        w=np.linspace(min(x)+.006,max(x)-.006,22); l=L+.0022*np.sin(w*2*np.pi/.019); z=spring(l); n=len(V)*1
        for i in range(22): V+=[(l[i]-.0025,w[i],z[i]-.0140),(l[i]-.0019,w[i],z[i]-.0160),(l[i]+.0019,w[i],z[i]-.0160),(l[i]+.0025,w[i],z[i]-.0140)]
        for i in range(21):
            a=n+i*4; b=a+4; Fa+=[(a+k,b+k,b+k+1,a+k+1) for k in range(3)]
        Fa+=[(n,n+1,n+2,n+3),(n+87,n+86,n+85,n+84)]
    V=np.array(V); a,b,c=V[Fa[1][0]],V[Fa[1][1]],V[Fa[1][2]]
    if np.cross(b-a,c-a)[2]>0: Fa=[x[::-1] for x in Fa]
    add('rubber',V,Fa)
def smooth_open(y):
    for _ in range(3): y=np.r_[y[0],.5*y[1:-1]+.25*(y[2:]+y[:-2]),y[-1]]
    return y
def mesh(name):
    if not PARTS: upper_and_sole(); tread()
    V,Fa,UV,mi,hem=[],[],[],[],[]; mats=sorted({p[0] for p in PARTS}); n=0
    for m,v,f,uv,h in PARTS: V.append(home(v)); Fa+=[tuple(i+n for i in x) for x in f]; UV.append(uv); mi+=[mats.index(m)]*len(f); hem.append(h); n+=len(v)
    V,UV,hem=np.concatenate(V),np.concatenate(UV),np.concatenate(hem); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],Fa); u=me.uv_layers.new(name='UVMap'); ix=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',ix); u.data.foreach_set('uv',UV[ix].ravel().astype('f')); me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',[True]*len(Fa))
    for k,dm,val in(('hem','POINT',hem),('deep','POINT',(V[:,2]-Z0<.052)*1.),('face','FACE',np.ones(len(Fa))),('tongue','POINT',np.concatenate([TONGUE.get(i,np.zeros(len(p[1]))) for i,p in enumerate(PARTS)]))): a=me.attributes.new(k,'FLOAT',dm); a.data.foreach_set('value',val.astype('f'))
    return me,mats

def shape(name):
    """The shoe wrapped over in one simple form, for trousers to rest on. Never drawn."""
    if not PARTS: upper_and_sole(); tread()
    b=bmesh.new(); [b.verts.new(p) for p in home(np.concatenate([p[1] for p in PARTS]))]; o=bmesh.ops.convex_hull(b,input=b.verts); bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS'); bmesh.ops.triangulate(b,faces=b.faces)
    for _ in range(4):
        e=[x for x in b.edges if x.calc_length()>.014]
        if not e: break
        bmesh.ops.subdivide_edges(b,edges=e,cuts=1); bmesh.ops.triangulate(b,faces=b.faces)
    bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0015); bmesh.ops.recalc_face_normals(b,faces=b.faces); me=bpy.data.meshes.new(name); b.to_mesh(me); b.free(); return me



def with_far(me, used):   # adds a light version inside the same shoe, for when it's far away. On the foot keeps one and drops the other
    near = bpy.data.objects.new(me.name, me); far = bpy.data.objects.new('far', me.copy()); [bpy.context.scene.collection.objects.link(o) for o in (near, far)]; b = bmesh.new(); b.from_mesh(far.data); bmesh.ops.delete(b, geom=[f for f in b.faces if used[f.material_index] in ('thread', 'metal')], context='FACES'); b.to_mesh(far.data); b.free()
    d = far.modifiers.new('d', 'DECIMATE'); d.ratio = .07; d.use_collapse_triangulate = True; far.data = bpy.data.meshes.new_from_object(far.evaluated_get(bpy.context.evaluated_depsgraph_get())); far.modifiers.clear()
    for o, v in ((near, 0.), (far, 1.)): o.data.attributes.new('far', 'FLOAT', 'FACE').data.foreach_set('value', np.full(len(o.data.polygons), v, 'f'))
    bpy.ops.object.select_all(action='DESELECT'); far.select_set(True); near.select_set(True); bpy.context.view_layer.objects.active = near; bpy.ops.object.join(); bpy.context.scene.collection.objects.unlink(near); return near


def build():
    me, used = mesh('Left trainer'); [me.materials.append(library.link(MATERIALS[m][0], 'materials', [MATERIALS[m][1]])[0]) for m in used]
    offer('The left shoe, on the standard foot. On the foot puts it on someone', with_far(me, used)); offer('The same shoe wrapped over in one simple form, for trousers to rest on. Never drawn', bpy.data.objects.new('Left trainer, simple', shape('Left trainer, simple')))
