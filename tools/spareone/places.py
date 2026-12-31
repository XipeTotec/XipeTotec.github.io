"""The skies and floors of the seven places (walls.py builds what stands beside the road). The game draws plain skies by itself; this gives them stone, dirt and light.
Run: python3 places.py (needs playwright; writes img/place/{far,floor}N.webp and img/place/cloud.webp)."""
import os,sys,io,base64,threading,functools,http.server
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc,distance_transform_edt as edt,zoom
from scipy.spatial import cKDTree
import cv2
from sculpt import step,INK
def flat(c,n=9,k=2):
    q=np.clip(c,0,255).astype('u1')
    for _ in range(k):q=cv2.medianBlur(q,n)
    return q.astype(float)
def bands(v,at,w=.05):
    o=0
    for a in at:o=o+step(v,a,w)
    return o
ROOT=os.path.abspath('../..');OUT=ROOT+'/img/place/'
FOG=[(50,58,66),(46,60,58),(92,78,68),(38,62,54),(74,50,74),(22,18,16),(76,62,62)]
def noise(seed,shape,sx,sy):
    n=gf(np.random.default_rng(seed).normal(0,1,shape),(sy,sx),mode='wrap');return n/(n.std()+1e-9)
def fbm(seed,shape,s,k=1,oct=5):
    o=0
    for i in range(oct):o=o+noise(seed+i,shape,max(.4,s/2**i),max(.4,s*k/2**i))*.55**i
    return o/np.std(o)
def light(z,l=(-.5,-.62,.6)):
    gy,gx=np.gradient(z);n=1/np.sqrt(gx*gx+gy*gy+1);return(-gx*l[0]-gy*l[1]+l[2])*n,n,gx,gy
# proper sign-painting, where the game by itself makes do with little squares
TXT='''txt=(s,x,y,c,k)=>{const u=k||1;X.save();X.fillStyle=c;const n=String(s).length*4*u-u,h=5*u;X.font='700 '+h*1.42+'px "Liberation Sans Narrow","DejaVu Sans Condensed",sans-serif';X.textBaseline='alphabetic';const m=X.measureText(s).width;X.translate(x,y+h);X.scale(n/m,1);X.fillText(s,0,0);X.restore()}'''
def dump():
    from playwright.sync_api import sync_playwright
    H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT);H.log_message=lambda *a:None
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start();o={}
    with sync_playwright() as p:
        b=p.chromium.launch();q=b.new_page();q.goto(f'http://127.0.0.1:{s.server_port}/spareone.html');q.wait_for_timeout(900);q.evaluate("PLAIN=true;grit=()=>{};mists=c=>[c];"+TXT)
        for pl in range(7):
            for n in('LEFT','RIGHT','FAR'):o[n,pl]=Image.open(io.BytesIO(base64.b64decode(q.evaluate("([pl,n])=>{if(n==='LEFT')build(pl);return({LEFT,RIGHT,FAR})[n].toDataURL()}",[pl,n]).split(',')[1]))).convert('RGBA')
        b.close()
    s.shutdown();return o
