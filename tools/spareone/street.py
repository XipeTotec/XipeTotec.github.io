"""The ink that is not people or walls: road, sky, lamplight, the frame of the page, worn plates for the windows, and the stencil face.
Run: python3 street.py   writes img/ink/*.webp and img/ink/stencil.woff"""
import os,sys
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt
O='../../img/ink/';F=np.float32;INK=np.array((12,12,14.));AMB=np.array((232,154,62.))
def nz(seed,h,w,sx,sy=None,wrap=True):
    sy=sy or sx;a=np.random.default_rng(seed).normal(0,1,(h,w)).astype(F);p=int(4*max(sx,sy))+2;p=min(p,min(h,w));a=np.pad(a,p,mode='wrap' if wrap else 'reflect');a=cv2.GaussianBlur(a,(0,0),sigmaX=sx,sigmaY=sy)[p:-p,p:-p];return a/a.std()
sat=lambda v,w:np.clip(v/w+.5,0,1)
def hatch(cov,per,ang,seed=1):
    h,w=cov.shape;Y,X=np.mgrid[:h,:w].astype(F);t=np.abs(((X*np.cos(ang)+Y*np.sin(ang))/per+nz(seed,h,w,18)*.22)%1-.5)*2;return sat(cov*.95+nz(seed+1,h,w,1,4)*.12-t,.25)*(cov>.05)
