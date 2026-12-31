"""Five loops for Spare One?. Run from the repo root: python3 tools/spareone/places_music.py (numpy and ffmpeg)."""
import numpy as np,subprocess,sys,os
SR=44100;OUT=sys.argv[1] if len(sys.argv)>1 else 'music'
hz=lambda m:440*2**((m-69)/12)
def env(n,a,r):
    e=np.ones(n);A=min(n,int(a*SR));r=min(n,int(r*SR));e[:A]=np.linspace(0,1,A);e[n-r:]*=np.linspace(1,0,r);return e
class T:
    def __init__(s,sec,seed):s.n=int(sec*SR);s.d=np.zeros((2,s.n));s.w=np.zeros((2,s.n));s.R=np.random.default_rng(seed)
    def put(s,t,x,g=.2,pan=0,wet=.3):
        i=np.arange(int(t*SR),int(t*SR)+len(x))%s.n
        for c,p in((0,1-max(0,pan)),(1,1+min(0,pan))):s.d[c][i]+=x*g*p;s.w[c][i]+=x*g*p*wet
    def sq(s,m,d,duty=.5,vib=0,a=.005,r=.05,det=0):
        n=int(d*SR);t=np.arange(n)/SR;f=hz(m+det)*(1+vib*np.sin(t*34));p=np.cumsum(f)/SR%1;x=np.zeros(n)
        for k in range(1,14):
            if hz(m)*k<9000:x+=np.sin(2*np.pi*k*p)*np.sin(np.pi*k*duty)/k/(1+k*.12)
        return x*env(n,a,r)
    def pluck(s,m,d=1.6,b=.5):
        n=int(d*SR);t=np.arange(n)/SR;x=np.zeros(n)
        for k in range(1,16):
            if hz(m)*k<9500:x+=np.sin(2*np.pi*hz(m)*k*(1+.0002*k*k)*t+k)*np.exp(-t*(1.6+k*1.1))*(.9**k)*abs(np.sin(np.pi*k*(.13+b*.1)))
        return x*env(n,.002,.1)
    def pad(s,ms,d,br=5,a=1.2,r=1.6):
        n=int(d*SR);t=np.arange(n)/SR;x=np.zeros(n)
        for m in ms:
            for det in(-.07,.06):
                for k in range(1,br):x+=np.sin(2*np.pi*hz(m+det)*k*t+k*m)/k**1.4
        return x/len(ms)*env(n,a,r)
    def noise(s,d,lo,hi,dec=8,a=.001):
        n=int(d*SR);F=np.fft.rfftfreq(n,1/SR);X=np.fft.rfft(s.R.normal(0,1,n));X*=np.exp(-((np.log(np.maximum(F,1))-np.log((lo*hi)**.5))/np.log(hi/lo)*1.7)**2);x=np.fft.irfft(X,n);x/=abs(x).max()+1e-9;return x*np.exp(-np.arange(n)/SR*dec)*env(n,a,.01)
    def kick(s,f=48,d=.4,p=90):t=np.arange(int(d*SR))/SR;return np.sin(2*np.pi*(f*t+p/26*(1-np.exp(-t*26))/6.3*2))*np.exp(-t*8)*env(len(t),.001,.05)
    def bell(s,m,d=3,r=(1,2.76,5.4,8.9)):t=np.arange(int(d*SR))/SR;return sum(np.sin(2*np.pi*hz(m)*q*t)*np.exp(-t*(1.2+i*1.8))/(1+i) for i,q in enumerate(r))*env(len(t),.001,.1)
    def save(s,name,verb=2.6):
        n=int(verb*SR);o=[]
        for c in(0,1):
            ir=s.R.normal(0,1,n)*np.exp(-np.arange(n)/SR*5/verb);F=np.fft.rfftfreq(s.n,1/SR);I=np.zeros(s.n);I[:n]=ir/np.sqrt((ir**2).sum());o.append(s.d[c]+np.fft.irfft(np.fft.rfft(s.w[c])*np.fft.rfft(I)*np.exp(-F/3800),s.n)*1.1)
        x=np.array(o);x=np.tanh(x/np.percentile(abs(x),99.7)*.85)*.86
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-b:a','112k','-metadata','title='+name,'-metadata','artist=State Radio',f'{OUT}/{name}.mp3'],stdin=subprocess.PIPE);p.communicate((x.T*32767).astype('<i2').tobytes());print(name,round(s.n/SR),'s',os.path.getsize(f'{OUT}/{name}.mp3')//1024,'KB',round(20*np.log10(np.sqrt((x**2).mean())),1),'dB')
def boothill():
    b=60/72;bar=4*b;N=48;t=T(N*bar,1);C=[(38,'m'),(38,'m'),(34,'M'),(33,'M'),(38,'m'),(43,'m'),(34,'M'),(33,'M')]
    M=[[74,None,72,69],[70,69,67,65],[74,None,77,76],[73,None,None,69],[74,76,77,81],[79,77,74,None],[70,None,74,72],[73,69,None,None]]
    for i in range(N):
        r,q=C[i%8];ch=[r+12,r+12+(3 if q=='m' else 4),r+19,r+24];T0=i*bar;sec=i//8
        t.put(T0,t.pluck(r,3,.2),.5,0,.2);t.put(T0+2.5*b,t.pluck(r+7,2,.2),.35,0,.2)
        if sec not in(3,):[t.put(T0+k*b/2,t.pluck(ch[[0,2,1,3,2,1,3,2][k]]+0,1.8),.2,.35,.5) for k in range(8)]
        t.put(T0,t.pad([r+24,r+31],bar+1,4),.05,-.2,.8)
        if sec in(1,2,4,5):[t.put(T0+k*b,t.sq(m+(12 if sec==5 else 0),b*1.5,.5,.006,.09,.5),.085,-.25,.9) for k,m in enumerate(M[i%8]) if m]
        if sec in(2,3,5):[t.put(T0+k*b,t.noise(.16,1400,3000,30),.13,.5,.5) for k in(1,3)];t.put(T0,t.kick(44,.6),.4,0,.2)
        if i%8==7:t.put(T0+2*b,t.bell(50,5),.16,0,.9)
        if i%4==3:t.put(T0+b,t.noise(3,500,1300,1,.9),.05,-.6,.9)
    t.save('boot-hill',3.4)
