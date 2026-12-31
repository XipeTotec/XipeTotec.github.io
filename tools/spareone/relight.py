"""Your hand, your body, the icons, whoever walks with you and what stands in the street, painted with the same light as portrait.py.
Run after changing parts.py or things.py: python3 relight.py (writes img/spare-{hand,body,icons,pals,things}.webp and prints the THING table)."""
import os
os.environ['SPARE_FULL']='1';os.environ.setdefault('SPARE_K','4')
import numpy as np
import portrait as p
p.FULL=False
p.FLESH|={'cold','hot','pale'};p.HARD|={'bonec','boneh','nail'}
import horror as h,sculpt
h.eye=p.eye
import parts,things
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
K=p.K;OUT='../../img/'
class C(parts.C):
    dirt=.55;prop=0
    def eye(s,x,y,r,iris=(196,40,30),look=(0,0)):X,Y=s.P(x,y);s.f.lay(('eye',X,Y,r*s.k,iris,(look[0]*s.k,look[1]*s.k)))
    def crop(s,w,hh):
        f=s.f;by={}
        for x,y,c,n in f.acc:by.setdefault((n,tuple(c)),[]).append((x,y))
        f.px=[(n,q,c) for (n,c),q in by.items()];f.acc=[];sculpt.STATE.update(ward=1.,wear=1.,prop=s.prop);im,al=sculpt.light(f,False);g=(im@(.3,.59,.11))[...,None];im=(g+(im-g)*(1-.22*s.dirt))*(1-.24*s.dirt)
        return Image.fromarray(np.dstack([np.clip(im,0,255),al*255]).astype('u1')).crop((0,0,int(w*s.k*K),int(hh*s.k*K)))
parts.C=things.C=C
parts.new=lambda:_new()
def _new():f=p.Fig();f.acc=[];return f
def sheet(items,w,hh,cols,name,size,q=80):
    o=Image.new('RGBA',(cols*size[0],-(-len(items)//cols)*size[1]))
    for i,c in enumerate(items):o.paste(c.crop(w,hh).resize(size,Image.LANCZOS),(i%cols*size[0],i//cols*size[1]))
    o.save(OUT+name+'.webp',quality=q,method=6,alpha_quality=90);print(name,o.size,os.path.getsize(OUT+name+'.webp')//1024,'KB',flush=True)
if __name__=='__main__':
    P=parts;C.dirt=.9
    sheet([P.hand(a,b,f) for b in(0,1) for a in(0,1) for f in(0,1)]+[P.hpow(q) for q in P.POW],*P.HB,6,'spare-hand',(400,560))
    C.dirt=.6;sheet([P.body(q) for q in P.BODY],*P.BB,7,'spare-body',(342,459))
    C.dirt=.2;sheet([P.icon(q) for q in P.IC],24,24,9,'spare-icons',(96,96),86)
    C.dirt=.8;sheet([P.pal(q) for q in P.PALS],*P.PB,5,'spare-pals',(480,608))
    C.dirt=1.;C.prop=1;S=things.S;im={}
    for n in S:
        i=things.draw(n);w,hh,_,_,px=S[n];im[n]=i.resize((w*px*2,hh*px*2),Image.LANCZOS)
    x=y=row=0;T={};W=2048
    for n in sorted(S,key=lambda n:-im[n].height):
        i=im[n]
        if x+i.width>W:x=0;y+=row+4;row=0
        T[n]=(x,y,i.width,i.height);x+=i.width+4;row=max(row,i.height)
    o=Image.new('RGBA',(W,y+row))
    for n,(a,b,_,_) in T.items():o.paste(im[n],(a,b))
    o.save(OUT+'spare-things.webp',quality=80,method=6,alpha_quality=90);print('spare-things',o.size,os.path.getsize(OUT+'spare-things.webp')//1024,'KB')
    print('const THING={'+','.join(f"{n}:[{a},{b},{w},{hh},{S[n][3]*S[n][4]*2},{S[n][2]*S[n][4]*2}]" for n,(a,b,w,hh) in T.items())+'};')
