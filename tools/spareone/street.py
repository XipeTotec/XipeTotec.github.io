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
def plate(name,w,h,col,edge,rivet=True,seed=1,paper=False):
    Y,X=np.mgrid[:h,:w].astype(F);wx,wy=nz(seed,h,w,16)*1.5,nz(seed+1,h,w,16)*1.5;x,y=X+wx,Y+wy;e=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y));c=np.zeros((h,w,3))+np.array(col,float);b=nz(seed+2,h,w,26)
    c*=(1+(.10*sat(b-.4,.1)-.12*sat(-b-.5,.1))*(.0 if paper else 1))[...,None];sc=sat(nz(seed+3,h,w,9,.8)+b*.3-2.2,.2);c+=(sc*18)[...,None];k=np.zeros((h,w))
    if not paper:
        chip=sat(nz(seed+4,h,w,4)+np.clip(1-e/26,0,1)*1.9-2.05,.12);c=c*(1-chip[...,None])+np.array((104,62,40.))*chip[...,None];ce=edt(chip>.5);k=np.maximum(k,sat(1.5-np.abs(ce-1),1)*(chip>.5)*.8);dr=sat(nz(seed+6,h,w,3,26)+np.clip(1-e/40,0,1)*.8-2.1,.15);c=c*(1-.3*dr)[...,None]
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
    for n in(sys.argv[1:] or 'road sky cloud light page stencil flare plates'.split()):
        if n=='plates':
            plate('plate',360,360,(46,56,54),5);plate('key',240,120,(62,70,62),4.4,False,20);plate('hot',240,120,(196,122,44),4.6,False,40);plate('paper',360,240,(206,194,160),4.2,False,60,True);plate('tag',180,84,(30,38,38),3.6,False,80)
        else:globals()[n]()
