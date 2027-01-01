"""Builds the T-shirt: a flat pattern of front, back, sleeves and neck rib, sewn together round the standard body and left to hang."""
import bpy, numpy as np
from mathutils import Vector
from clothes.garment import body as standard_body, extras, garment, sewn
from clothes.sew import *
from human.files import offer

NAME = 'T-shirt'


def pattern(tree, B):   # the flat pieces and everything drawn on them, in metres
    W,LEN=.235,.60; hps=.088; tip,drop=.196,.042; AH=.205   # half the chest, length, neck, shoulder, armhole
    def body(depth):   # half outline, x right, y down the body from the high shoulder point
        neck=curve((0,-depth),(hps*.62,-depth),(hps*.98,-depth*.42),(hps,0)); sh=line((hps,0),(tip,-drop)); arm=curve((tip,-drop),(tip-.022,-drop-AH*.45),(tip-.018,-drop-AH*.93),(W,-drop-AH)); side=line((W,-drop-AH),(W-.002,-LEN)); hem=line((W-.002,-LEN),(0,-LEN)); return neck,sh,arm,side,hem
    mir=lambda c:(c*[-1,1])[::-1]
    def panel(depth,s):
        n,sh,a,si,h=body(depth); whole=np.r_[mir(n),n[1:]]; low=np.r_[h,mir(h)[1:]]
        return [(f'neck {s}',whole,False),('shoulder R',sh,False),(f'armhole {s} R',a,False),('side R',si,False),(f'hem {s}',low,False),('side L',mir(si),True),(f'armhole {s} L',mir(a),True),('shoulder L',mir(sh),True)]
    arm=[length(body(x)[2]) for x in(.085,.022)]
    SW,SL=.185,.215
    def cap(hc,s): return curve((0,0),(SW*.42,0),(SW*.50,-hc),(s*0+SW,-hc))
    lo,hi=.03,.2
    for _ in range(40):
        m=(lo+hi)/2; lo,hi=(m,hi) if length(cap(m,1))<np.mean(arm) else (lo,m)
    CH=m
    def sleeve(side):
        c=cap(CH,1); under=line((SW,-CH),(SW*.93,-SL)); hem=line((SW*.93,-SL),(-SW*.93,-SL)); f,b=('back','front') if side=='R' else ('front','back')   # seen from outside
        return [(f'armhole {f} {side}',c,False),(f'under {side}',under,False),(f'cuff {side}',hem,False),(f'under {side}',mir(under),True),(f'armhole {b} {side}',mir(c),True)]
    P={'front':panel(.085,'front'),'back':panel(.022,'back'),'sleeve R':sleeve('R'),'sleeve L':sleeve('L')}
    top=lambda x:max((h[0].z for y in np.linspace(.02,.16,15) for h in [tree.ray_cast(Vector((x,y,.0)) if x>.07 else Vector((x,y,-.05)),Vector((0,0,-1)))] if h[0]),default=0); RIB=.018; nk={x:np.r_[mir(body(d_)[0]),body(d_)[0][1:]] for x,d_ in(('front',.085),('back',.022))}
    for x in nk: P[f'rib {x}']=band((f'neck {x}','rib R',f'rib top {x}','rib L'),length(nk[x]),RIB,.84)
    # stitching, on the flat pieces: two rows at each hem, one below the collar
    ST=[]
    for x,d_ in(('front',.085),('back',.022)):
        n_,sh,a_,si,he=body(d_); low=np.r_[he,mir(he)[1:]]; ST+=[(x,inset(low,-k)) for k in(.019,.0235)]+[(x,inset(nk[x],-.004))]
    for sd in 'RL':
        cu=line((SW*.93,-SL),(-SW*.93,-SL)); ST+=[(f'sleeve {sd}',inset(cu,-k)) for k in(.017,.0215)]
    Z0=max(top(hps),top(tip*.9)+drop*.9)+.012; a=np.array([.168,.095,-.205]); b=np.array([.345,.075,-.45]); ax=(b-a)/np.linalg.norm(b-a)
    def place(n,p):
        if n in('front','back'): s=-1 if n=='front' else 1; x=p[:,0]; return np.c_[x*.86,.075+s*(.17*np.sqrt(np.clip(1-(x/.262)**2,0,1))+.01),Z0+p[:,1]]
        if n.startswith('rib'):
            f=n[4:]; L=length(nk[f]); q=np.array([np.array([np.interp((u/(1-.16*v/RIB)/L+.5)*79,np.arange(80),along(nk[f],80)[:,k]) for k in(0,1)]) for u,v in p]); w=place(f,q); w[:,0]*=1-.1*p[:,1]/RIB; w[:,2]+=p[:,1]*.7; return w
        s=1 if n.endswith('R') else -1; A,X=a*[s,1,1],ax*[s,1,1]; side=np.array([0,1,0.])*(1 if s>0 else 1); up=np.cross(X,side); up/=np.linalg.norm(up); up*=np.sign(up[2]); th=p[:,0]/SW*np.pi*(1 if s>0 else -1); r=.075
        return A+np.outer(-p[:,1]-.03,X)+r*(np.outer(np.cos(th),up)+np.outer(np.sin(th),side))
    return dict(pieces=P, place=place, stitching=ST)


def build():
    tree, B = standard_body(); b = sewn(pattern(tree, B), tree, (120, 250, 0.00025))
    offer('The T-shirt, sewn and hanging on the standard body. Wear, in Clothes fit, puts it on someone', garment(NAME, b, chest=True))
    for _, o in extras(NAME, b): offer('What is drawn on the flat pattern, for Clothes fit to lay on the T-shirt', o)
