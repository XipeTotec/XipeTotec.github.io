import re,json
t=open('strangers.txt').read();P=[]
def out(x):
    a=[y.strip() for y in x.split(' ~ ')];assert len(a)==3,a;c='';o=a[1];m=re.match(r'^([mdcl])>(.*)$',o)
    if m:c,o=m[1],m[2]
    assert re.fullmatch('[WHBPMLCFNRS]+',o),x;return [a[0],c,o,a[2]]
for b in re.split(r'^# ',t,flags=re.M)[1:]:
    L=b.strip().split('\n');h=[x.strip() for x in L[0].split(' | ')];R=[]
    for l in L[2:]:
        if l.startswith('-- '):R[-1][3].append(out(l[3:]))
        else:
            a=[x.strip() for x in l[2:].split(' ~ ')]
            if len(a)==2:
                c='';q=a[1];m=re.match(r'^([mdcl])>(.*)$',q)
                if m:c,q=m[1],m[2]
                R.append([a[0],c,q,[]])
            else:R.append(out(l[2:]))
    P.append([h[0],h[1],h[2].split(', '),L[1][2:],R])
F='../../spareone.html';s=open(F).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a));s=s.replace(a,b)
i=s.index('const PEOPLE=[');j=s.index(';\n',s.index('"philos"'));s=s[:i]+'const PEOPLE='+json.dumps(P,ensure_ascii=False,separators=(',',':')).replace('],["','],\n["')+s[j:]
s=re.sub(r'const ORDER=\[.*?\],PW',lambda m:'const ORDER='+json.dumps(json.load(open('ids.json')),separators=(',',':'))+',PW',s,count=1)
T={l.split('|')[0]:l.rstrip('\n').split('|')[1:] for l in open('cast.txt')}
i=s.index('const TRADE=');j=s.index(';\n',i);s=s[:i]+'const TRADE='+json.dumps(T,ensure_ascii=False,separators=(',',':')).replace('],"','],\n"')+s[j:]
open(F,'w').write(s)