def carnival():
    b=60/138;bar=3*b;N=128;t=T(N*bar,2);C=[45,45,52,52,50,45,52,45,41,41,48,48,50,50,52,52];q={45:'m',50:'m',41:'M',48:'M',52:'M'}
    M=[69,72,76,75,76,72, 71,74,77,76,74,71, 77,76,74,76,72,69, 68,71,76,69,None,None, 72,77,81,80,81,77, 79,76,72,71,72,76, 74,77,81,80,77,74, 76,75,76,68,71,76]
    for i in range(N):
        r=C[i%16];ch=[r+12,r+12+(3 if q[r]=='m' else 4),r+19];T0=i*bar;s=i//16;dr=(s==3 or s==7)
        w=.012*np.sin(i*.7)*(4 if dr else 1.5)
        t.put(T0,t.sq(r-12+(7 if i%2 else 0),b*.9,.5,0,.004,.2),.26,0,.15)
        for k in(1,2):[t.put(T0+k*b,t.sq(m,b*.4,.25,0,.004,.05,w*2),.075,.3,.4) for m in ch]
        if s not in(0,):
            for k in range(3):
                m=M[(i*3+k)%48]
                if m:m-=(2 if dr else 0);t.put(T0+k*b,t.sq(m+12*(s in(2,5,6)),b*.95,.5,.007,.01,.08,w*3),.12,-.2,.6);t.put(T0+k*b+.012,t.sq(m+12,b*.9,.13,.007,.01,.08,-w*3),.05,.4,.7)
        if s in(2,4,6):t.put(T0,t.kick(60,.25),.4,0,.1);[t.put(T0+k*b,t.noise(.09,3000,8000,40),.1,.2,.2) for k in(1,2)]
        if s in(5,6) and i%2==0:[t.put(T0+k*b/2,t.bell(ch[k%3]+36,1.2),.045,.6-.2*k,.8) for k in range(6)]
        if i%32==31:
            for k in range(5):t.put(T0+k*b*.36,t.noise(.22,500,1600,14),.13-.018*k,-.5,.9)
    t.save('the-carnival',1.8)
