"""Draws the carving: a repeating western scroll pattern of vines that wind through a grid of circles, with curling leaves.

It takes about 5 minutes:
    MAPS=../../leather-tooled/maps blender -b --factory-startup --python-exit-code 1 -P draw_pattern.py

It writes scroll_Height.png in each maps folder: 16-bit, where 0 is the background and 1 is the highest part. Change the seed, 11, for a different pattern.
"""
import numpy as np, bpy, os, time
N=8192; K=4; rng=np.random.default_rng(11); R=.5/K   # circles a side; the tile is 1 x 1
H=np.zeros((N,N),'f'); M=np.zeros((N,N),'f')   # height, and how much is covered
def stroke(P,W,prof,lobes=0,skew=0,veins=0,top=.8,vine=False):   # P: spine, W: half widths. Draws over whatever is there
    P=np.asarray(P); P=P+.017*np.stack([np.sin(2*np.pi*(P[:,1]*2+.13))+.6*np.sin(2*np.pi*(P[:,0]+P[:,1]*3)),np.sin(2*np.pi*(P[:,0]*2+.37))+.6*np.sin(2*np.pi*(P[:,1]-P[:,0]*3+.2))],1); n=len(P); pad=W.max()*1.5+.004; lo=np.floor((P.min(0)-pad)*N).astype(int); hi=np.ceil((P.max(0)+pad)*N).astype(int); X,Y=np.meshgrid((np.arange(lo[0],hi[0])+.5)/N,(np.arange(lo[1],hi[1])+.5)/N); best=np.full(X.shape,9.,'f'); T=np.zeros_like(best); S=np.zeros_like(best)
    for i in range(n-1):
        a,b=P[i],P[i+1]; d=b-a; L=d@d+1e-14; f=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/L,0,1); ex,ey=X-a[0]-f*d[0],Y-a[1]-f*d[1]; q=np.hypot(ex,ey); m=q<best; best[m]=q[m]; T[m]=((i+f)/(n-1))[m]; S[m]=np.sign(d[0]*ey-d[1]*ex)[m]
    w=np.interp(T,np.linspace(0,1,n),W); 
    if lobes: w=w*(1-.30*(1-np.abs(np.sin(np.pi*(T*lobes+.0)))**.55)*(S*skew>=0)*np.clip(T*6,0,1)*np.clip((1-T)*4,0,1))
    e=w-best; inn=e>0; cut=.0024; px=1.2/N; u=np.clip(best/np.maximum(w,1e-6),0,1)
    if vine: z=.45+.45*np.sqrt(np.clip(1-u*u,0,1))
    else:
        z=top*(.35+.65*np.clip(e/.0060,0,1)**.7); z-=.30*np.exp(-(best/.0013)**2)*np.clip(T*5,0,1)*np.clip((.93-T)*5,0,1)   # bevelled in from the edge, with a line down the middle
        if veins: z-=.13*np.exp(-((((T*veins-u*.55)%1)-.5)/.13)**2)*np.clip(u*3-.35,0,1)*np.clip((1-u)*5,0,1)
        z*=.80+.20*np.clip(T*3,0,1)
    z=np.where(e<cut*.45,z*np.clip(e/(cut*.45),0,1)**.6,z)
    iy,ix=np.arange(lo[1],hi[1])%N,np.arange(lo[0],hi[0])%N; g=np.ix_(iy,ix); h=H[g]; c=M[g]; near=(e>-cut)&~inn; h=np.where(near,h*np.clip(-e/cut,0,1)*.9,h); H[g]=np.where(inn,z,h); M[g]=np.maximum(c,inn)
def leaf(p,ang,L,bend,W,lobes=4,skew=1,n=34):   # curls more and more towards its tip
    t=np.linspace(0,1,n); a=ang+bend*t**1.7; st=np.stack([np.cos(a),np.sin(a)],1)*L/(n-1); P=np.asarray(p)+np.cumsum(st,0)-st; w=W*np.sin(np.pi*np.clip(t,.0,1)**.62)**.8*(1-.25*t)+W*.05; stroke(P,w,None,lobes,skew,lobes*2)
