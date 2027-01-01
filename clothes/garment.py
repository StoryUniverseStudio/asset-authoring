"""Turns a flat pattern into a garment on the standard body, and makes the stitching and patches that go with it."""
import bpy,numpy as np
import library
from human import nodes, skeleton
from .sew import *
SKIN=skeleton.SKIN

def body():   # the standard body, in metres from between the eyes, and the smoother form that cloth goes over
    k=lambda kind:library.link('human-body/Human body',kind,['Human body'])[0]; o=bpy.data.objects.new('fit',k('objects').data); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('b','NODES'); m.node_group=k('node_groups'); nodes.set_in(m,Fitting_mesh=True); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    R=np.empty(len(e.vertices)*3,'f'); e.attributes['rest'].data.foreach_get('vector',R); R=R.reshape(-1,3)/1000; F=[tuple(p.vertices) for p in e.polygons if len(p.vertices)==4 and max(p.vertices)<SKIN]; bpy.data.objects.remove(o); [bpy.data.libraries.remove(l) for l in list(bpy.data.libraries)]; return soft(R,F)

def sewn(pattern,tree,falls):   # the pieces sewn together round the body, pulled in, then left to hang. falls: rounds, and how far it falls in each
    P,place,lines=pattern['pieces'],pattern['place'],{k:pattern.get(k,[]) for k in('stitching','patches','buttons')}; p,tri,fl,wh,se=sew(P,.02,place); E,L=edges_of(tri,fl); q,_=settle(p,E,L,tree,falls[0],fall=0,gap=.004,bend=.1); q,st=settle(q,E,L,tree,falls[1],fall=falls[2],gap=.003,bend=.01,inner=12); print('stretch',np.percentile(st,[1,50,99]).round(3)); tri,fl=outward(q,tri,fl,wh,tree); b=dict(p=q,tri=tri,flat=fl,which=np.array(wh),**{'s_'+k:np.array(v) for k,v in se.items()})
    for a,k in(('l','stitching'),('p','patches'),('b','buttons')): b[a+'p'],b[a+'n'],b[a+'q']=pack(lines[k]) if lines[k] else (np.array(['']),np.array([0]),np.zeros((0,2)))
    return b

def garment(n,b,chest=False):   # chest: it has sleeves, and folds at the armpits
    m=bpy.data.meshes.new(n); m.from_pydata(b['p'].tolist(),[],[tuple(map(int,x)) for x in b['tri']]); [setattr(p,'use_smooth',True) for p in m.polygons]; a=m.attributes.new('held','FLOAT','POINT'); k=np.zeros(len(b['p']),'f'); [k.__setitem__(b[x],1.) for x in b if x.startswith('s_waist')]; a.data.foreach_set('value',k); p=b['p']; slv=np.zeros(len(p)); bod=np.zeros(len(p))
    for x,y in zip(b['tri'],b['which']): (slv if y.startswith('sleeve') else bod)[x]=1
    s=np.sign(p[:,:1]); A=np.array([.168,.095,-.205]); X_=np.array([.177,-.02,-.245]); X_/=np.linalg.norm(X_); side=np.c_[s,np.ones((len(p),2))]; along=((p*side-A)@X_)[:,None]; lo=along*X_*side; up=np.zeros_like(p); up[:,2]=p[:,2]-p[:,2].max(); f=(slv/np.maximum(slv+bod,1))[:,None]; lg=lo*f+up*(1-f)
    for nm,kind,val,key in (('longer','FLOAT_VECTOR',lg,'vector'),('round','FLOAT',(.05*f+(.13 if chest else .07)*(1-f))[:,0],'value'),('sleeve','FLOAT',f[:,0],'value')): a=m.attributes.new(nm,kind,'POINT'); a.data.foreach_set(key,np.asarray(val,'f').ravel())
    at=layout(b['which']); uv=m.uv_layers.new(name='UVMap'); fl=b['flat']+np.array([at[x] for x in b['which']])[:,None]; uv.data.foreach_set('uv',fl.ravel().astype('f'))
    db=m.attributes.new('double','FLOAT','POINT'); k=np.zeros(len(p),'f'); [k.__setitem__(x,1.) for x,y in zip(b['tri'],b['which']) if str(y).startswith(('rib','band'))]; k[[i for x in b if x.startswith(('s_neck','s_waist')) for i in b[x]]]=.5; db.data.foreach_set('value',k)
    co=m.attributes.new('collar','FLOAT','POINT'); k=np.zeros(len(p),'f'); [k.__setitem__(x,1.) for x,y in zip(b['tri'],b['which']) if str(y).startswith('rib')]; co.data.foreach_set('value',k)
    # the armpit, where cloth goes along with the folding skin
    pi=m.attributes.new('pit','FLOAT','POINT'); d_=np.linalg.norm((np.c_[np.abs(p[:,0]),p[:,1:]]-[.17,.105,-.35])/[1.,1.,1.1],axis=1); x_=np.clip((.095-d_)/.06,0,1); pi.data.foreach_set('value',(x_*x_*(3-2*x_)*(1. if chest else 0.)).astype('f'))
    sa=m.attributes.new('seam','FLOAT','POINT'); k=np.zeros(len(p),'f'); [k.__setitem__(b[x],1.) for x in b if x.startswith('s_') and not x[2:].startswith(('hem','cuff','rib top','band top'))]; sa.data.foreach_set('value',k)
    fc=m.attributes.new('face','FLOAT','FACE'); fc.data.foreach_set('value',np.ones(len(m.polygons),'f')); hd=m.attributes['held']; k=np.zeros(len(p),'f'); k[[i for x in b if x.startswith(('s_waist','s_band'))  for i in b[x]]]=1; hd.data.foreach_set('value',k)
    o=bpy.data.objects.new(n,m); return o