def mine():
    b=60/60;bar=4*b;N=36;t=T(N*bar,3)
    for i in range(N):
        T0=i*bar;r=[31,31,30,31,34,33,31,30,31][i%9]
        t.put(T0,t.pad([r,r+7,r+12.1],bar+2,7,1.5,2),.2,0,.5)
        if i>3:
            for k,m in enumerate([0,None,3,None,2,None,None,-1] if i%2 else [7,None,None,6,None,3,None,None]):
                if m is not None:t.put(T0+k*b/2,t.sq(r+36+m,b*1.4,.25,.003,.02,.9),.05,np.sin(i+k)*.6,1.4)
        for k,g in((0,1),(1.52,.6)):t.put(T0+k*b,t.bell(86+(i%3),.5,(1,1.51,2.3,3.1)),.05*g,.6,1.3)
        if i%2:t.put(T0+3*b,t.bell(84,.4,(1,1.51,2.3,3.1)),.03,-.7,1.5)
        t.put(T0+t.R.random()*3,t.noise(.05,1800,4200,60),.12,t.R.random()*2-1,1.6)
        if i>7:t.put(T0,t.kick(38,.9,50),.55,0,.3);t.put(T0+b*.34,t.kick(38,.7,40),.34,0,.3)
        if i%6==5:t.put(T0,t.noise(4,60,190,.8,.8),.35,0,.6)
        if i%12 in(8,9,10):t.put(T0,t.pad([r+36,r+39,r+42],bar+1,3,2,2),.06,-.4,1.5)
    t.save('the-mine',4.5)
def works():
    b=60/112;bar=4*b;N=76;t=T(N*bar,4);B=[36,36,36,39,36,36,34,35]
    for i in range(N):
        T0=i*bar;r=B[(i//2)%8];s=i//4
        for k in range(4):t.put(T0+k*b,t.kick(46,.3),.62,0,.06)
        if s>0:
            for k in range(16):
                if (k*5+i//2)%16<9:t.put(T0+k*b/4,t.sq(r+(12 if k%8==6 else 0)+(1 if k==14 and i%4==3 else 0),b*.22,.5-.03*(k%5),0,.002,.04),.17,0,.08)
        if s>1:t.put(T0+b,t.noise(.3,900,4000,14),.26,.1,.5);t.put(T0+3*b,t.noise(.3,900,4000,14),.26,.1,.5)
        if s%2:t.put(T0+2.75*b,t.noise(.7,2600,6500,5,.02),.13,-.6,.4)
        t.put(T0+(1.5 if i%2 else 3.5)*b,t.bell(62+(i%4),.8,(1,1.41,2.09,3.37)),.09,.6,.8)
        if s in(3,4,7,8,11,12,15,16):t.put(T0,t.pad([r+24,r+30,r+36],bar+.6,6,.1,.6),.12,-.3,.7)
        if s in(5,6,9,10,13,14,15,16):[t.put(T0+k*b,t.sq(r+36+m,b*.7,.12,.01,.005,.3),.07,.35,.8) for k,m in((0,0),(1.5,1),(2,-1),(3,6 if i%4==3 else 3))]
        if i%16==15:t.put(T0,t.noise(bar,300,900,.4,bar*.8),.2,0,.7)
    t.save('the-works',1.5)
def keeper():
    b=60/126;bar=4*b;N=68;t=T(N*bar,5);B=[33,33,34,33,33,36,34,32]
    for i in range(N):
        T0=i*bar;r=B[i%8];s=i//4
        for k in range(8):t.put(T0+k*b/2,t.pluck(r+(0 if k%2==0 else 12),.5,.2),.34,0,.15)
        for k in((0,1.5,2,3.5) if s>0 else(0,2)):t.put(T0+k*b,t.kick(50,.35),.55,0,.15)
        if s>1:
            for k in range(8):t.put(T0+k*b/2+(b/6 if k%2 else 0),t.noise(.06,4000,9000,50),.09,.4,.2)
            for k in(1,3):t.put(T0+k*b,t.noise(.22,700,3500,18),.28,-.1,.5)
        if s in(2,3,6,7,10,11,14,15):
            for k,m in enumerate([[0,None,3,7,6,None,3,None],[0,1,None,0,8,7,None,6]][i%2]):
                if m is not None:t.put(T0+k*b/2,t.pluck(r+36+m,1.2),.24,.3,.7)
        if s in(4,5,8,9,12,13,14,15):t.put(T0,t.sq(r+36+[0,3,1,-1][i%4],bar*.95,.5,.008,.05,.4),.09,-.3,.9)
        t.put(T0,t.pad([r+12,r+18],bar+.5,5,.4,.8),.09,0,.6)
        if i%8==0:t.put(T0,t.bell(57,4),.17,0,.9)
        if i%8==7:[t.put(T0+(3+k/4)*b,t.kick(70-k*7,.2),.5,0,.2) for k in range(4)]
    t.save('who-stands-in-the-road',1.7)
if __name__=='__main__':
    for f in(boothill,carnival,mine,works,keeper):f()