t0=time.time(); jobs=[]
for j in range(K):
    for i in range(K):
        c=np.array([(2*i+1)*R,(2*j+1)*R]); s=1 if (i+j)%2 else -1; jobs.append((c,s,rng.uniform(-.12,.12),rng.integers(0,4)))
arc=lambda c,a,r=1.: c+R*r*np.array([np.cos(a),np.sin(a)])
for c,s,d,k in jobs:   # slender leaves that leave each circle and fill the gaps between them
    for q in range(4):
        a=q*np.pi/2+s*.10; leaf(arc(c,a,.99),a+s*np.pi/2-s*.18,R*1.12,-s*(1.35+d),R*.24,5,s)
        a=q*np.pi/2+s*.62; leaf(arc(c,a,.99),a+s*np.pi/2-s*.75,R*.66,s*1.9,R*.17,3,-s)
for c,s,d,k in jobs:
    t=np.linspace(0,1,260); th=k*np.pi/2+s*t*1.72*2*np.pi; r=R*(.97-.66*np.clip((t-.12)/.88,0,1)**.95); P=c+np.stack([np.cos(th),np.sin(th)],1)*r[:,None]; tan=lambda g:np.arctan2(*(P[min(g+1,259)]-P[max(g-1,0)])[::-1]); inn=s*1.
    # the end of the vine opens into one big curled leaf, wrapped by smaller ones
    g=259; b=tan(g)
    leaf(P[g],b+inn*.95,R*.60,-inn*1.3,R*.17,4,inn); leaf(P[g-22],tan(g-22)+inn*.75,R*.62,inn*1.5,R*.16,4,-inn); leaf(P[g],b+inn*.10,R*1.25,inn*4.1,R*.235,6,-inn,48)
    for f,z in ((.10,.80),(.20,.80),(.30,.80),(.40,.78),(.50,.74),(.595,.68),(.685,.60),(.77,.50),(.85,.40)): g=int(f*259); leaf(P[g],tan(g)+inn*.42,R*z,inn*1.75+rng.uniform(-.15,.2),R*z*.35,4,-inn)
    for f in (.42,.54,.65,.75,.84): g=int(f*259); leaf(P[g],tan(g)-inn*.42,R*.44,-inn*1.5,R*.13,3,inn)
    stroke(P,R*np.interp(t,[0,.02,.5,1],[.012,.050,.050,.038]),None,vine=True)
    for f in (.25,.55,.80): g=int(f*259); y=np.linspace(0,1,8); e=np.array([np.cos(tan(g)+np.pi/2),np.sin(tan(g)+np.pi/2)]); stroke(P[g]+e*(y[:,None]-.5)*R*.105,np.full(8,R*.022),None,vine=True)   # little bands round the vine
# the background is stamped down with fine dots
g=N/ (K*2) ; cell=.0042; q=int(1/cell); X,Y=np.meshgrid((np.arange(N)+.5)/N*q,(np.arange(N)+.5)/N*q); fx,fy=X%1-.5,Y%1-.5; j=(np.floor(X).astype(int)*7349+np.floor(Y).astype(int)*9151)%997/997; dots=np.exp(-((fx+.22*(j-.5))**2+(fy+.22*((j*7)%1-.5))**2)/.05); H=np.where(M>0,.22+.78*H,.10*dots*np.clip(1-M,0,1)); print('DRAWN',round(time.time()-t0,1),'s, covered',round(float(M.mean()),2))
def save(H,n,path):   # smaller sizes are averages of the big one
    f=len(H)//n; small=H.reshape(n,f,n,f).mean((1,3)); im=bpy.data.images.new('h',n,n,float_buffer=True,is_data=True); px=np.ones((n,n,4),'f'); px[...,:3]=small[...,None]; im.pixels.foreach_set(px.ravel()); s=bpy.context.scene; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='BW'; s.render.image_settings.color_depth='16'; s.view_settings.view_transform='Raw'; im.save_render(path,scene=s); bpy.data.images.remove(im); print('SAVED',path)
MAPS=os.environ['MAPS']
for size in (8,4,1): save(H,size*1024,os.path.join(MAPS,f'{size}K','scroll_Height.png'))