def weather(im,pl,seed,far=False,k=1.):
    if k!=1:im=im.resize((int(im.width*k),int(im.height*k)),Image.BICUBIC)
    a=np.asarray(im).astype(float);h,w=a.shape[:2];S=(h,w)
    if not far:
        # nothing out here was ever cut straight
        yy,xx=np.mgrid[:h,:w].astype(float);yy+=noise(seed+50,S,5,5)*1.25+noise(seed+51,S,16,16)*1.1;xx+=noise(seed+52,S,5,5)*1.25+noise(seed+53,S,16,16)*1.1;a=np.dstack([mc(a[...,i],(yy,xx),order=1,mode='wrap') for i in range(4)])
    raw=a[...,:3].copy();al=a[...,3]/255;c=a[...,:3];L=c@(.3,.59,.11)
    glow=np.clip((c[...,0]-165)/40,0,1)*np.clip((c[...,1]-105)/40,0,1)*np.clip((c[...,0]-c[...,2]-62)/40,0,1)*al if pl not in(2,) else np.zeros(S)
    if pl==4 and not far:glow*=np.clip((c[...,0]-c[...,2]-95)/20,0,1)
    if pl==3:glow=np.maximum(glow,np.clip((c[...,1]-140)/40,0,1)*np.clip((c[...,1]-c[...,0]-30)/30,0,1)*al*.8)
    c=gf(c,(.6,.6,0));d=edt(np.pad(al>.5,((0,0),(1,1)),mode='wrap'))[:,1:-1]
    rough=fbm(seed,S,26,1,6);fine=noise(seed+9,S,.7,.7);mid=noise(seed+11,S,2.2,2.2)
    z=gf(L,1.1)*.05+(rough*.55+mid*.34+fine*.3)*(.55 if far else 1)
    if pl!=0 and pl!=6:z+=np.sqrt(np.clip(1-(1-np.minimum(d/7,1))**2,0,1))*5
    gl=gf(np.clip(glow*1.4,0,1),1.5);blue=np.clip((c[...,2]-c[...,0]-6)/10,0,1)*np.clip((L-48)/16,0,1)*np.clip(1-np.abs(np.arange(h)[:,None]/h-.3)/.32,0,1)*al if pl==0 and not far else 0*L;blue=gf(blue,1.5);z=z*(1-.9*np.maximum(gl,blue))
    lam,n,gx,gy=light(z);t=np.clip(.36+lam*1.02,.12,1.7)
    # corners hold the dark, edges are worn bright
    cav=np.clip(gf(L,7)-L,0,60)/60;edge=np.clip(L-gf(L,2.2),0,40)/40
    c=c*t[...,None]*(1-.55*cav)[...,None];c+=edge[...,None]*np.array((34,31,27))*(.4+.6*np.clip(fine+.6,0,1))[...,None]
    c+=(np.array((15,16,18))*(1.5 if pl in(1,3) else .5))*t[...,None]
    if pl==0 and not far:c+=(blue*np.clip(np.sin((np.arange(w)[None]+np.arange(h)[:,None])*.05)*.5+.2,0,1)*46)[...,None]*np.array((.7,.9,1))
    # rain has run down it, and rust with the rain
    st=np.clip(noise(seed+20,S,1.6,h*.13)*.6+noise(seed+21,S,5,h*.2)*.5-.35,0,1)*(.6+.4*np.clip(rough,-1,1));c*=(1-.5*st)[...,None]
    ru=np.clip(noise(seed+22,S,2.4,h*.09)-1.05,0,1.2)*np.clip(rough+.4,0,1);tint=[(92,46,22),(40,58,34),(120,84,50),(30,72,52),(80,30,44),(96,52,20),(110,18,14)][pl];c=c*(1-.55*ru)[...,None]+np.array(tint)*(.55*ru)[...,None]
    bl=fbm(seed+30,S,90,1,4);c*=(1+.13*np.clip(bl,-1.6,1.6))[...,None];c*=(1+np.clip(noise(seed+31,S,60,60),-1.5,1.5)[...,None]*np.array((.05,0,-.05)))
    y=np.arange(h)[:,None]/h;low=np.clip((y-.72)/.28,0,1)**1.6*np.clip(.7+rough*.25,0,1);c=c*(1-.6*low)[...,None]+np.array((20,17,15))*(.6*low)[...,None]
    g=c@(.3,.59,.11);c=g[...,None]+(c-g[...,None])*.86;c=np.clip(c,0,255);c=255*(c/255)**1.04*1.06
    # what is lit stays lit, and spills
    if glow.max()>0:
        src=raw;fl=np.clip(1.02+.16*np.clip(noise(seed+60,S,16,22),-1.6,1.4)-.55*ru*0,.6,1.3)[...,None];c=c*(1-glow[...,None])+src*1.12*fl*glow[...,None];em=src*glow[...,None]
        c+=(gf(em,(3,3,0))*.45+gf(em,(11,11,0),mode='wrap')*.75+gf(em,(34,34,0),mode='wrap')*.6)*(.35+.65*t*(1-gl)+.65*gl)[...,None]
    if not far:
        # the edge toward the sky catches a little of it
        e=np.clip(1-d/2.4,0,1)*(al>.5)*np.clip(gx*1.2+.3,0,1);c+=e[...,None]*np.array(FOG[pl])*.55
    return c,al,rough,lam
