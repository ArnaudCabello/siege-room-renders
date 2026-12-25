"""REFERENCE ONLY: the frames it reads are not in this repo (the finished pictures are in tex/). It shows how to do it.
Wall and floor pictures for the model, put together from the square-on crops (room_model.py rect); what the gun, HUD or webcam covered is filled from the same wall."""
import cv2,numpy as np,json
O='work/rect/';T='tex/';import os;os.makedirs(T,exist_ok=True)
I=lambda n:cv2.imread(O+n+'.png');P=200;r=json.load(open('room.json'))['room'];rng=np.random.default_rng(4)
def box(a,x0,x1,z0,z1):
    h=a.shape[0];return slice(max(0,round(h-z1*P)),round(h-z0*P)),slice(round(x0*P),round(x1*P))
def paste(d,db,src,fe=16):   # feathered paste of src picture over box db of d
    ys,xs=db;h=ys.stop-ys.start;xs=slice(xs.start,min(xs.stop,d.shape[1]));w=xs.stop-xs.start;src=cv2.resize(src,(w,h)).astype(float)
    m=np.zeros((h+2*fe,w+2*fe));m[fe:-fe,fe:-fe]=1;m=cv2.erode(m,np.ones((fe,fe)));m=cv2.GaussianBlur(m,(0,0),fe/3)[fe:-fe,fe:-fe]
    m[:, :1]*=1;m=m[...,None];d[ys,xs]=(d[ys,xs]*(1-m)+src*m).astype('uint8')
def tone(a,ref):return np.clip((a.astype(float)-a.mean((0,1)))*(ref.std((0,1))/a.std((0,1)))+ref.mean((0,1)),0,255).astype('uint8')
# south wall, seen from inside: left edge = east. x = xF-u
S=I('S-20273');g=S[box(S,.4,1.35,.55,.95)];paste(S,box(S,.0,.95,.0,.42),I('S-20195')[box(S,.0,.95,.0,.42)]);S[-16:]=(62,66,66)
cv2.imwrite(T+'south.png',S)
# north wall: left = west
N=I('N-20201');s=N[box(N,.02,1.55,.1,.8)][:,::-1];paste(N,box(N,2.3,3.85,.1,.80),s);paste(N,box(N,3.8,5.1,.1,.8),s[:,:260]);paste(N,box(N,4.4,5.28,.6,2.5),N[box(N,1.98,2.8,.6,2.5)][:,::-1],30)
t=N[box(N,1.98,2.8,.75,2.4)];h0=N.shape[0]-round(2.52*P);w0=N.shape[1];tt=np.concatenate([t,t[:,::-1]]*4,1)[-h0-60:-60 if 0 else None][:h0,:w0];paste(N,(slice(0,h0+24),slice(0,w0)),np.concatenate([tt,N[h0:h0+24]],0),20);N[:h0]=tt[:h0];N[-22:]=(72,74,70)
cv2.imwrite(T+'north.png',N)
# plain stone for the east and stub walls
E=I('E-20230');st=N[box(N,1.98,2.8,.7,2.4)];st=np.concatenate([st,st[:,::-1]],1);cv2.imwrite(T+'stone.png',np.concatenate([st,st[::-1]],0))
w=S[box(S,2.85,4.8,.1,1.25)];cv2.imwrite(T+'warmstone.png',np.concatenate([w,w[:,::-1]],1))
ea=I('E-20230');u=lambda y:r['yN']-y
b=ea[box(ea,u(6.49),u(5.41),.40,1.45)];b2=I('E-20199.4')[box(ea,u(6.49),u(5.41),.40,2.0)];b2=tone(b2,b);b2=b2[70:];b2=np.concatenate([b2[:70][::-1],b2],0);out=cv2.resize(b2,(216,320));out[-210:]=cv2.resize(b,(216,210));cv2.imwrite(T+'barricade.png',out)
# west wall planks (soft): the clean strip over the hole, laid again below
W=I('W-20267');p=W[box(W,.0,2.2,2.25,3.35)];pl=np.concatenate([p,p[::-1],p,p[::-1]],0)[:700];g=np.linspace(1,.92,700)[:,None,None];cv2.imwrite(T+'planks.png',(pl*g).astype('uint8'))
# reinforced panels: upper half of the 20312.5 crop is clean, mirrored for the lower half
A=I('W-20312.5');a=A[box(A,2.3,6.85,2.02,2.70)];q=np.concatenate([a,a[::-1],a,a[::-1]],0);q=q*np.array([1.12,1.02,.92]);q=np.clip(q*1.15,0,255).astype('uint8');cv2.imwrite(T+'steel.png',q)
# floors in code, in the frames' colours
def herring(W,H,l=44,wd=15):
    im=np.zeros((H,W,3));yy,xx=np.mgrid[0:H,0:W].astype(float);a=np.pi/4;U=(xx+yy)*np.cos(a)/wd;V=(yy-xx)*np.sin(a)/wd;i=np.floor(U).astype(int);j=np.floor(V).astype(int);n=3
    k=(i-j)%(2*n);hor=k<n;id0=np.where(hor,i-k,i);id1=np.where(hor,j,j-(k*0+ (2*n-1-k)));fu=np.where(hor,(U-id0)/n,U-i);fv=np.where(hor,V-j,(V-id1)/n)
    R=rng.random((997,));t=R[(id0*131+id1*57+hor*11)%997];t2=R[(id0*37+id1*211+hor*5)%997]
    c1,c2,c3=np.array([52,62,112.]),np.array([70,84,140.]),np.array([84,84,104.]);c=c1+(c2-c1)*t[...,None];c=np.where((t2>.8)[...,None],c*.5+c3*.5,c)
    e=np.minimum(np.where(hor,np.minimum(fu,1-fu)*n,np.minimum(fu,1-fu)),np.where(hor,np.minimum(fv,1-fv),np.minimum(fv,1-fv)*n));c*=np.where(e<.07,.55,1)[...,None]
    return np.clip(c*(1+.10*cv2.GaussianBlur(rng.normal(size=(H,W)),(0,0),2)[...,None]*2),0,255)