def extras(n,b):
    at=layout(b['which']); out=[]
    for a,stitch in(('l',True),('p',False),('b',False)):
        v,e,f,k=[],[],[],0
        for nm,c in zip(b[a+'p'],b[a+'n']):
            if not c: continue
            q=b[a+'q'][k:k+c]; k+=c
            if stitch: q=along(q,max(int(length(q)/.004),2)); z=len(v); v+=[(x+at[nm][0],y+at[nm][1],0.) for x,y in q]; e+=[(z+i,z+i+1) for i in range(len(q)-1)]
            else:
                big=np.ptp(q,0).min()>.05; h=.006 if big else .003; q=np.r_[q,q[:1]]; P_,tr,_=piece([(str(i),q[i:i+2],False) for i in range(len(q)-1)],h,{str(i):max(round(length(q[i:i+2])/h),1)+1 for i in range(len(q)-1)}); ar=np.cross(P_[tr[:,1]]-P_[tr[:,0]],P_[tr[:,2]]-P_[tr[:,0]]); tr=np.where(ar[:,None]<0,tr[:,::-1],tr); z=len(v); v+=[(x+at[nm][0],y+at[nm][1],0.) for x,y in P_]; f+=[tuple(int(i)+z for i in x) for x in tr]
        if not v: continue
        m=bpy.data.meshes.new(n+(', stitching' if stitch else ', patches' if a=='p' else ', buttons')); m.from_pydata(v,e,f)
        if not stitch: uv=m.uv_layers.new(name='UVMap'); [uv.data[l.index].uv.__setitem__(slice(0,2),v[l.vertex_index][:2]) for l in m.loops]
        if stitch:   # stitching that holds a patch down lies on the patch
            def inside(nm,x,y):
                k=0
                for pn_,c in zip(b['pp'],b['pn']):
                    Q=b['pq'][k:k+c]; k+=c
                    if pn_!=nm or c<3: continue
                    X0,Y0=Q.T; X1,Y1=np.roll(Q,-1,0).T; c_=(Y0>y)!=(Y1>y); xs=X0+(y-Y0)*(X1-X0)/np.where(Y1==Y0,1e-9,Y1-Y0)
                    if (c_&(x<xs)).sum()%2: return 1.
                return 0.
            own=sorted(at.items(),key=lambda z:z[1][0]); ov=m.attributes.new('over','FLOAT','POINT')
            ov.data.foreach_set('value',np.array([inside(*(lambda nm:(nm,x-at[nm][0],y))(min(own,key=lambda z:abs(z[1][0]-x))[0])) for x,y,_ in v],'f'))
        out.append((a,bpy.data.objects.new(m.name,m)))
    return out