def save(c,al,name,q=70):
    Image.fromarray(np.dstack([np.clip(c,0,255),np.clip(al,0,1)*255]).astype('u1')).save(OUT+name+'.webp',quality=q,method=5,alpha_quality=100 if 'far' in name else 80);print(name,os.path.getsize(OUT+name+'.webp')//1024,'KB',flush=True)
MOON=[(124,36,24),(168,165,146),(200,112,60),(184,192,154),(216,168,72),None,(122,36,32)]
def sky(im,pl):
    w,h=im.width*2,im.height*2;a=np.asarray(im.resize((w,h),Image.BICUBIC)).astype(float);c=flat(a[...,:3],7);al=gf((a[...,3]>127).astype(float),.8);y=np.arange(h)[:,None]/h
    L=c@(.3,.59,.11);lit=(c[...,0]-c[...,2]>60)&(c[...,0]>150);c=np.where(lit[...,None],c,c*1.25+12)
    sil=np.clip(1.6-np.abs(edt(al>.5)-1),0,1)*(al>.5)
    X,Y=np.meshgrid(np.arange(w),np.arange(h));mx,my,mr=292*4,84*4,30*4;d=np.hypot(X-mx,Y-my)
    if MOON[pl]:
        src=np.asarray(im.resize((w,h),Image.BICUBIC)).astype(float)[...,:3];hit=(d<mr)*np.clip(1-np.abs(src-np.array(MOON[pl])).max(-1)/34,0,1);hit=np.maximum(hit,(d<mr)*np.clip(1-np.abs(src-np.array([(106,28,20),(138,136,120),(160,74,44),(44,82,54),(122,90,32),0,(90,26,24)][pl])).max(-1)/20,0,1));hit=gf(hit,1.2)
        r=np.random.default_rng(pl);m0=np.array(MOON[pl])*1.18;m=np.zeros((h,w,3))+m0;m=m*(1-.34*step(np.hypot(X-mx+mr*.34,Y-my+mr*.3),mr*1.02,2.))[...,None]
        for _ in range(15):
            a_,b_=r.uniform(0,6.3),np.sqrt(r.random())*mr*.8;q=r.choice((4,6,9,13,17));cx,cy=mx+np.cos(a_)*b_,my+np.sin(a_)*b_;e=np.hypot(X-cx,Y-cy);t=step(q-e,0,1.5)[...,None];m=m*(1-t)+m0*.68*t;t=(step(q-e,0,1.5)*step(np.hypot(X-cx+q*.3,Y-cy+q*.35)-q*.95,0,1.5))[...,None];m=m*(1-t)+m0*1.16*t;t=np.clip(1.2-np.abs(e-q),0,1)[...,None]*.7;m=m*(1-t)+m0*.3*t
        t=np.clip(2.6-np.abs(d-mr+1.5),0,1)[...,None];m=m*(1-t)+np.array(INK)*t
        c=c*(1-hit[...,None])+m*hit[...,None]
        ha=np.exp(-np.clip(d-mr*.96,0,None)/(mr*.9))*.42*(d>mr*.9);k=np.clip(ha+np.random.default_rng(1).random((h,w))*.012*(ha>.004),0,1)*(1-al);k=.17*step(mr*1.75-d,0,2.)*(al<.5)+.14*step(mr*1.32-d,0,2.)*(al<.5);c=np.where((al<.5)[...,None],np.array(MOON[pl])*1.2,c);al=np.maximum(al,k)
    # the further down, the more air there is in the way
    f=np.clip((y-.35)/.65,0,1)**1.3*.86*(np.hypot((X-mx)/mr,(Y-my)/mr)>1.02)+0*X;f=np.floor(f*6+.5)/6;sil=sil*(d>mr*1.05);c=c*(1-.8*sil[...,None])+np.array(INK)*.8*sil[...,None];c=c*(1-f[...,None])+np.array(FOG[pl])*f[...,None];save(c,al,'far%d'%pl,66)
# ---------- floors: five metres by five, seen from above, the far edge at the top
N=1024;M=N/5
Y,X=np.mgrid[:N,:N]/M
def cells(seed,n,jit=1.):
    r=np.random.default_rng(seed);g=int(np.sqrt(n));p=((np.stack(np.meshgrid(range(g),range(g)),-1).reshape(-1,2)+.5+(r.random((g*g,2))-.5)*jit)/g)*5;P=np.concatenate([p+(i*5,j*5) for i in(-1,0,1) for j in(-1,0,1)]);d,i=cKDTree(P).query(np.stack([X.ravel(),Y.ravel()],1),k=2);return d[:,0].reshape(N,N),(d[:,1]-d[:,0]).reshape(N,N),(i[:,0]%(g*g)).reshape(N,N),r.random(g*g)
def crack(seed,s):
    n=np.abs(fbm(seed,(N,N),s,1,5));return np.clip(1-n/.05,0,1)
def floor(pl):
    S=(N,N);A=fbm(40+pl,S,60,1,6);f=noise(41+pl,S,.7,.7);m=noise(42+pl,S,2.4,2.4);wet=np.zeros(S);z=A*1.2+m*.5+f*.45;blood=np.zeros(S)
    if pl in(0,6):
        w,l=((1.25,1.25) if pl==0 else(.5,.5));u=(X/w)%1;v=(Y/l)%1;i=(X//w).astype(int)*7+(Y//l).astype(int)*13;b=np.minimum(np.minimum(u,1-u)*w,np.minimum(v,1-v)*l)*M;r=np.random.default_rng(pl).random(400);j=np.clip(b/(5 if pl==0 else 4),0,1);z=z*(1 if pl==0 else .4)+np.sqrt(np.clip(1-(1-j)**2,0,1))*7
        ck=crack(60+pl,150)*(noise(66,S,90,90)>.1);z-=ck*5;c=np.array((86,87,90) if pl==0 else(118,112,104))*(.8+.34*r[i%400])[...,None];c=c*(.35+.65*j)[...,None]*(1-.6*ck)[...,None]
        wet=np.clip((fbm(70+pl,S,130,1,4)-.55)*2.2,0,1)
        if pl==6:blood=np.clip(fbm(75,S,46,1.6,5)-.95,0,1)*1.6
    elif pl==1:
        d0,e,i,r=cells(5,110,.9);st=(r[i]>.42)&(np.abs(X-2.5)<1.75);j=np.clip(e*M/9,0,1)*st;z=z*2.2+j**.5*9;c=np.where(st[...,None],np.array((92,94,84))*(.75+.4*r[i])[...,None],np.array((58,50,38)))*(1+.16*np.clip(A,-1.5,1.5))[...,None];g=np.clip(noise(80,S,.8,5)+noise(81,S,40,40)*.9-1.1,0,1)*(1-j);c=c*(1-g[...,None])+np.array((66,82,44))*g[...,None];z+=g*5;wet=np.clip(fbm(82,S,110,1,4)-1.2,0,1)
    elif pl==2:
        d0,e,i,r=cells(6,150,1.);d1,e1,i1,r1=cells(8,1500,1.);j=np.clip(e*M/7,0,1);j1=np.clip(e1*M/4,0,1);z=z*1.1+j**.5*8+j1**.5*2.6+np.clip(1-e*M/16,0,1)*4*j;c=np.array((172,150,126))*(.86+.2*r[i])[...,None]*(.42+.58*j)[...,None]*(.8+.2*j1)[...,None]
    elif pl==3:
        d0,e,i,r=cells(9,520,.75);j=np.clip(e*M/20,0,1);z=z*.7+np.sqrt(np.clip(1-(1-j)**2,0,1))*15;c=np.array((66,86,76))*(.7+.55*r[i])[...,None]*(.25+.75*j)[...,None];wet=np.clip(.55+fbm(83,S,90,1,4)*.35,0,1);g=np.clip(noise(84,S,14,14)-.8,0,1)*(1-j*.6);c=c*(1-g[...,None])+np.array((48,86,40))*g[...,None]
    elif pl==4:
        v=(Y/.25)%1;k=(Y//.25).astype(int);r=np.random.default_rng(4).random((20,4));b=np.minimum(v,1-v)*.25*M;cut=np.abs(X-1-r[k%20,0]*3)*M;b=np.minimum(b,cut);j=np.clip(b/4,0,1);gr=noise(85,S,46,.9)+noise(86,S,20,2.4)*.6;z=z*.6+j**.5*7+gr*.9;c=np.array((112,80,58))*(.66+.5*r[k%20,1])[...,None]*(.3+.7*j)[...,None]*(1+.13*np.clip(gr,-2,2))[...,None];nail=np.minimum(np.hypot(cut-9,(v-.5)*.25*M-7),np.hypot(cut-9,(v-.5)*.25*M+7));c[nail<3]=(40,38,40);wet=np.clip(fbm(87,S,120,1,4)-1,0,1)*.7;cf=np.random.default_rng(3)
        for _ in range(130):x,y=cf.random(2)*N;q=(np.abs((X*M-x)*.8+(Y*M-y)*.6)<4)&(np.abs((Y*M-y)*.8-(X*M-x)*.6)<2.4);c[q]=[(170,60,50),(190,160,80),(80,110,150)][cf.integers(3)]
    else:
        d0,e,i,r=cells(10,2600,1.);j=np.clip(e*M/8,0,1);z=z+np.sqrt(np.clip(1-(1-j)**2,0,1))*9*(.5+r[i]);c=np.array((74,64,56))*(.55+.8*r[i])[...,None]*(.3+.7*j)[...,None];v=np.abs((Y%1)-.5)*M;sl=np.clip((26-v)/4,0,1)*np.clip((1.45*M-np.abs(X-2.5)*M)/5,0,1);gr=noise(88,S,40,1);z=z*(1-sl)+(16+gr*1.3+A)*sl;c=c*(1-sl[...,None])+np.array((82,56,36))*(1+.16*gr)[...,None]*sl[...,None]
        for x in(1.75,3.25):q=np.abs(X-x)*M;ra=np.clip((9-q)/2,0,1);z=z*(1-ra)+(34-(q/9)**2*6)*ra;c=c*(1-ra[...,None])+np.where((q<4.5)[...,None],(168,160,150),(92,56,34))*ra[...,None]
    c=c*(1+.12*np.clip(A,-1.6,1.6))[...,None];z=z*(1-.85*wet)
    # the light is ahead of you, so everything throws its shadow at your feet
    joint=np.clip((.42-j)*3,0,1) if pl!=5 else np.clip((.3-j)*3,0,1)*(1-sl)
    if pl==1:joint=np.clip((.42-np.clip(e*M/9,0,1))*3,0,1)*np.clip(gf(st.astype(float),2,mode='wrap')*4,0,1)
    c=flat(np.pad(c,((12,12),(12,12),(0,0)),mode='wrap'),11)[12:-12,12:-12]
    zz=gf(np.pad(z,24,mode='wrap'),2.4 if pl==5 else 7.)*(1.5 if pl==5 else 3.4);lam,n,gx,gy=[q[24:-24,24:-24] for q in light(zz,(-.3,-.72,.55))];b=bands(gf(lam,1.2,mode='wrap'),(.40,.66),.04);c=c*(.66+.3*b)[...,None]
    w=step(gf(wet,3,mode='wrap'),.42,.05);w2=step(gf(wet,3,mode='wrap'),.62,.05);F=np.array(FOG[pl],float);c=c*(1-.42*w)[...,None]+F*(.16*w)[...,None];ri=step(np.sin((Y*1.3+X*.35)*9+noise(95,S,40,20)*1.5),.86,.08)*w2;c+=F*(.42*ri)[...,None]
    if blood.any():q=step(gf(blood,2.4,mode='wrap'),.34,.05)[...,None];q2=step(gf(blood,2.4,mode='wrap'),.8,.05)[...,None];c=c*(1-q)+np.array((104,12,12))*(1-.3*q2)*q*(.8+.2*b[...,None]/2);h_=step(np.sin((Y+X*.6)*17+noise(96,S,30,30)),.93,.05)[...,None]*q2;c+=h_*46
    d_=step(noise(90+pl,S,26,26)*.6+noise(91+pl,S,9,9)*.35,.75,.06);c*=(1-.2*d_)[...,None]
    if pl in(0,6):joint=np.maximum(joint,step(ck,.5,.2))
    if pl==5:ra_=np.maximum(np.clip(1-np.abs(np.abs(X-1.75)*M-9)/1.6,0,1),np.clip(1-np.abs(np.abs(X-3.25)*M-9)/1.6,0,1));joint=np.maximum(joint,ra_);joint=np.maximum(joint,np.clip(1-np.abs(v-26)/1.8,0,1)*(np.abs(X-2.5)<1.45))
    c=c*(1-.88*joint)[...,None]+np.array(INK)*(.88*joint)[...,None]
    if pl in(0,1,6):
        r=np.random.default_rng(12)
        for _ in range(22 if pl==0 else 9):
            x,y,a=r.random()*N,r.random()*N,r.random()*3.1;p=(X*M-x)*np.cos(a)+(Y*M-y)*np.sin(a);q=-(X*M-x)*np.sin(a)+(Y*M-y)*np.cos(a);sh=(np.abs(p-1)<13)&(np.abs(q-3)<4);c[sh]*=.5;k=(np.abs(p)<12)&(np.abs(q)<3);c[k]=np.where((p[k]<-4)[:,None],(150,98,40),(172,164,148))*np.where(q[k]>.8,.62,1.)[:,None]
    im=Image.fromarray(np.clip(c,0,255).astype('u1'));im.save(OUT+'floor%d.webp'%pl,quality=72,method=5);print('floor%d'%pl,os.path.getsize(OUT+'floor%d.webp'%pl)//1024,'KB',flush=True)
def cloud():
    S=(384,1024);a=fbm(500,S,90,.42,7);b=fbm(520,S,30,.4,5);v=np.clip((a*.75+b*.25-.05)*.55,0,1);y=np.arange(384)[:,None]/384;v=gf(v,2.5,mode=('nearest','wrap'))*np.clip(y*4,0,1)*np.clip((1-y)*3,0,1);o=step(v,.14,.03);t=step(v,.4,.03);u=step(gf(np.roll(v,-9,0),2)-v,.05,.03)*o;c=np.zeros(S+(3,))+np.array((132,132,138.));c=c+(t*34)[...,None]+(u*50)[...,None];save(c,o*(.34+.3*t),'cloud',60)
def poster():
    """the title picture's street, with nobody in it yet"""
    w,h=1380,672;hz=430;y=np.arange(h)[:,None]/hz;c=np.array((14,15,20))*(1-np.clip(y,0,1))[...,None]+np.array((66,60,62))*np.clip(y,0,1)[...,None];c=np.repeat(c,w,1)
    def over(n,x,yy,k,o=1.):
        nonlocal c
        i=Image.open(OUT+n+'.webp').convert('RGBA');i=i.resize((int(i.width*k),int(i.height*k)),Image.LANCZOS);t=Image.new('RGBA',(w,h));t.paste(i,(int(x),int(yy)));q=np.asarray(t).astype(float);m=q[...,3:]/255*o;c=c*(1-m)+q[...,:3]*m
    over('cloud',-60,-30,1.45,.5);over('far0',1050-1168*.98,hz-600*.98+30,.98)
    f=np.asarray(Image.open(OUT+'floor0.webp').convert('RGB')).astype(float);yy,xx=np.mgrid[hz+1:h,:w];z=430/(yy-hz);u=((xx-w/2)*z/430*1.9+2.5)/5*1024;v=(5-(z*1.25)%5)/5*1023;g=np.dstack([mc(f[...,i],(v,u),order=1,mode='wrap') for i in range(3)]);k=np.clip((z-1.6)/9,0,1)[...,None]**.8;c[hz+1:]=g*(1-k)*.8+np.array((58,56,60))*k
    X,Y=np.meshgrid(np.arange(w)/w-.5,np.arange(h)/h-.5);c*=np.clip(1.12-1.35*(X*X+Y*Y),0,1.1)[...,None];Image.fromarray(np.clip(c,0,255).astype('u1')).save(OUT+'poster.webp',quality=78,method=6);print('poster',os.path.getsize(OUT+'poster.webp')//1024,'KB')
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);pick=[int(x) for x in sys.argv[1:]] or range(7);o=dump();cloud()
    for pl in pick:
        sky(o['FAR',pl],pl);floor(pl)
    if 0 in pick:poster()