w,h=round(r['xE']*P),round(r['yN']*P);F=herring(w,h)
for k in range(0,round(2.40*P),24):      # boards run east-west in the southern part
    y=h-k-24;t=rng.uniform(.8,1.12);n=cv2.GaussianBlur(rng.normal(size=(24,w)),(0,0),sigmaX=40,sigmaY=.8);F[y:y+24]=np.array([48,62,92.])*t*(1+.9*n[...,None]);F[y:y+2]*=.55
    x=int(rng.uniform(100,w-50));F[y:y+24,x:x+2]*=.5
x0,x1,y0,y1=[round(v*P) for v in(.32,4.36,1.03,3.85)];yy,xx=np.mgrid[0:y1-y0,0:x1-x0];wv=np.sin(xx*1.05)*np.sin(yy*.9)*.13+.05*cv2.GaussianBlur(rng.normal(size=xx.shape),(0,0),6)*8
rug=np.array([82,112,142.])*(1+wv[...,None]);ed=np.minimum.reduce([xx,yy,xx[:,::-1],yy[::-1]]);rug[ed<9]*=.62;F[h-y1-4:h-y0+5,x0-3:x1+5]*=.55;F[h-y1:h-y0,x0:x1]=rug
cv2.imwrite(T+'floor.png',np.clip(F,0,255).astype('uint8'))
R=I('R-20200.5');cv2.imwrite(T+'wood.png',np.concatenate([I('R-20192.5')[box(R,2.7,3.0,1.55,1.95)]]*1,0))
S0=np.zeros((1500,2300,3),'uint8');x=y=hh=0
for n in('south','north','stone','warmstone','barricade','planks','steel','floor','wood'):
    a=cv2.imread(T+n+'.png');a=cv2.resize(a,None,fx=.6,fy=.6)
    if x+a.shape[1]>2300:x=0;y+=hh+6;hh=0
    a=a[:max(0,1500-y)];S0[y:y+a.shape[0],x:x+a.shape[1]]=a;x+=a.shape[1]+6;hh=max(hh,a.shape[0])
cv2.imwrite('work/tex.jpg',S0)
