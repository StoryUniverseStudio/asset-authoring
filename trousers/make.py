"""Builds the Trousers: a flat pattern of fronts, backs and waistband, sewn together round the standard body and left to hang."""
import bpy, numpy as np
from mathutils import Vector
from clothes.garment import body as standard_body, extras, garment, sewn
from clothes.sew import *
from human.files import offer

NAME = 'Trousers'


def pattern(tree, B):   # the flat pieces and everything drawn on them, in metres
    top=-.615; rise=.222; end=.825   # height of the waist on the body, waist to crotch, waist to hem
    def half(front):   # one leg's front or back, x outwards from the middle of the body, y down from the waist
        wa,hip,ext,knee,hem=(.196,.232,.042,.215,.200) if front else (.212,.250,.100,.235,.215); cr=(hip-ext)/2; lift,lean=(0,0) if front else (.022,.022); K=-.50
        mid=np.r_[line((lean,lift)),curve((lean,lift),(0,-.11),(-ext*.10,-rise*.96),(-ext,-rise))]; mid=mid[1:]
        inner=np.r_[curve((-ext,-rise),(-ext+.02,-rise-.07),(cr-knee/2-.004,K+.12),(cr-knee/2,K)),line((cr-knee/2,K),(cr-hem/2,-end))[1:]]; low=line((cr-hem/2,-end),(cr+hem/2,-end))
        outer=np.r_[line((cr+hem/2,-end),(cr+knee/2,K)),curve((cr+knee/2,K),(cr+knee/2+.006,K+.14),(hip+.004,-.24),(hip,-.15))[1:],curve((hip,-.15),(hip-.002,-.09),(wa+.012,-.04),(wa,0))[1:]]; waist=curve((wa,0),(wa*.7,lift*.2),(wa*.35+lean*.6,lift*.8),(lean,lift)); return mid,inner,low,outer,waist,cr
    def panel(front,side):
        m,i,l,o,w,_=half(front); f='front' if front else 'back'; e=[(f'centre {f}',m,False),(f'inside {side}',i,False),(f'hem {f} {side}',l,False),(f'outside {side}',o,False),(f'waist {f} {side}',w,False)]
        return e if side=='L' else [(n,(c*[-1,1])[::-1],True) for n,c,_ in e[::-1]]
    P={f'{f} {s}':panel(f=='front',s) for f in('front','back') for s in 'LR'}
    BAND=.036
    for f in('front','back'):
        for sd in 'LR':
            L=length(half(f=='front')[4]); P[f'band {f} {sd}']=band((f'waist {f} {sd}',)+((f'band side {sd}',f'band top {f} {sd}',f'band mid {f}') if sd=='L' else (f'band mid {f}',f'band top {f} {sd}',f'band side {sd}')),L,BAND,.985,sd=='L')
    def flip(c,sd): return c if sd=='L' else c*[-1,1]
    ST=[]; PA=[]   # rows of stitching, and pieces laid on top
    for f in('front','back'):
        m,i,l,o,w,cr=half(f=='front')
        for sd in 'LR':
            n=f'{f} {sd}'; ST+=[(n,flip(inset(l,.025),sd)),(n,flip(inset(w,.003),sd))]; L=length(w)
            ST+=[(f'band {n}',line((-L/2+.002,y),(L/2-.002,y))) for y in(.0035,BAND-.0035)]
            if f=='front':
                a,b=np.array([w[0][0]-.042,-.001]),np.array([np.interp(.155,-o[::-1][:,1],o[::-1][:,0])-.002,-.155]); c=curve(a,a+[.004,-.05],b+[-.03,.04],b); cc=along(c,16); ST+=[(n,flip(inset(c,-.0045),sd)),(n,flip(inset(c,-.010),sd))]; PA.append((n,flip(np.r_[cc,inset(c,-.0135,0,1,16)[::-1]],sd)))
            else:
                x0=.5*(w[0][0]+w[-1][0])-.07+.012; y0=-.058; W,H=.135,.15; out=np.array([(x0,y0),(x0+W,y0),(x0+W-.004,y0-H+.02),(x0+W/2,y0-H),(x0+.004,y0-H+.018)]); tl=np.arctan2(-(w[-1][1]-w[0][1]),w[0][0]-w[-1][0]); c0=out.mean(0); rot=np.array([[np.cos(tl),-np.sin(tl)],[np.sin(tl),np.cos(tl)]]); out=c0+(out-c0)@rot.T; PA.append((n,flip(out,sd)))
                cen=out.mean(0); q=cen+(out-cen)*.955; q=q[[0,4,3,2,1]]; ST+=[(n,flip(np.concatenate([along(q[k:k+2],14)[(k>0):] for k in range(4)]),sd)),(n,flip(line(out[0]*.86+out[4]*.14+[.004,0],out[1]*.86+out[2]*.14-[.004,0]),sd))]
            for x in((-.06,.07) if f=='front' else(.0,.085)): x=x*(1 if sd=='L' else -1); PA.append((f'band {n}',np.array([(x-.005,.001),(x+.005,.001),(x+.005,BAND-.001),(x-.005,BAND-.001)])))
    m,*_=half(True); y=lambda v:np.interp(v,-m[:,1],m[:,0]); ST.append(('front L',np.r_[line((.034+y(0),-.002),(.034+y(.11),-.11)),curve((.034+y(.11),-.11),(.034+y(.13),-.14),(.018+y(.15),-.155),(y(.165)+.002,-.165))[1:]])); 
    J=ST[-1][1]; fl_=np.array([(y(v)+.0015,v) for v in np.linspace(-.166,-.002,16)]); jj=along(J,24)+[.004,0]; jj[-1]=fl_[0]+[.001,-.001]; PA.append(('front L',np.r_[jj,fl_])); PB=[('band front L',np.array([-.105+.032+.0085*np.cos(a),BAND/2+.0085*np.sin(a)]) ) for a in np.linspace(0,2*np.pi,21)[:-1]]; BT=[('band front L',np.array([q_ for _,q_ in PB]))]
    def leg(z): s=B[(np.abs(B[:,2]-z)<.012)&(B[:,0]>.004)]; return s[:,0].mean(),s[:,1].mean(),np.ptp(s[:,0])/2,np.ptp(s[:,1])/2
    zs=np.linspace(-1.42,-.84,24); LG=np.array([leg(z) for z in zs]); hz=np.linspace(-.84,-.55,14); HP=np.array([(0,(s[:,1].min()+s[:,1].max())/2,s[:,0].max(),np.ptp(s[:,1])/2) for z in hz for s in [B[(np.abs(B[:,2]-z)<.012)&(np.abs(B[:,0])<.2)]]])
    def place(n,p):
        if n.startswith('band'):
            _,f,side=n.split(); w=half(f=='front')[4]; w=w if side=='R' else w; L=length(w); ww=flip(w,side); ww=ww[np.argsort(ww[:,0])]; q=along(ww,60); k=(p[:,0]/(1-.015*p[:,1]/BAND)/L+.5)*59; e=np.c_[np.interp(k,np.arange(60),q[:,0]),np.interp(k,np.arange(60),q[:,1])]; W_=place(f'{f} {side}',e); W_[:,2]+=p[:,1]; W_[:,0]*=1-.1*p[:,1]/BAND; return W_
        f,side=n.split(); s=1 if side=='L' else -1; *_,cr=half(f=='front'); x=p[:,0]*s; z=top+p[:,1]; fw=-1 if f=='front' else 1; m,i,l,o,w,_=half(f=='front'); oo=np.interp(-p[:,1],-o[::-1][:,1],o[::-1][:,0]); inn=np.r_[m,i]; ii=np.interp(-p[:,1],-inn[:,1],inn[:,0])
        u=np.clip((x-ii)/np.maximum(oo-ii,1e-4),0,1); c=np.stack([np.interp(z,zs,LG[:,k]) for k in range(4)],1); th=(u-.5)*np.pi; A=np.c_[c[:,0]+(c[:,2]+.015)*np.sin(th),c[:,1]+fw*(c[:,3]+.015)*np.cos(th)]
        h=np.stack([np.interp(z,hz,HP[:,k]) for k in range(4)],1); t2=u*np.pi/2; C=np.c_[(h[:,2]+.012)*np.sin(t2),h[:,1]+fw*(h[:,3]+.012)*np.cos(t2)]; k=np.clip((-p[:,1]-rise*.72)/(rise*.28),0,1)[:,None]; q=C*(1-k)+A*k; return np.c_[q[:,0]*s,q[:,1],z]
    return dict(pieces=P, place=place, stitching=ST, patches=PA, buttons=BT)


def build():
    tree, B = standard_body(); b = sewn(pattern(tree, B), tree, (150, 200, 0.00012))
    offer('The Trousers, sewn and hanging on the standard body. Wear, in Clothes fit, puts it on someone', garment(NAME, b, chest=False))
    for _, o in extras(NAME, b): offer('What is drawn on the flat pattern, for Clothes fit to lay on the Trousers', o)