def save(c,al,n,q=84):
    Image.fromarray(np.dstack([np.clip(c,0,255),np.clip(al,0,1)*255]).astype('u1')).save(O+n+'.webp',quality=q,method=6,alpha_quality=92);print(n,os.path.getsize(O+n+'.webp')//1024,'KB')
def road():
    N=1024;M=N/5;Y,X=np.mgrid[:N,:N].astype(F);wx,wy=nz(1,N,N,9)*2.6,nz(2,N,N,9)*2.6;w=1.25*M;u,v=(X+wx)/w,(Y+wy)/w;i=(np.floor(u).astype(int)%4)*5+np.floor(v).astype(int)%4;fu,fv=(u%1)*w,(v%1)*w;e=np.minimum(np.minimum(fu,w-fu),np.minimum(fv,w-fv));r=np.random.default_rng(3).random(40)
    c=np.array((88,101,100.))*(.86+.26*r[i])[...,None];b=nz(5,N,N,46);st=sat(b+nz(6,N,N,12)*.35-.75,.1);c=c*(1-.24*st)[...,None];c=c+(sat(-b-.9,.08)*8)[...,None]
    n=np.abs(nz(7,N,N,38)+nz(8,N,N,10)*.35);ck=sat(.03-n*(1+.4*np.clip(-nz(9,N,N,90),0,2)),.03)*(nz(9,N,N,90)>.3)
    # every slab is dark along two sides, where it has sunk
    s=np.clip(1-np.minimum(fu,w-fv)/46,0,1)*(.5+.9*r[(i*7)%40]);k=np.maximum(hatch(np.clip(s,0,.9),9,.8),hatch(np.clip((b-1.)*.7,0,.7),9,.8,3))
    lw=np.clip(3.1+nz(11,N,N,40)*1.6,.8,8);k=np.maximum(k,sat(lw-e,1.4));k=np.maximum(k,ck);k=np.maximum(k,sat(nz(12,N,N,2.)+nz(13,N,N,60)*.4-2.75,.15))
    # standing water, with the lamp in it
    p=nz(21,N,N,70)+nz(22,N,N,14)*.12;wet=sat(p-1.15,.03);c=c*(1-wet[...,None])+np.array((36,48,54.))*wet[...,None];k=k*(1-wet);rim=sat(3-np.abs(edt(wet>.5)-2),1.4)*wet;k=np.maximum(k,rim);rp=sat(np.sin(Y*.11+nz(23,N,N,30)*2.4)-.8,.1)*sat(p-1.5,.03);c=c*(1-rp[...,None]*.6)+np.array((150,160,150.))*rp[...,None]*.6
    R=np.random.default_rng(8)
    for _ in range(20):
        x,y,a=*R.random(2)*N,R.random()*3.14;P=(X-x)*np.cos(a)+(Y-y)*np.sin(a);Q=-(X-x)*np.sin(a)+(Y-y)*np.cos(a);o=(np.abs(P)<8)&(np.abs(Q)<3.4);t=(np.abs(P)<6.6)&(np.abs(Q)<2);k[o]=1;k[t]=0;c[t]=np.where((P[t]<-2)[:,None],(150,104,56),(196,188,164))
    for _ in range(3):
        x,y,a=*R.random(2)*N,R.random()*3.14;P=(X-x)*np.cos(a)+(Y-y)*np.sin(a);Q=-(X-x)*np.sin(a)+(Y-y)*np.cos(a);h=(np.abs(P)<34+wx*2)&(np.abs(Q)<24+wy*2);e2=edt(h);k[h]=0;c[h]=(150,146,124);k[h&(e2<2.4)]=1;ln=h&(np.abs(P)<24)&((Q%8)<2)&(Q<14);k[ln]=.8
    c=c*(1-.97*k[...,None])+INK*.97*k[...,None];c*=(1+nz(30,N,N,.8)*.035)[...,None];Image.fromarray(np.clip(c,0,255).astype('u1')).save(O+'floor0.webp',quality=82,method=6);print('floor0',os.path.getsize(O+'floor0.webp')//1024,'KB')
def sky():
    w,h=2080,600;c=np.zeros((h,w,3))+INK;al=np.zeros((h,w));Y,X=np.mgrid[:h,:w].astype(F);wx,wy=nz(41,h,w,8)*1.3,nz(42,h,w,8)*1.3;r=np.random.default_rng(12)
    mx,my,mr=1168,300,74;d=np.hypot(X+wx*.35-mx,Y+wy*.35-my);m=sat(mr-d,2.);mc=np.zeros((h,w,3))+np.array((176,184,160.));mc*=(1-.42*sat(np.hypot(X-mx-37,Y-my+24)-mr*1.02,3))[...,None];k=hatch(np.clip((np.hypot(X-mx-37,Y-my+24)-mr*.86)/43,0,.8),9,.8)
    for a,b,q in((-26,-20,15),(-6,22,10),(24,-10,8),(-40,16,7),(8,-42,9),(-14,2,5),(34,26,6)):e=np.hypot(X+wx-mx-a,Y+wy-my-b);mc=np.where((e<q)[...,None],mc*.78,mc);k=np.maximum(k,sat(2.2-np.abs(e-q),1.4)*((X-mx-a)*.7+(Y-my-b)*-.6<q*.4));k=np.maximum(k,hatch(np.clip(1-e/q,0,.7)*(X-mx-a<0),7,.8))
    k=np.maximum(k,sat(4.5-np.abs(d-mr),1.6));mc=mc*(1-k[...,None])+INK*k[...,None];mm=np.maximum(m,sat(mr+4-d,2));c=np.where(mm[...,None]>.4,mc,c);al=np.maximum(al,mm)
    for L,(col,lo,hi,n) in enumerate((((54,70,72),170,330,26),((30,38,42),90,230,30))):
        x=-20
        while x<w:
            bw=int(r.integers(54,130));H=int(r.integers(lo,hi)*(1.25 if abs(x-1168)>330 else .82));y=h-H;b=(X+wx>=x)&(X+wx<x+bw)&(Y+wy>=y);kind=r.integers(5)
            if kind==0:b|=(X+wx>=x+bw*.25)&(X+wx<x+bw*.75)&(Y+wy>=y-26)
            if kind==1:b|=(np.abs(X+wx-x-bw*.5)<9-(y-Y)*.02)&(Y>=y-96)&(Y<=y+2)
            if kind==2:b|=(np.abs(X-x-bw*.3)<2.2)&(Y>=y-54)&(Y<=y+2);b|=(np.abs(X-x-bw*.3)<14)&(np.abs(Y-y+40)<1.8)
            e=edt(b);cc=np.zeros((h,w,3))+np.array(col,float);s=np.clip((X-x)/bw*1.3-.45,0,.95)*b;kk=hatch(s,8,.8,60+L);kk=np.maximum(kk,sat(.9-(1-(X-x)/bw)*3.2,.1)*0);kk=np.maximum(kk,b*sat((3.6 if L else 2.6)-e,1.4))
            for yy in range(int(y)+16,h-8,19):
                for xx in range(int(x)+10,int(x)+bw-12,15):
                    q=(np.abs(X+wx-xx-3)<3.2)&(np.abs(Y+wy-yy-5)<5)
                    y0,y1,x0,x1=max(0,yy-4),yy+16,max(0,xx-6),xx+14
                    if r.random()<.075:cc[y0:y1,x0:x1][q[y0:y1,x0:x1]]=(214,146,66);kk[y0:y1,x0:x1][q[y0:y1,x0:x1]]=0
                    elif r.random()<.7:kk[y0:y1,x0:x1][q[y0:y1,x0:x1]]=.85
            cc=cc*(1-kk[...,None])+INK*kk[...,None];c=np.where(b[...,None],cc,c);al=np.maximum(al,b);x+=bw+int(r.integers(-14,10))
    save(c,cv2.GaussianBlur(al.astype(F),(0,0),.7),'far0')
ACC=[(232,154,62),(150,196,92),(232,154,62),(112,204,116),(214,62,42),(232,154,62),(208,54,38)]
def ground(pl):
    """the six other roads, five metres of each, meeting itself at every side"""
    from scipy.spatial import cKDTree
    N=1024;M=N/5;Y,X=np.mgrid[:N,:N].astype(F);sd=700+pl*40;n=lambda i,a,b=None:nz(sd+i,N,N,a,b);wx,wy=n(1,8)*2.2,n(2,8)*2.2;R=np.random.default_rng(sd);b=n(5,46);k=np.zeros((N,N));tone=np.ones((N,N))
    def cells(num,jit=.42):
        g=int(num**.5);P=np.stack(np.meshgrid(np.arange(g),np.arange(g)),-1).reshape(-1,2)+.5+R.uniform(-jit,jit,(g*g,2));P=P*N/g;Q=np.concatenate([P+(a*N,c*N) for a in(-1,0,1) for c in(-1,0,1)]);T=cKDTree(Q);d,i=T.query(np.stack([(X+wx).ravel(),(Y+wy).ravel()],1),k=2);A,B=Q[i[:,0]],Q[i[:,1]];e=((d[:,1]**2-d[:,0]**2)/(2*np.linalg.norm(A-B,axis=1)+1e-6)).reshape(N,N);v=(np.stack([X.ravel(),Y.ravel()],1)-A).reshape(N,N,2);return e,(i[:,0]%len(P)).reshape(N,N),v
    lw=np.clip(2.8+n(11,40)*1.5,.8,8)
    if pl==1:
        e,i,v=cells(64);r=R.random(200)[i];cx=R.random(200)[i];st=r<.5;c=np.where(st[...,None],np.array((104,114,106.))*(.84+.3*cx)[...,None],np.array((66,62,48.)));o=edt(st);k=np.where(st,np.maximum(sat(lw-np.minimum(e,o),1.4),hatch(np.clip(1-np.minimum(e,o)/34,0,1)*np.clip((v[...,1]-v[...,0])/40,0,.95),9,.8,sd)),0);out=edt(~st);k=np.maximum(k,(~st)*sat(5.5+n(12,14)*2-out,1.4));k=np.maximum(k,(~st)*hatch(np.clip(b*.5+n(13,16)*.25,0,.85),9,.8,sd+3));
        for _ in range(260):
            x,y=R.random(2)*N
            if st[int(y),int(x)]:continue
            for q in(-1,0,1):
                L=R.uniform(9,20);t=np.linspace(0,1,12);X_=(x+q*3+q*7*t*t).astype(int)%N;Y_=(y-L*t).astype(int)%N;k[Y_,X_]=1;k[Y_,(X_+1)%N]=1
    if pl==2:
        e,i,v=cells(49);r=R.random(200)[i];c=np.array((176,160,130.))*(.86+.2*r)[...,None];e2,i2,_=cells(400);lp=np.clip(3.6+n(12,40)*1.6,1,9);k=np.maximum(sat(lp-e,1.4),sat(1.5+n(14,30)*.9-e2,1.2)*(n(15,60)>.1));k=np.maximum(k,hatch(np.clip(1-e/30,0,1)*np.clip((v[...,1]-v[...,0]*.5)/60,0,.9),9,.8,sd));w=sat(b-1.1,.08);c=c*(1-w[...,None])+np.array((210,202,178.))*w[...,None]
    if pl==3:
        e,i,v=cells(324,.34);r=R.random(400)[i];c=np.array((74,96,86.))*(.72+.5*r)[...,None];k=np.maximum(sat(np.clip(4.4+n(12,40),2,8)-e,1.4),hatch(np.clip(1-e/15,0,1)*np.clip((v[...,1]-v[...,0]*.6)/22,0,1.),8,.8,sd));g=np.hypot(v[...,0]-7,v[...,1]+7)<4.6;c=np.where((g&(r>.8))[...,None],c*1.42,c);w=sat(b+n(13,12)*.3-1.05,.08);c=c*(1-w[...,None])+np.array((52,84,50.))*w[...,None]
    if pl==4:
        pw=N/18;j=np.floor((Y+wy*.5)/pw).astype(int)%18;f=((Y+wy*.5)%pw);e=np.minimum(f,pw-f);r=R.random(18)[j];of=R.random(18)[j]*N;L=N/2;xx=(X+of)%L;ej=np.minimum(xx,L-xx);r2=R.random((18,3))[j,(np.floor((X+of)/L).astype(int))%2];c=np.array((112,86,64.))*(.74+.44*r2)[...,None];gr=np.abs(np.sin((Y+n(13,120,7)*13)/pw*13+r*9));k=np.maximum(sat(lw-e,1.4),sat(1.6-ej,1.));k=np.maximum(k,sat(.13-gr+n(14,60,3)*.05,.12)*.8);k=np.maximum(k,hatch(np.clip(1-(pw-f)/20,0,.9),9,.15,sd))
        for a in range(18):
            for x0 in(0,L):
                for q in(9,-9):
                    x=(x0-R.random()*0-of[int(a*pw+pw/2)%N,0]+q)%N;d=np.hypot((X-x+N/2)%N-N/2,Y-(a+.5)*pw);k=np.maximum(k,sat(3-d,1.))
    if pl==5:
        e,i,v=cells(900,.4);r=R.random(1000)[i];c=np.array((84,76,66.))*(.55+.7*r)[...,None];k=np.maximum(sat(3.4+n(12,30)*.8-e,1.3),hatch(np.clip((v[...,1]-v[...,0]*.6)/15,0,1.),7,.8,sd));m=X/M
        q=(Y%(N/5))-N/10;sl=(np.abs(q+wy*.6)<25)&(np.abs(m-2.5+wx*.004)<1.45);o=edt(~sl);ii=edt(sl);k=np.where(sl,0,np.maximum(k,sat(7-o,1.5)*(1)));k=np.maximum(k,hatch(np.clip(1-(q-25)/26,0,1)*(q>25)*(np.abs(m-2.5)<1.5)*.95,7,.8,sd+5));wd=np.abs(np.sin(q*.34+n(13,110,6)*.8));c=np.where(sl[...,None],np.array((116,84,56.))*np.where(wd>.94,.6,1.)[...,None],c);k=np.where(sl,np.maximum(sat(3.4-ii,1.3),sat(wd-.965,.03)*.8),k)
        for rx in(1.75,3.25):
            d=(m-rx)*M;ra=np.abs(d)<9;k=np.where(ra,0,np.maximum(k,sat(13.5-np.abs(d),1.4)));k=np.maximum(k,hatch(np.clip(1-(-d-9)/18,0,1)*(d<-9)*.9,7,.8,sd+6));c=np.where(ra[...,None],np.where((np.abs(d+1)<3)[...,None],np.array((196,184,156.)),np.array((104,100,92.))),c);k=np.where(ra&(d>5),.85,k)
    if pl==6:
        t=N/8;fx,fy=(X+wx*.3)%t,(Y+wy*.3)%t;e=np.minimum(np.minimum(fx,t-fx),np.minimum(fy,t-fy));j=np.floor(X/t).astype(int)%8*8+np.floor(Y/t).astype(int)%8;r=R.random(64)[j];c=np.array((158,158,142.))*(.82+.24*r)[...,None];k=np.maximum(sat(np.clip(2.6+n(12,30),1.2,6)-e,1.3),hatch(np.clip(1-np.minimum(fx,t-fy)/24,0,1)*(r>.55)*.8,8,.8,sd));z=np.abs(n(13,34)+n(14,9)*.3);k=np.maximum(k,sat(.035-z,.03)*(n(15,70)>.4));w=sat(b-.75,.08);c=c*(1-.34*w)[...,None]
        q=n(16,52)+n(17,13,20)*.28;bl=sat(q-1.0,.03);ed=np.abs(edt(bl>.5)-2);c=c*(1-bl[...,None])+np.array((112,26,20.))*bl[...,None];hi=sat(np.sin(Y*.16+n(18,26)*2)-.82,.1)*sat(q-1.5,.05);c=c*(1-hi[...,None]*.7)+np.array((196,74,56.))*hi[...,None]*.7;k=k*(1-bl*.8);k=np.maximum(k,sat(3.2-ed,1.3)*bl);sp=sat(n(19,3.4)+q*.7-3.0,.12);c=c*(1-sp[...,None])+np.array((112,26,20.))*sp[...,None]
        d=np.hypot(X-N*.5,Y-N*.3);k=np.where(d<44,0,k);c=np.where((d<44)[...,None],np.array((92,98,96.)),c);k=np.maximum(k,sat(4-np.abs(d-44),1.4));k=np.maximum(k,(d<36)*sat(np.abs(np.sin(X*.24))-.72,.1))
    if pl in(1,3):
        q=n(21,64)+n(22,14)*.12;w=sat(q-1.35,.03);c=c*(1-w[...,None])+np.array((34,50,50.))*w[...,None];k=k*(1-w);k=np.maximum(k,sat(3-np.abs(edt(w>.5)-2),1.4)*w);rp=sat(np.sin(Y*.11+n(23,30)*2.4)-.8,.1)*sat(q-1.6,.03);c=c*(1-rp[...,None]*.6)+np.array((150,166,146.))*rp[...,None]*.6
    for _ in range(9 if pl!=3 else 3):
        x,y,a=*(R.random(2)*(N-60)+30),R.random()*3.14;P=(X-x)*np.cos(a)+(Y-y)*np.sin(a);Q=-(X-x)*np.sin(a)+(Y-y)*np.cos(a);o=(np.abs(P)<8)&(np.abs(Q)<3.4);t_=(np.abs(P)<6.6)&(np.abs(Q)<2);k[o]=1;k[t_]=0;c[t_]=np.where((P[t_]<-2)[:,None],(150,104,56),(196,188,164))
    if pl!=5:k=np.maximum(k,sat(n(24,2.)+n(25,60)*.4-2.8,.15))
    c=c*(1-.97*k[...,None])+INK*.97*k[...,None];c*=(1+n(30,.8)*.035)[...,None];c*=(1,1.05,.70,.98,.98,1.1,.74)[pl];Image.fromarray(np.clip(c,0,255).astype('u1')).save(O+f'floor{pl}.webp',quality=80,method=6);print(f'floor{pl}',os.path.getsize(O+f'floor{pl}.webp')//1024,'KB')
def far(pl):
    """what lies at the end of each road, all in black shapes, with one thing lit"""
    w,h=2080,600;c=np.zeros((h,w,3))+INK;al=np.zeros((h,w));Y,X=np.mgrid[:h,:w].astype(F);wx,wy=nz(41,h,w,8)*1.3,nz(42,h,w,8)*1.3;R=np.random.default_rng(900+pl);acc=np.array(ACC[pl],float);D=lambda:Image.new('L',(w,h));ar=lambda im:cv2.remap(np.asarray(im).astype(F)/255,X+wx,Y+wy,cv2.INTER_LINEAR)
    def lay(m,col,hs=.5,lw=3.,sd=1):
        nonlocal c,al
        b=m>.5;e=edt(b);s=np.clip(nz(910+sd+pl*9,h,w,60,40)*.4+hs,0,.95)*b;kk=np.maximum(hatch(s,8,.8,60+sd),b*sat(lw*np.clip(1+nz(920+sd,h,w,20)*.4,.3,2)-e,1.4));cc=np.zeros((h,w,3))+np.array(col,float);cc=cc*(1-kk[...,None])+INK*kk[...,None];c=np.where(m[...,None]>.5,cc,c);al=np.maximum(al,m)
    def disc(mx,my,mr,col,eye=False):
        nonlocal c,al
        d=np.hypot(X+wx*.35-mx,Y+wy*.35-my);s=np.hypot(X-mx-mr*.5,Y-my+mr*.32);mc=np.zeros((h,w,3))+np.array(col,float);mc*=(1-.4*sat(s-mr*1.02,3))[...,None];k=hatch(np.clip((s-mr*.86)/(mr*.58),0,.8),9,.8)
        for a,b,q in((-.35,-.27,.2),(-.08,.3,.13),(.32,-.13,.11),(-.54,.21,.1),(.11,-.57,.12),(-.19,.03,.07),(.46,.35,.08)):
            if eye:break
            e=np.hypot(X+wx-mx-a*mr,Y+wy-my-b*mr);q*=mr;mc=np.where((e<q)[...,None],mc*.78,mc);k=np.maximum(k,sat(2.2-np.abs(e-q),1.4));k=np.maximum(k,hatch(np.clip(1-e/q,0,.7)*(X-mx-a*mr<0),7,.8))
        if eye:
            e=np.hypot(X+wx-mx,Y+wy-my);mc=np.where((e<mr*.42)[...,None],np.array(ACC[3],float),mc);k=np.where(e<mr*.42,0,k);k=np.maximum(k,sat(3.4-np.abs(e-mr*.42),1.4));k=np.maximum(k,sat(mr*.17-e,1.4))
        k=np.maximum(k,sat(4.5-np.abs(d-mr),1.6));mc=mc*(1-k[...,None])+INK*k[...,None];mm=sat(mr+4-d,2);c=np.where(mm[...,None]>.4,mc,c);al=np.maximum(al,mm)
    def city(col,lo,hi,lit,sd,gap=0):
        x=-20;im=D();g=ImageDraw.Draw(im);W_=[]
        while x<w:
            bw=int(R.integers(54,130));H=int(R.integers(lo,hi)*(1.2 if abs(x-1168)>330 else .8));y=h-H;g.rectangle((x,y,x+bw,h),fill=255);t=R.integers(5)
            if t==0:g.rectangle((x+bw*.25,y-24,x+bw*.75,y),fill=255)
            if t==1 or(pl==6 and t==2):g.polygon([(x+bw*.36,y+2),(x+bw*.64,y+2),(x+bw*.6,y-120),(x+bw*.4,y-120)],fill=255);W_.append((x+bw*.5,y-128,2))
            if t==3:g.line((x+bw*.3,y,x+bw*.3,y-54),fill=255,width=5);g.line((x+bw*.18,y-40,x+bw*.42,y-40),fill=255,width=4)
            for yy in range(y+16,h-8,19):
                for xx in range(x+10,x+bw-12,15):
                    if R.random()<lit:W_.append((xx,yy,1))
                    elif R.random()<.6:W_.append((xx,yy,0))
            x+=bw+int(R.integers(-14,10+gap))
        m=ar(im);lay(m,col,.45,2.8,sd);a,b=D(),D();p,q=ImageDraw.Draw(a),ImageDraw.Draw(b);[(p if t else q).rectangle((x-3,y-1,x+3,y+9),fill=255) if t<2 else p.ellipse((x-7,y-7,x+7,y+7),fill=255) for x,y,t in W_];a,b=ar(a)[...,None],ar(b)[...,None]*.85*m[...,None];c[:]=c*(1-b)+INK*b;c[:]=c*(1-a)+acc*a;al[:]=np.maximum(al,a[...,0])
    def hill(col,y0,am,sx,sd,hs=.5):
        y=h-y0-nz(930+sd+pl,1,w,sx)[0]*am;m=sat(Y-y[None],2.);lay(m,col,hs,3.4,sd);return y
    def shapes(f,col,sd,hs=.55,lw=3.):im=D();f(ImageDraw.Draw(im));lay(ar(im),col,hs,lw,sd)
    if pl==1:
        disc(1168,300,92,(176,196,150));city((44,58,58),120,220,0,1);y=hill((40,54,46),120,26,140,2)
        def f(g):
            for _ in range(46):
                x=int(R.integers(0,w));b=y[x]+8;z=R.uniform(26,58);t=R.integers(3)
                if t:g.rectangle((x-z*.09,b-z,x+z*.09,b),fill=255);g.rectangle((x-z*.36,b-z*.74,x+z*.36,b-z*.56),fill=255)
                else:g.rectangle((x-z*.28,b-z*.6,x+z*.28,b),fill=255);g.ellipse((x-z*.28,b-z*.86,x+z*.28,b-z*.3),fill=255)
            x=1540;b=y[x]+10;g.rectangle((x-60,b-110,x+70,b),fill=255);g.polygon([(x-74,b-108),(x+84,b-108),(x+6,b-160)],fill=255);g.rectangle((x-96,b-170,x-50,b),fill=255);g.polygon([(x-104,b-168),(x-42,b-168),(x-73,b-290)],fill=255);g.rectangle((x-75,b-326,x-70,b-286),fill=255);g.rectangle((x-86,b-312,x-60,b-306),fill=255)
        shapes(f,(28,38,34),3,.7);k=((np.abs(X+wx+0-1467)<9)&(np.abs(Y+wy-(y[1540]-116))<20))[...,None];c=np.where(k,acc,c)
    if pl==2:
        disc(1168,392,176,(222,146,66));city((92,80,66),50,120,0,1,60)
        def f(g):
            for x0,W_,H in((180,360,210),(640,240,130),(1640,420,240),(2010,200,150)):g.polygon([(x0-W_*.62,h),(x0-W_*.46,h-H*.55),(x0-W_*.40,h-H),(x0-W_*.1,h-H*1.02),(x0+W_*.02,h-H*.92),(x0+W_*.38,h-H*.95),(x0+W_*.48,h-H*.45),(x0+W_*.66,h)],fill=255)
        shapes(f,(88,70,54),2,.42)
        def f(g):
            for i in range(9):
                x=860+i*22;H=150+70*np.sin(i/8*3.14);P=[(x+90*(np.cos(t)-1),h-34-H*np.sin(t)) for t in np.linspace(0,2.1,24)];g.line(P,fill=255,width=8)
            for i in range(9):x=120+i*250;g.line((x,h,x,h-104),fill=255,width=6);g.line((x-22,h-92,x+22,h-92),fill=255,width=5)
        shapes(f,(44,36,30),3,.6,2.);hill((112,96,74),34,6,160,4,.25)
    if pl==3:
        disc(1168,300,104,(186,198,166),True);city((40,60,54),90,190,.02,1);b=(Y+wy*.6>h-88);lay(b.astype(F),(36,62,56),.35,3,2);rp=sat(np.sin((Y-h)*.33+nz(940,h,w,50,5)*1.3)-.72,.1)*b*np.clip(1.15-np.abs(X-1168)/330,0,1);c=c*(1-rp[...,None]*.8)+np.array((168,196,156.))*rp[...,None]*.8
        def f(g):
            for x,z,a in((300,1.2,-.12),(720,.8,.16),(1580,1.35,.1),(1900,.8,-.2)):
                q=lambda u,v:(x+(u*np.cos(a)-v*np.sin(a))*z,h-70+(u*np.sin(a)+v*np.cos(a))*z);g.polygon([q(-110,-46),(q(-76,14)),(q(70,14)),(q(124,-62)),(q(60,-34)),(q(-60,-32))],fill=255);g.line([q(-20,-30),q(-20,-190)],fill=255,width=int(8*z));g.line([q(-74,-150),q(36,-146)],fill=255,width=int(6*z));g.polygon([q(-68,-146),q(30,-143),q(22,-84),q(4,-100),q(-14,-72),q(-34,-98),q(-56,-66)],fill=255)
            for x,H,k in((520,230,1),(960,150,-1),(1390,190,1),(1760,270,-1)):P=[(x+k*(np.sin(t*3.6)*20*t+t**3*56),h-60-H*(t-.1*t**4)) for t in np.linspace(0,1,26)];[g.ellipse((a-15*(1-i/26)**.8-1.5,b_-15*(1-i/26)**.8-1.5,a+15*(1-i/26)**.8+1.5,b_+15*(1-i/26)**.8+1.5),fill=255) for i,(a,b_) in enumerate(P)]
        shapes(f,(24,38,34),3,.6)
    if pl==4:
        disc(1168,250,70,(176,178,158));city((50,54,60),120,230,.0,1)
        def f(g):
            for q in(150,142,60):g.ellipse((560-q,h-200-q,560+q,h-200+q),outline=255,width=5)
            for t in np.linspace(0,6.283,16,endpoint=False):g.line((560,h-200,560+150*np.cos(t),h-200+150*np.sin(t)),fill=255,width=4);x,y=560+150*np.cos(t),h-200+150*np.sin(t);g.polygon([(x-14,y+4),(x+14,y+4),(x+10,y+22),(x-10,y+22)],fill=255)
            g.line((560,h-200,480,h),fill=255,width=11);g.line((560,h-200,640,h),fill=255,width=11)
            for x,W_,H in((190,250,170),(900,200,130),(1330,300,210),(1660,220,150),(1930,280,190)):P=[(x-W_/2,h-H*.42)]+[(x-W_/2*(1-t)**1.35*1.08,h-H*(.42+.58*t)) for t in np.linspace(0,1,14)]+[(x+W_/2*(t)**1.35*1.08,h-H*(1-.58*t)) for t in np.linspace(0,1,14)];g.polygon([(x-W_*.46,h)]+P+[(x+W_*.46,h)],fill=255);g.line((x,h-H,x,h-H-34),fill=255,width=4);g.polygon([(x,h-H-34),(x+26,h-H-26),(x,h-H-16)],fill=255)
        shapes(f,(74,42,38),2,.5);im=D();g=ImageDraw.Draw(im)
        for t in np.linspace(0,6.283,16,endpoint=False):x,y=560+150*np.cos(t),h-200+150*np.sin(t);g.ellipse((x-6,y-6,x+6,y+6),fill=255)
        for x0 in range(-40,w,210):
            for t in np.linspace(0,1,13):x,y=x0+210*t,h-150+34*4*t*(1-t);g.ellipse((x-4,y-4,x+4,y+4),fill=255)
        a=ar(im)[...,None];c=c*(1-a)+acc*a;al=np.maximum(al,a[...,0]);hill((44,38,36),26,5,140,4,.5)
    if pl==5:
        # the end of the tunnel, and somebody's lantern in it
        mx,my=1104,470;d=np.hypot((X+wx-mx)/1.0,(Y+wy-my)*1.0);q=d+nz(950,h,w,26)*7
        for rr,v in((330,34),(236,26),(150,18)):m=sat(rr-q,2.);cc=np.zeros((h,w,3))+np.array((v*1.5+16,v*1.25+12,v+8.));kk=np.maximum(hatch(np.clip(1-(rr-q)/70,0,.95),9,.8,int(rr)),sat(5-np.abs(rr-q),1.5));cc=cc*(1-kk[...,None])+INK*kk[...,None];c=np.where(m[...,None]>.5,cc,c);al=np.maximum(al,m)
        for rr,v in((78,.35),(44,.65),(20,1.)):m=sat(rr-np.hypot(X+wx-mx,Y+wy-my-34)-nz(951,h,w,12)*2,2.)[...,None];c=c*(1-m)+(acc*v+np.array((40,28,16.))*(1-v))*m
        def f(g):
            for s_ in(1.,.68,.44):
                a=300*s_;g.rectangle((mx-a*.86,my-a*.62,mx-a*.76,h),fill=255);g.rectangle((mx+a*.76,my-a*.62,mx+a*.86,h),fill=255);g.rectangle((mx-a*.96,my-a*.74,mx+a*.96,my-a*.6),fill=255)
        shapes(f,(72,52,36),4,.45,2.6)
    if pl==6:
        disc(1168,286,84,(170,166,148));city((66,62,60),150,300,.0,1);city((38,38,38),90,210,.02,2)
        def f(g):
            for x,H in((420,360),(500,320),(1520,390),(1610,340),(1890,330)):
                g.polygon([(x-30,h),(x+30,h),(x+20,h-H),(x-20,h-H)],fill=255);g.rectangle((x-25,h-H-10,x+25,h-H+4),fill=255);r=16;yy=h-H-20;xx=x
                for i in range(11):g.ellipse((xx-r,yy-r,xx+r,yy+r),fill=255);xx+=r*.9;yy-=r*(.5 if i<5 else .15);r+=4.6
        shapes(f,(84,80,76),3,.42);im=D();g=ImageDraw.Draw(im);[g.rectangle((x-21,h-H+22,x+21,h-H+40),fill=255) for x,H in((420,360),(500,320),(1520,390),(1610,340),(1890,330))];a=ar(im)[...,None];c=c*(1-a)+acc*a
    save(c,cv2.GaussianBlur(al.astype(F),(0,0),.7),f'far{pl}')
def pools():
    a=np.asarray(Image.open(O+'pool.webp').convert('RGBA')).astype(F)
    for n,c in(('pool-green',ACC[3]),('pool-red',ACC[4])):save(np.zeros(a.shape[:2]+(3,))+np.array(c,float),a[...,3]/255,n)
def cloud():
    h,w=384,1024;a=nz(500,h,w,70,26)+nz(501,h,w,20,9)*.42;y=np.arange(h)[:,None]/h;v=a*np.clip(y*5,0,1)*np.clip((1-y)*3,0,1);b=v>.55;e=edt(b);c=np.zeros((h,w,3))+np.array((66,82,84.));sh=np.clip((v-np.roll(v,-16,0))*1.6+.2,0,1)*b;k=np.maximum(hatch(np.clip(1-sh*1.5,0,.8)*b,9,.8,70),b*sat(np.clip(2.6+nz(72,h,w,20)*1.2,.6,6)-e,1.3));c=c*(1-k[...,None])+INK*k[...,None];save(c,b*.62,'cloud',80)
def light():
    # a pool of lamplight: hard at the edge, scratched where it fails
    h,w=200,1000;Y,X=np.mgrid[:h,:w].astype(F);d=np.hypot((X-w/2)/(w*.46),(Y-h/2)/(h*.42))+nz(80,h,w,26,7)*.018;o=sat(1-d,.02);i=sat(.62-d,.02);f=hatch(np.clip((1.06-d)*6,0,1)*(d>.86),13,.35,81);c=np.zeros((h,w,3))+AMB;a=np.maximum(o*sat(.9-d,.02),f*o)*.30+i*.26;save(c,a,'pool')
    d=np.hypot((X-w/2)/(w*.44),(Y-h/2)/(h*.38))+nz(82,h,w,30,8)*.03;core=sat(.66-d,.03);f=hatch(np.clip((1.05-d)*2.6,0,.95),16,.25,83);save(np.zeros((h,w,3))+INK,np.maximum(core,f)*.94,'shadow')
def page():
    # paper, and black gathered in the corners of it, stretched once over the view
    h,w=640,448;Y,X=np.mgrid[:h,:w].astype(F);u,v=np.abs(X/w-.5)*2,np.abs(Y/h-.5)*2;d=(u**3.4+v**3.4)**(1/3.4)+nz(90,h,w,44)*.018;cor=np.clip(u*v*1.15-.42,0,1)*(Y<h*.5)
    a=np.maximum(sat(cor-.42,.03),hatch(np.clip(cor*2.2,0,.92),8,.8,91));g=nz(92,h,w,.8)*.5+nz(93,h,w,2)*.4;p=np.abs(g)*.045;c=np.where((g>0)[...,None],np.array((226,214,184.)),INK);sp=sat(nz(94,h,w,1.5)+nz(95,h,w,40)*.5-3.1,.2)*.5;c=np.where((a>p)[...,None],INK,c);save(c,np.maximum(a*.97,sp*0),'page',80);t=256;g=nz(96,t,t,.7)*.6+nz(97,t,t,1.8)*.4;save(np.where((g>0)[...,None],np.array((230,218,188.)),INK),np.abs(g).clip(0,2.4)*.05,'grain',40)
def flare():
    # the match going up: a burst with your hand in the middle of it
    h,w=620,960;Y,X=np.mgrid[:h,:w].astype(F);cx,cy=560,236;d=np.hypot(X-cx,Y-cy);t=np.arctan2(Y-cy,X-cx);R=np.random.default_rng(5);n=np.interp((t+np.pi)/(2*np.pi)*56,np.arange(57),np.where(np.arange(57)%2,1.,.52)*np.append(R.uniform(.8,1.3,56),1))*1.;c=np.zeros((h,w,3))+INK
    for q,k in((430,(104,62,34)),(300,(188,112,42)),(176,(240,184,92)),(96,(252,232,176))):b=sat(q*n-d,2.);c=c*(1-b[...,None])+np.array(k,float)*b[...,None]
    k=hatch(np.clip((d-150)/330,0,.8),11,.8,100);c=c*(1-k[...,None])+INK*k[...,None]
    i=Image.fromarray(c.astype('u1')).convert('RGBA');g=Image.open(O+'strike.webp').convert('RGBA');s=1.34;g=g.resize((int(600*s),int(1000*s)),Image.LANCZOS);m=Image.new('RGBA',(w,h));m.paste(g,(int(cx-44/120*600*s),int(cy-90/200*1000*s)));i.alpha_composite(m)
    D=ImageDraw.Draw(i)
    for z,k in((1.12,(14,12,12)),(1,(214,84,30)),(.7,(244,150,44)),(.4,(255,232,168))):
        p=[];b=62*z
        for u in np.linspace(0,1,40):a=u*2*np.pi;rr=b*(1-.0*u);x=np.sin(a)*rr*(.62+.38*np.cos(a)*-.6);y=np.cos(a)*rr;y=y if y>0 else y*2.5;x=x*(1 if y>0 else max(.0,1-(-y/(b*2.5))**1.1));p.append((cx+x+(-y*.10 if y<0 else 0),cy-30+y))
        D.polygon(p,fill=k+(255,))
    i.convert('RGB').save(O+'flare.webp',quality=80,method=6);print('flare',os.path.getsize(O+'flare.webp')//1024,'KB')
    h,w=620,960;Y,X=np.mgrid[:h,:w].astype(F);t=np.arctan2(Y-300,X-600);c=np.zeros((h,w,3))+np.array((70,86,86.));b=sat(np.sin(t*17+nz(110,h,w,60)*.6)-.1,.12);c*=(1-.34*b)[...,None];k=np.maximum(hatch(np.clip(1.0-X/430,0,.9),12,.8,111),sat(150-X+nz(112,h,w,30)*16-(Y-300)*.22,4));k=np.maximum(k,hatch(np.clip((Y-430)/260,0,.8),12,.8,113));c=c*(1-k[...,None])+INK*k[...,None];Image.fromarray(c.astype('u1')).save(O+'burst.webp',quality=78,method=6)
def stones():
    """the six things on the board, cut in stone and picked out in one colour each. Told apart by shape first"""
    n=192;Z=4;o=Image.new('RGBA',(n*6,n))
    def poly(d,P,w=None,cl=True):
        q=[(x*n*Z/100,y*n*Z/100) for x,y in P]
        if w:d.line(q+([q[0]] if cl else []),fill=255,width=int(w*n*Z/100),joint='curve');[d.ellipse((x-w*n*Z/200,y-w*n*Z/200,x+w*n*Z/200,y+w*n*Z/200),fill=255) for x,y in q]
        else:d.polygon(q,fill=255)
    def cr(P,k=8):
        P=np.array(P,float);Q=np.concatenate([P[-1:],P,P[:2]]);t=np.linspace(0,1,k,endpoint=False)[:,None];return np.concatenate([.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in(Q[i:i+4] for i in range(len(P)))])
    def shape(i):
        L=[]
        def new():im=Image.new('L',(n*Z,n*Z));L.append(im);return ImageDraw.Draw(im)
        a=new();b=new()
        if i==0:poly(a,cr([(26,24),(38,18),(50,23),(62,18),(74,24),(78,40),(71,56),(68,78),(61,86),(56,72),(50,62),(44,72),(39,86),(32,78),(29,56),(22,40)]));poly(b,[(36,33),(50,37),(64,33)],3,False)
        if i==1:poly(a,cr([(28,16),(50,19),(72,16),(76,34),(74,58),(64,80),(50,88),(36,80),(26,58),(24,34)]));poly(b,[(50,24),(49,44),(51,62)],3.6,False)
        if i==2:poly(a,cr([(70,20),(44,21),(29,31),(38,42),(62,46),(72,58),(60,72),(30,77)],14)[:-14],15,False);[poly(b,[(x-u*6,y-v*6),(x+u*6,y+v*6)],2.4,False) for x,y,u,v in((56,20.6,.05,1),(40,23,.35,.9),(34,38,.8,-.5),(50,44.6,-.1,1),(66,50,.6,-.7),(68,65,.9,.45),(50,75,.1,1))];b.ellipse([v*n*Z/100 for v in(70,14,75,19)],fill=255)
        if i==3:poly(a,cr([(12,50),(30,31),(50,25),(70,31),(88,50),(70,69),(50,75),(30,69)]));b.ellipse([v*n*Z/100 for v in(33,33,67,67)],fill=255)
        if i==4:poly(a,[(32,68),(68,32)],14,False);[a.ellipse([v*n*Z/100 for v in(x-10.5,y-10.5,x+10.5,y+10.5)],fill=255) for x,y in((23,66),(34,77),(66,23),(77,34))]
        if i==5:poly(a,cr([(24,46),(28,26),(50,16),(72,26),(76,46),(70,60),(65,64),(64,82),(50,85),(36,82),(35,64),(30,60)]));[poly(b,cr(P)) for P in([(31,46),(38,40),(46,45),(44,56),(34,57)],[(69,46),(62,40),(54,45),(56,56),(66,57)],[(50,58),(46,66),(54,66)])];[poly(b,[(x,73),(x,84)],2.2,False) for x in(43,50,57)]
        return [np.asarray(q.resize((n,n),Image.LANCZOS)).astype(F)/255 for q in L]
    Y,X=np.mgrid[:n,:n].astype(F)
    for i,(c0,c1) in enumerate((((58,50,34),(214,176,92)),((54,34,30),(184,72,52)),((40,50,34),(140,156,72)),((32,52,56),(96,160,160)),((50,54,58),(206,204,188)),((58,42,30),(222,132,54)))):
        wx,wy=nz(400+i,n,n,9)*1.1,nz(420+i,n,n,9)*1.1;x,y=X+wx,Y+wy;e=np.minimum(np.minimum(x-4,n-5-x),np.minimum(y-4,n-9-y));cor=np.hypot(np.maximum(26-np.minimum(x,n-x),0),np.maximum(26-np.minimum(y,n-4-y),0));e=np.minimum(e,24-cor);al=sat(e,1.4)
        c=np.zeros((n,n,3))+np.array(c0,float)*1.2;c*=(1-.14*sat(nz(440+i,n,n,14)-.5,.1))[...,None];k=sat(nz(460+i,n,n,1.2)+nz(470+i,n,n,20)*.4-2.7,.2);k=np.maximum(k,hatch(np.clip(1-(n-9-y)/30,0,.9),8,.8,480+i));k=np.maximum(k,hatch(np.clip(1-(n-5-x)/22,0,.7),8,.8,490+i));hi=(e>8)&(e<11)&(x+y<n);c[hi]=np.array(c0)*1.9
        a,b=[cv2.remap(q,X+wx*.7,Y+wy*.7,cv2.INTER_LINEAR) for q in shape(i)];a_=a>.5;d=edt(a_);out=edt(~a_);line=sat(6.5+nz(500+i,n,n,18)*1.2-out,1.4)*(1-sat(a-.5,.5));shd=sat(edt(~(np.roll(np.roll(a_,7,0),5,1)))*-1+7,1.4)
        k=np.maximum(k,shd*.92);c=c*(1-k[...,None])+INK*k[...,None];c=c*(1-line[...,None])+INK*line[...,None];s_=np.array(c1,float);f=np.zeros((n,n,3))+s_;lo=a_&~np.roll(np.roll(a_,-11,0),-9,1);h=hatch(np.clip(1-edt(~lo)/9,0,.8)*a_,7,.8,510+i);f=np.where(lo[...,None],s_*.62,f);up=a_&~np.roll(np.roll(a_,5,0),4,1);f=np.where((up&(d>2))[...,None],np.minimum(s_*1.28+16,255),f);f=f*(1-.85*h[...,None])+INK*.85*h[...,None]
        if i==3:
            q=np.hypot(X+wx-n*.5,Y+wy-n*.5);f=np.where((q<n*.19)[...,None],INK,f);f=np.where((q<n*.155)[...,None],np.array((226,178,84.)),f);f=np.where((np.abs(X+wx-n*.5)<np.clip(n*.045*(1-((Y-n*.5)/(n*.14))**2),0,None))[...,None],INK,f);f=np.where((np.hypot(X-n*.44,Y-n*.43)<4.6)[...,None],250,f);b=b*0
        f=f*(1-b[...,None])+INK*b[...,None];w=sat(a-.5,.5)[...,None];c=c*(1-w)+f*w;ol=sat(4.6-e,1.4)[...,None];c=c*(1-ol)+INK*ol;c*=(1+nz(520+i,n,n,.8)*.025)[...,None];o.paste(Image.fromarray(np.dstack([np.clip(c,0,255),al*255]).astype('u1')),(i*n,0))
    o.save(O+'stones.webp',quality=90,method=6,alpha_quality=95);print('stones',os.path.getsize(O+'stones.webp')//1024,'KB')
def body():
    """your own body was drawn squat. This sets every piece of it down to a grown man's measure, all by the same map so that they still meet"""
    p=O+'spare-body.webp';A=np.asarray(Image.open(p).convert('RGBA')).astype(F);A[...,:3]*=A[...,3:]/255;o=np.zeros_like(A);w,h=342,459;k=4.5;Y,X=np.mgrid[:h,:w].astype(F);y,x=Y/k-10,X/k-9
    sy=np.interp(y,(-10,-3,13,48,89,95),(-13.3,-3,21.5,62,89,95));q=np.interp(y,(12,17,46,56),(.70,.86,.86,.80));mx=((30+(x-30)/q)+9)*k;my=(sy+10)*k
    for r in range(A.shape[0]//h):
        for c in range(A.shape[1]//w):o[r*h:r*h+h,c*w:c*w+w]=cv2.remap(A[r*h:r*h+h,c*w:c*w+w],mx.astype(F),my.astype(F),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    a=o[...,3:];c=np.where(a>1,o[...,:3]*255/np.maximum(a,1),0);save(c,a[...,0]/255,'body')
def title():
    """the picture on the front: wet road, the city, one lamp. You are drawn in by the page, with whatever you have left"""
    w,h=1380,672;Y,X=np.mgrid[:h,:w].astype(F);c=np.zeros((h,w,3))+np.array((30,40,44.));b=np.floor((Y+nz(600,h,w,60)*8)/92)*4;c+=b[...,None]*np.array((.9,1.1,1.1));cl=nz(601,h,w,110,20)+nz(602,h,w,30,8)*.35-.9;m=sat(cl,.05)*(Y<330);c=c*(1-m[...,None])+np.array((62,76,78.))*m[...,None];k=hatch(np.clip(cl*.9,0,.7)*(Y<330),10,.8,603);k=np.maximum(k,sat(2.4-np.abs(edt(m>.5)-2),1)*m);c=c*(1-k[...,None])+INK*k[...,None]
    i=Image.fromarray(c.astype('u1')).convert('RGBA');f=Image.open(O+'far0.webp').convert('RGBA');f=f.resize((int(2080*.72),432),Image.LANCZOS);i.alpha_composite(f,(0,12),(60,0,60+w,432));L=Image.open(O+'left0.webp').convert('RGBA')
    fl=np.asarray(Image.open(O+'floor0.webp').convert('RGB')).astype(F);y0=440;zz=1.75*560/(np.maximum(Y-y0+14,1));u=((X-w*.6)/560*zz/5*1024)%1024;v=(zz/5*1024*1.0)%1024;g=cv2.remap(np.tile(fl,(2,2,1)),u.astype(F)+4,v.astype(F)+4,cv2.INTER_LINEAR);g=cv2.GaussianBlur(g,(0,0),.6)*np.clip((Y-y0)/150+.45,0,1)[...,None];c=np.asarray(i.convert('RGB')).astype(F);q=sat(Y-y0-nz(604,h,w,40,3)*2,2.)[...,None];c=c*(1-q)+g*q;kk=hatch(np.clip(1-np.abs(Y-y0-12)/26,0,.95),9,.2,605)[...,None];c=c*(1-kk)+INK*kk
    lx,ly=930,96;cone=[(lx-34,ly+10),(lx+34,ly+10),(lx+330,606),(lx-330,606)]
    for s_,a in((1,.10),(.6,.13)):M=Image.new('L',(w,h));ImageDraw.Draw(M).polygon([(lx+(x-lx)*s_,y) for x,y in cone],fill=255);t=(np.asarray(M).astype(F)/255*a)[...,None];c=c*(1-t)+AMB*t
    i=Image.fromarray(np.clip(c,0,255).astype('u1')).convert('RGBA');i.alpha_composite(Image.open(O+'pool.webp').convert('RGBA').resize((760,150),Image.LANCZOS),(lx-380,532));i.alpha_composite(Image.open(O+'shadow.webp').convert('RGBA').resize((420,80),Image.LANCZOS),(lx+20,556))
    T=Image.open(O+'spare-things.webp').convert('RGBA');from ast import literal_eval;import re;tb=literal_eval(re.sub(r'(\w+):',r'"\1":',re.search(r'const THING=(\{.*?\});',open('../../spareone.html').read())[1]));t=tb['lamp'];l=T.crop((t[0],t[1],t[0]+t[2],t[1]+t[3]));s_=540/t[3];l=l.resize((int(t[2]*s_),540),Image.LANCZOS);i.alpha_composite(l,(lx-int(l.width*.24),58));t=tb['bin'];l=T.crop((t[0],t[1],t[0]+t[2],t[1]+t[3]));s_=130/t[3];i.alpha_composite(l.resize((int(t[2]*s_),130),Image.LANCZOS),(lx+190,474))
    p=Image.open(O+'dealer.webp').convert('RGBA').crop((800,0,1200,787)).resize((117,230),Image.LANCZOS);i.alpha_composite(Image.open(O+'shadow.webp').convert('RGBA').resize((150,34),Image.LANCZOS),(1165,514));i.alpha_composite(p,(1180,304))
    c=np.asarray(i.convert('RGB')).astype(F);d=np.clip(np.abs(X/w-.5)*2*np.abs(Y/h-.5)*2*1.2-.45,0,1);kk=np.maximum(hatch(np.clip(d*2.2,0,.95),10,.8,606),sat(d-.4,.03))[...,None];c=c*(1-kk)+INK*kk;c*=(1+nz(607,h,w,.8)*.03)[...,None];Image.fromarray(np.clip(c,0,255).astype('u1')).save(O+'poster.webp',quality=84,method=6);print('poster',os.path.getsize(O+'poster.webp')//1024,'KB')
def plate(name,w,h,col,edge,rivet=True,seed=1,paper=False):
    Y,X=np.mgrid[:h,:w].astype(F);wx,wy=nz(seed,h,w,16)*1.5,nz(seed+1,h,w,16)*1.5;x,y=X+wx,Y+wy;e=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y));c=np.zeros((h,w,3))+np.array(col,float);b=nz(seed+2,h,w,26)
    c*=(1+(.10*sat(b-.4,.1)-.12*sat(-b-.5,.1))*(.0 if paper else 1))[...,None];sc=sat(nz(seed+3,h,w,9,.8)+b*.3-2.2,.2);c+=(sc*18)[...,None];k=np.zeros((h,w))
    if not paper:
        chip=sat(nz(seed+4,h,w,4)+np.clip(1-e/20,0,1)*2.3-2.3,.12)*(e<24);c=c*(1-chip[...,None])+np.array((104,62,40.))*chip[...,None];ce=edt(chip>.5);k=np.maximum(k,sat(1.5-np.abs(ce-1),1)*(chip>.5)*.8);dr=sat(nz(seed+6,h,w,3,26)+np.clip(1-e/40,0,1)*.8-2.1,.15);c=c*(1-.3*dr)[...,None]
        k=np.maximum(k,hatch(np.clip(1-(h-1-y)/20,0,.85)*(e>6),7,.8,seed+7));k=np.maximum(k,hatch(np.clip(1-(w-1-x)/16,0,.7)*(e>6),7,.8,seed+8));hi=(e>6)&(e<8.4)&((y<h*.5)&(y<x)|(x<9));c[hi]=np.clip(c[hi]*1.5+14,0,255)
        if rivet:
            for qx in(17,w-18):
                for qy in(17,h-18):d=np.hypot(X-qx,Y-qy);t=d<5.4;c[t]=np.array(col)*1.35+10;k=np.where(t,0,k);k=np.maximum(k,sat(1.7-np.abs(d-5.6),1));k=np.maximum(k,(t&((X-qx)*.7+(Y-qy)*.7>1.6))*.9)
    else:
        st=sat(b+nz(seed+5,h,w,7)*.3-1.1,.1);st=st*sat(1-e/60+b*.2,.2);c=c*(1-.09*st)[...,None];k=np.maximum(k,sat(nz(seed+6,h,w,1.3)-3.1,.2)*.8);k=np.maximum(k,hatch(np.clip(1-(h-1-y)/16,0,.6)*(e>5),7,.8,seed+7)*.7)
    out=sat(np.clip(edge+nz(seed+9,h,w,22)*1.1,1.6,9)-e,1.3);k=np.maximum(k,out);c=c*(1-k[...,None])+INK*k[...,None];c*=(1+nz(seed+10,h,w,.8)*.03)[...,None];al=sat(e-.6,1.);save(c,al,name,86)
def stencil():
    """Anton (SIL Open Font License), cut for spraying: bridges through every closed shape, edges worn"""
    from fontTools.fontBuilder import FontBuilder;from fontTools.pens.ttGlyphPen import TTGlyphPen
    src='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';S=1000;U=1000;ft=ImageFont.truetype(src,S);asc=1180;ch="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,'?!&:;-+()/%\"*";B={};G={'.notdef':TTGlyphPen(None).glyph(),'space':TTGlyphPen(None).glyph()};A={'.notdef':(500,0),'space':(230,0)};cm={32:'space'}
    from fontTools.ttLib import TTFont;t=TTFont(src)
    if 0x2019 in t.getBestCmap():ch+='\u2019'
    for i,q in enumerate(ch):
        adv=int(ft.getlength(q));im=Image.new('L',(adv+80,1700));ImageDraw.Draw(im).text((40,40),q,font=ft,fill=255,anchor='la');a=np.asarray(im)>127;ys,xs=np.nonzero(a)
        if not len(xs):continue
        x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();g=38;a=a.copy();cx=(x0+x1)//2
        if q in'OQCGS0368 9&?':a[:,cx-g//2:cx+g//2]=0
        elif q in'BDPR':a[:,x0+178:x0+178+g]=0
        elif q in'A4':a[:,cx-g//2:cx+g//2]=0
        elif q in'EFHKNMWUL':a[(y0+y1)//2+(150 if q in'LU' else 60 if q in'NMW' else -10):(y0+y1)//2+(150 if q in'LU' else 60 if q in'NMW' else -10)+g]=0
        H_,W_=a.shape;a=cv2.GaussianBlur(a.astype(F),(0,0),6)+nz(300+i,H_,W_,9,wrap=False)*.055>.5;cs,hi=cv2.findContours(a.astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);pen=TTGlyphPen(None)
        base=ft.getbbox('H',anchor='la')[3]+40
        for c,hh in zip(cs,hi[0] if hi is not None else []):
            if cv2.contourArea(c)<260:continue
            p=cv2.approxPolyDP(c,2.2,True)[:,0];ar=cv2.contourArea(p.astype(F),True);want=hh[3]<0;p=p if (ar>0)==want else p[::-1];p=[(int(x-40),int(base-y)) for x,y in p]
            if len(p)<3:continue
            pen.moveTo(p[0]);[pen.lineTo(v) for v in p[1:]];pen.closePath()
        n=f'g{i}';G[n]=pen.glyph();A[n]=(adv+26,0);cm[ord(q)]=n
        if q.isalpha():cm[ord(q.lower())]=n
    f=FontBuilder(U,isTTF=True);f.setupGlyphOrder(list(G));f.setupCharacterMap(cm);f.setupGlyf(G);f.setupHorizontalMetrics({k:(v[0],G[k].xMin if hasattr(G[k],'xMin') else 0) for k,v in A.items()});f.setupHorizontalHeader(ascent=1000,descent=-160);f.setupNameTable(dict(familyName='Spare Stencil',styleName='Regular',licenseDescription='SIL Open Font License 1.1. Derived from Anton by Vernon Adams.'));f.setupOS2(sTypoAscender=1000,sTypoDescender=-160,usWinAscent=1100,usWinDescent=200);f.setupPost();f.font.flavor='woff';f.save(O+'stencil.woff');print('stencil',os.path.getsize(O+'stencil.woff')//1024,'KB')
if __name__=='__main__':
    for n in(sys.argv[1:] or [f'{a}{i}' for i in range(1,7) for a in('ground','far')]+ 'road sky cloud light page stencil flare plates stones body title'.split()+['pools']):
        if n=='plates':
            plate('plate',360,360,(46,56,54),5);plate('key',240,120,(62,70,62),4.4,False,20);plate('hot',240,120,(196,122,44),4.6,False,40);plate('paper',360,240,(206,194,160),4.2,False,60,True);plate('tag',180,84,(30,38,38),3.6,False,80)
        elif n[-1].isdigit():globals()[n[:-1]](int(n[-1]))
        else:globals()[n]()
