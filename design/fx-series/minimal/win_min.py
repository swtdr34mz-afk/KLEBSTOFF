import cairocffi as C, numpy as np, cv2, math, random, sys
from spec import *
from grid import WIN
S=150
def mix(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
class Cv:
    def __init__(s,w,h,bg0,bg1):
        s.w,s.h=int(w*S),int(h*S); s.A=100*w/h; s.k=s.h/100
        y=np.linspace(0,1,s.h)[:,None,None]; s.im=(np.array(bg0)*(1-y)+np.array(bg1)*y)*np.ones((s.h,s.w,3)); s.im=s.im.astype(np.float32)
    def lay(s,f,glow=0,add=False,op=1,blur=0):
        su=C.ImageSurface(C.FORMAT_ARGB32,s.w,s.h); c=C.Context(su); c.scale(s.k,s.k); c.set_line_cap(1); c.set_line_join(1); f(c); su.flush()
        a=np.frombuffer(su.get_data(),np.uint8).reshape(s.h,su.get_stride()//4,4)[:,:s.w].astype(np.float32)/255
        rgb=a[...,2::-1]; al=a[...,3:]
        if blur: q=cv2.GaussianBlur(np.dstack([rgb,al]),(0,0),blur*s.k); rgb,al=q[...,:3],q[...,3:]
        if glow:
            sm=cv2.resize(rgb,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
            for sg,g in ((.7,.55),(2.2,.42),(6,.34),(15,.22)):
                b=cv2.resize(cv2.GaussianBlur(sm,(0,0),sg*s.k/4),(s.w,s.h),interpolation=cv2.INTER_LINEAR); s.im=1-(1-np.clip(s.im,0,1))*(1-np.clip(b*g*glow,0,1))
        if add: s.im=1-(1-np.clip(s.im,0,1))*(1-np.clip(rgb*op,0,1))
        else: s.im=s.im*(1-al*op)+rgb*op
    def crt(s,a,mono,no,round_):
        im=np.clip(s.im,0,1); l=(im@np.array([.3,.55,.15],np.float32))[...,None]; a=np.array(a); lo=a*.42+np.array([0,.015,.03]); 
        d=np.where(l<.5,(lo*(l/.25) if False else a*l*1.55),a*.775*(1-(l-.5)*2)+(a*.25+.75)*((l-.5)*2)); im=im*(1-mono)+d*mono
        yy,xx=np.mgrid[0:s.h,0:s.w]; hz=np.exp(-((yy/s.h-1.0)/.55)**2)[...,None]*a*.085+np.array([.004,.012,.016]); im=1-(1-np.clip(im,0,1))*(1-hz)
        rn=np.random.default_rng(no); sh=np.zeros(s.h,int)
        for _ in range(0): y0=rn.integers(0,s.h-20); sh[y0:y0+rn.integers(2,9)]=rn.integers(-6,7)
        for y in np.nonzero(sh)[0]: im[y]=np.roll(im[y],sh[y],0)
        f=2; r=np.roll(im[...,0],f,1); b=np.roll(im[...,2],-f,1); im[...,0]=im[...,0]*.35+r*.65; im[...,2]=im[...,2]*.35+b*.65
        p=5; sc=.91+.09*np.cos(yy/p*2*math.pi)[...,None]; im=im*(sc+.10*im)
        roll=1+.10*np.exp(-((yy/s.h-.37)/.07)**2)[...,None]; s.im=(im*roll).astype(np.float32)
        if False:
            A=s.A
            def br(c):
                for X,Y,u,w in ((2.2,2.6,1,1),(A-2.2,2.6,-1,1),(2.2,97.4,1,-1),(A-2.2,97.4,-1,-1)): line(c,[(X+u*4,Y),(X,Y),(X,Y+w*4)],.5,W,.55)
            s.lay(br)
    def save(s,path):
        r=np.random.default_rng(1).normal(0,.006,(s.h,s.w,1)); yy,xx=np.mgrid[0:s.h,0:s.w]
        v=1-.38*np.clip(np.hypot((xx/s.w-.5)*1.7,(yy/s.h-.5)*1.7)-.45,0,1)[...,None]
        cv2.imwrite(path,(np.clip(s.im*v*1.08+r,0,1)[...,::-1]*255).astype(np.uint8))
def txt(c,t,x,y,sz,font='Chakra Petch Medium',col=(1,1,1),a=1,al=0,b=0):
    c.select_font_face(font,0,b); c.set_font_size(sz); e=c.text_extents(t); c.set_source_rgba(*col,a); c.move_to(x-e[4]*al,y); c.show_text(t)
def line(c,pts,w,col,a=1):
    c.set_source_rgba(*col,a); c.set_line_width(w); c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; c.stroke()
def rr(c,x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def grad(c,x0,y0,x1,y1,st):
    g=C.LinearGradient(x0,y0,x1,y1); [g.add_color_stop_rgba(o,*q) for o,q in st]; c.set_source(g)
def rad(c,x,y,r,st,fx=None,fy=None):
    g=C.RadialGradient(fx or x,fy or y,0,x,y,r); [g.add_color_stop_rgba(o,*q) for o,q in st]; c.set_source(g)
def spec(n,seed=3,tilt=.55):
    rn=np.random.default_rng(seed); x=np.linspace(0,1,n); y=.62-.45*x**1.3+.10*np.exp(-((x-.13)/.06)**2)
    for _ in range(16): y+=rn.uniform(-.05,.085)*np.exp(-((x-rn.uniform(.03,.97))/rn.uniform(.012,.05))**2)
    y+=cv2.GaussianBlur(rn.normal(0,.09,n).reshape(1,-1),(0,0),2).ravel()*.6; return x,np.clip(y,.02,1)
def freqs(c,A,y,col,x0=0,x1=None):
    x1=x1 or A
    for f,t in ((50,'50'),(100,'100'),(200,'200'),(500,'500'),(1000,'1k'),(2000,'2k'),(5000,'5k'),(10000,'10k')): txt(c,t,x0+(x1-x0)*math.log(f/20)/math.log(1000),y,4.2,col=col,a=.65,al=.5)
W=(1,1,1)
def klebstoff(v,a):
    A=v.A; hi=mix(a,W,.55)
    def strands(c):
        rn=random.Random(4)
        yT,yB=26,70
        for i in range(24):
            x=5+(A-10)*i/23+rn.uniform(-4,4); w=rn.choice((.9,1.3,2,3.4,5.5,7)); n=w*rn.uniform(.07,.30); d=rn.uniform(-3,3)
            c.move_to(x-w*1.9,yT); c.curve_to(x-w*.6,yT+7,x-n+d,yT+13,x-n+d,(yT+yB)/2); c.curve_to(x-n+d,yB-13,x-w*.6,yB-7,x-w*1.9,yB); c.line_to(x+w*1.9,yB)
            c.curve_to(x+w*.6,yB-7,x+n+d,yB-13,x+n+d,(yT+yB)/2); c.curve_to(x+n+d,yT+13,x+w*.6,yT+7,x+w*1.9,yT); c.close_path()
            grad(c,0,yT,0,yB,((0,(*mix(a,(.35,.12,0),.25),1)),(.45,(*hi,1)),(1,(*mix(a,(.35,.12,0),.35),1)))); c.fill()
        c.rectangle(0,yT-3,A,4.5); c.set_source_rgba(*a,1); c.fill(); c.rectangle(0,yB-1.5,A,4.5); c.fill()
    v.lay(strands,glow=.55)
    def shine(c):
        rn=random.Random(4)
        for i in range(24):
            x=5+(A-10)*i/23+rn.uniform(-4,4); w=rn.choice((.9,1.3,2,3.4,5.5,7)); rn.uniform(0,1); d=rn.uniform(-3,3); line(c,[(x-w*.22+d*.7,33),(x-w*.10+d,48),(x-w*.22+d*.7,63)],.5,W,.75)
    v.lay(shine,add=True)
    def plates(c):
        for y0,y1 in ((0,24),(72,100)):
            c.rectangle(0,y0,A,y1-y0); grad(c,0,y0,0,y1,((0,(.10,.10,.105,1)),(1,(.055,.055,.06,1)))); c.fill(); line(c,[(0,24 if y0==0 else 72),(A,24 if y0==0 else 72)],.6,hi,.8)
    v.lay(plates)
    def ui(c):
        txt(c,'GAIN REDUCTION',7,14,6,col=a); txt(c,'-4.2 dB',A-7,15,9,col=hi,al=1)
        for i in range(41):
            x=8+(A-16)*i/40; big=i%8==0; line(c,[(x,77),(x,82 if big else 79.5)],.6,a,.9 if big else .45)
            if big: txt(c,str(i//2),x,91,6,col=a,al=.5)
        c.set_source_rgba(*hi,1); x=8+(A-16)*8.4/40; c.move_to(x,75.5); c.line_to(x-2.6,71); c.line_to(x+2.6,71); c.fill()
    v.lay(ui,glow=.6)
def fettnapf(v,a):
    A=v.A; hi=mix(a,W,.6)
    v.lay(lambda c:(rad(c,A*.3,60,70,((0,(.30,.13,.03,1)),(1,(.04,.025,.015,1)))),c.paint()))
    for i in range(2):
        X=A*(.17+.24*i)
        def tube(c):
            c.move_to(X-13,92); c.line_to(X-13,34); c.curve_to(X-13,18,X-5,17,X-2.5,8); c.curve_to(X-1,5,X+1,5,X+2.5,8); c.curve_to(X+5,17,X+13,18,X+13,34); c.line_to(X+13,92); c.close_path()
            grad(c,X-13,0,X+13,0,((0,(.9,.7,.5,.34)),(.16,(.5,.3,.2,.07)),(.8,(.4,.2,.1,.05)),(1,(.95,.75,.55,.3)))); c.fill_preserve(); c.set_source_rgba(1,.8,.6,.35); c.set_line_width(.5); c.stroke()
        def guts(c):
            c.rectangle(X-8,36,16,44); grad(c,X-8,0,X+8,0,((0,(.05,.045,.04,1)),(.3,(.21,.19,.17,1)),(.6,(.10,.09,.08,1)),(1,(.03,.03,.03,1)))); c.fill()
            for y in (34,79): c.rectangle(X-10,y,20,2.4); c.set_source_rgba(.62,.58,.52,.75); c.fill()
            for k in range(6): line(c,[(X-8,42+k*6),(X+8,42+k*6)],.35,(0,0,0),.6)
        v.lay(guts)
        def heat(c):
            for d in (-3.2,3.2): line(c,[(X+d,37),(X+d,78)],1.1,hi,1)
            line(c,[(X-5,83),(X-2,87),(X+2,83),(X+5,87)],1.3,hi,1)
        v.lay(heat,glow=1.5); v.lay(tube); v.lay(lambda c:line(c,[(X-9.5,36),(X-9.7,74)],1.3,W,.4),blur=.5)
        v.lay(lambda c:(c.rectangle(X-15,90,30,10),grad(c,X-15,0,X+15,0,((0,(.03,.03,.03,1)),(.35,(.16,.14,.12,1)),(1,(.02,.02,.02,1)))),c.fill()))
    x0=A*.58; x1=A-8
    def curve(c):
        P=[]
        for i in range(160):
            t=i/159; y=58-19*math.exp(-((t-.2)/.11)**2)+9*math.exp(-((t-.36)/.06)**2)-7*(1/(1+math.exp(-(t-.82)*18)))+30*max(0,(.09-t)/.09)**2; P.append((x0+(x1-x0)*t,y))
        c.move_to(x0,80); [c.line_to(*q) for q in P]; c.line_to(x1,80); c.close_path(); grad(c,0,35,0,80,((0,(*a,.5)),(1,(*a,.02)))); c.fill(); line(c,P,1.3,hi)
    def ui(c):
        for i in range(5): line(c,[(x0,30+i*12.5),(x1,30+i*12.5)],.25,a,.35)
        txt(c,'IRON + TUBE',x0,17,6,col=a); txt(c,'+5.8 dB',x1,17,8,col=hi,al=1); freqs_=(('60',.18),('250',.42),('1k',.6),('8k',.88)); [txt(c,t,x0+(x1-x0)*q,90,5,col=a,al=.5) for t,q in freqs_]
    v.lay(ui,glow=.4); v.lay(curve,glow=1)
def hellseher(v,a):
    A=v.A; hi=mix(a,W,.6); rn=np.random.default_rng(2)
    v.lay(lambda c:(rad(c,50,58,56,((0,(.30,.18,.52,1)),(.5,(.13,.07,.26,1)),(1,(.03,.015,.07,1)))),c.paint()))
    n=np.zeros((v.h,v.w),np.float32)
    for o,(s,g) in enumerate(((26,1),(11,.55),(5,.3))): q=cv2.GaussianBlur(rn.normal(0,1,(v.h,v.w)).astype(np.float32),(0,0),s*v.k*.6); n+=q/q.std()*g
    yy,xx=np.mgrid[0:v.h,0:v.w].astype(np.float32); dx,dy=xx-v.w/2,yy-v.h/2; rr_=np.hypot(dx,dy)/v.w; th=3.2*np.exp(-rr_*4.5); sw=cv2.remap(n,(v.w/2+dx*np.cos(th)-dy*np.sin(th)).astype(np.float32),(v.h/2+dx*np.sin(th)+dy*np.cos(th)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); fog=np.clip(.5+.28*sw*.9,0,1)[...,None]**2.4; v.im=1-(1-v.im)*(1-fog*np.array(a)*.26)
    x,y=spec(220,7); y2=.36-.12*x+0*y
    P=[(13+74*t,84-62*q) for t,q in zip(x,y)]; Q=[(13+74*t,66-10*math.sin(t*3.0)-3*math.sin(t*9)) for t in x]
    def bars(c):
        for i in range(0,220,4):
            t=x[i]; X=13+74*t; k=math.sqrt(max(0,1-((X-50)/43)**2)); yy=84-(62*y[i])*k**.5; line(c,[(X,84),(X,yy)],.85,mix(a,W,.2),.55)
    v.lay(bars,glow=.5); v.lay(lambda c:line(c,Q,1.3,hi),glow=1.6)
    def dots(c):
        for t in (.16,.4,.63,.84): i=int(t*219); c.arc(*Q[i],1.9,0,7); c.set_source_rgba(1,1,1,1); c.fill()
    v.lay(dots,glow=1.3); v.lay(lambda c:(txt(c,'LISTENING',50,27,5.2,col=hi,al=.5),txt(c,'184 MOVES / SEC',50,93,3.7,col=hi,a=.8,al=.5)),glow=.6)
    v.lay(lambda c:(c.save(),c.translate(32,20),c.rotate(-.6),c.scale(1,.42),c.arc(0,0,15,0,7),grad(c,0,-15,0,15,((0,(1,1,1,.55)),(1,(1,1,1,0)))),c.fill(),c.restore()),blur=1.6)
def zahnarzt(v,a):
    A=v.A; hi=mix(a,W,.6); x,y=spec(900,11); red=mix(a,W,.75); X=8+(A-16)*x; base=.62-.45*x**1.3
    pk=[(.18,.17),(.33,.13),(.47,.24),(.61,.17),(.74,.27),(.86,.15)]; t=base*.72+.08+(y-base)*.4
    for m,g in pk: t+=g*np.exp(-np.abs((x-m)/.0085)**1.25)
    lim=cv2.GaussianBlur((base*.72+.14).reshape(1,-1),(0,0),20).ravel(); Y=88-82*t; L=88-82*np.minimum(t,lim)
    def grid(c):
        for i in range(1,6): line(c,[(8,8+i*13.5),(A-8,8+i*13.5)],.2,a,.25)
        freqs(c,A,96.5,a,8,A-8)
    v.lay(grid)
    def body(c): c.move_to(8,89); [c.line_to(*q) for q in zip(X,L)]; c.line_to(A-8,89); c.close_path(); grad(c,0,25,0,89,((0,(*a,.75)),(1,(*a,.05)))); c.fill()
    v.lay(body,glow=.4)
    def cut(c):
        c.move_to(X[0],L[0]); [c.line_to(*q) for q in zip(X,L)]; [c.line_to(*q) for q in list(zip(X,np.minimum(Y,L)))[::-1]]; c.close_path(); c.set_source_rgba(1,1,1,.95); c.fill()
    v.lay(cut,glow=.9); v.lay(lambda c:line(c,list(zip(X,L)),.7,hi),glow=.8)
    def drill(c):
        for m,g in pk:
            i=int(m*899); xx=X[i]; yy=Y[i]-2
            c.rectangle(xx-1.7,-1,3.4,max(2,yy-15)); grad(c,xx-1.7,0,xx+1.7,0,((0,(.20,.22,.22,1)),(.35,(.92,.95,.95,1)),(.6,(.45,.48,.48,1)),(1,(.12,.13,.13,1)))); c.fill()
            c.rectangle(xx-.8,yy-16.2,1.6,8); c.set_source_rgba(.7,.73,.73,1); c.fill(); c.move_to(xx-1.5,yy-9); c.line_to(xx+1.5,yy-9); c.line_to(xx,yy); c.close_path(); c.set_source_rgba(.88,.92,.91,1); c.fill()
            for q in range(3): line(c,[(xx-1.3+q*.35,yy-7.6+q*2),(xx+1.3-q*.35,yy-8.6+q*2)],.3,(.2,.25,.25))
    v.lay(drill); v.lay(lambda c:[txt(c,'-%.1f'%(g*34),X[int(m*899)]+3.4,Y[int(m*899)]-8,4.6,col=hi) for m,g in pk],glow=.5)
def bandsalat(v,a):
    A=v.A; hi=mix(a,W,.5)
    v.lay(lambda c:(grad(c,0,0,0,100,((0,(.10,.06,.04,1)),(1,(.05,.03,.02,1)))),c.paint()))
    r1,r2=A*.24,A*.76
    def reels(c):
        for X,R in ((r1,37),(r2,25)):
            c.arc(X,50,R,0,7); rad(c,X,50,R,((0,(.10,.055,.03,1)),(.75,(.19,.105,.06,1)),(1,(.13,.07,.04,1)))); c.fill()
            for k in range(int(R/1.1)): c.arc(X,50,12+k*(R-12)/(R/1.1),0,7); c.set_source_rgba(.9,.6,.35,.05+.05*(k%3==0)); c.set_line_width(.25); c.stroke()
            c.arc(X,50,12,0,7); c.set_source_rgba(.86,.80,.70,1); c.fill(); c.arc(X,50,7,0,7); c.set_source_rgba(.05,.03,.02,1); c.fill()
            for k in range(6):
                t=k*math.pi/3+.3; line(c,[(X+7*math.cos(t),50+7*math.sin(t)),(X+4.6*math.cos(t),50+4.6*math.sin(t))],2.1,(.86,.80,.70))
    v.lay(reels)
    rn=np.random.default_rng(9)
    for j in range(7):
        n=9; px=[r1+24+rn.uniform(-3,6)]+list(np.linspace(r1+42,r2-32,n)+rn.uniform(-17,17,n))+[r2-18]; py=[72+rn.uniform(-8,6)]+list(50+rn.uniform(-38,38,n))+[35+rn.uniform(0,26)]
        t=np.linspace(0,1,len(px)); from scipy.interpolate import CubicSpline as Q; tt=np.linspace(0,1,500); xs,ys=Q(t,px)(tt),Q(t,py)(tt); pts=list(zip(xs,ys)); w=2.5
        v.lay(lambda c:line(c,[(p+.8,q+1.5) for p,q in pts],w,(0,0,0),.55),blur=.8); 
        def tape(c):
            for i in range(0,498):
                an=math.sin(i*.05+j*1.7); s=.5+.5*an; line(c,[pts[i],pts[i+1]],w*(.45+.55*abs(math.cos(i*.021+j))),mix((.16,.085,.045),(.62,.36,.20),s**3))
        v.lay(tape); v.lay(lambda c:line(c,[(p,q-.7) for p,q in pts],.3,hi,.35))
    v.lay(lambda c:(rr(c,A/2-24,4,48,13,2),c.set_source_rgba(.03,.02,.015,.9),c.fill(),txt(c,'SPEED 96.4 %',A/2,13,7,col=hi,al=.5)),glow=.35)
    v.lay(lambda c:txt(c,'DROPOUT',A/2,95,5,col=a,al=.5),glow=.5)
def wachhund(v,a):
    A=v.A; hi=mix(a,W,.45)
    v.lay(lambda c:(rad(c,A/2,36,A*.42,((0,(.17,.02,.015,1)),(1,(.02,.01,.01,1)))),c.paint()))
    def head(c):
        X=A/2; c.set_source_rgba(.012,.008,.008,1)
        c.move_to(X-36,60); c.line_to(X-42,-2); c.line_to(X-22,17); c.curve_to(X-10,11,X+10,11,X+22,17); c.line_to(X+42,-2); c.line_to(X+36,60); c.line_to(X+22,101); c.line_to(X-22,101); c.close_path(); c.fill()
    v.lay(head,blur=.5); v.lay(lambda c:[line(c,p_,.5,a,.5) for p_ in ([(A/2-37,52),(A/2-42,-2),(A/2-22,17),(A/2-14,14),(A/2,12.8),(A/2+14,14),(A/2+22,17),(A/2+42,-2),(A/2+37,52)],)],glow=.6)
    def eyes(c):
        for s in (-1,1):
            X=A/2+s*17; c.move_to(X-s*8,41); c.curve_to(X-s*2,32,X+s*5,30,X+s*9,29); c.curve_to(X+s*7,38,X,42,X-s*8,41); c.close_path(); c.set_source_rgba(*hi,1); c.fill()
    v.lay(eyes,glow=2.0); v.lay(lambda c:[(c.save(),c.translate(A/2+s*17.5,35.5),c.scale(.32,1),c.arc(0,0,4,0,7),c.set_source_rgba(.1,0,0,1),c.fill(),c.restore()) for s in (-1,1)])
    x=np.linspace(0,1,700)
    def res(f,q,g): return g/np.sqrt((1-(x/f)**2)**2+(x/(f*q))**2)
    def teeth(up,seed):
        rn=np.random.default_rng(seed); n=19; pts=[]
        for i in range(n): 
            X=6+(A-12)*i/n; w=(A-12)/n; h=(9+7*abs(math.sin(i*1.35+.6))+rn.uniform(0,2))*(1.28 if i in (5,13) else .85); pts+= [(X,0),(X+w*.42,h),(X+w*.58,h*.96),(X+w*.94,0)]
        return pts
    up=[(p,56+q) for p,q in teeth(1,1)]; dn=[(p,92-q*.75) for p,q in teeth(0,5)]
    v.lay(lambda c:line(c,up,1.1,hi),glow=1.3); v.lay(lambda c:line(c,dn,.8,a,.85),glow=.8)
    v.lay(lambda c:(txt(c,'LOW 120',7,12,5.5,col=a),txt(c,'BAND 880',7,21,5.5,col=a),txt(c,'HIGH 4k2',A-7,12,5.5,col=a,al=1),txt(c,'ENV 71',A-7,21,5.5,col=a,al=1)),glow=.5)
def blutdruck(v,a):
    v.lay(lambda c:(rad(c,50,45,60,((0,(.17,.10,.03,1)),(.6,(.07,.042,.018,1)),(1,(.015,.012,.01,1)))),c.paint())); ink=mix(a,W,.45); red=a
    def an(q): return math.radians(135+270*q)
    def face(c):
        for i in range(61):
            t=an(i/60); b=i%6==0; r=41; c.set_source_rgba(*(red if i>=42 else ink),1); c.set_line_width(.9 if b else .35); c.move_to(50+r*math.cos(t),50+r*math.sin(t)); c.line_to(50+(r-(5.5 if b else 3))*math.cos(t),50+(r-(5.5 if b else 3))*math.sin(t)); c.stroke()
            if b: txt(c,str(int(i/60*20)),50+30*math.cos(t),52.2+30*math.sin(t),6.2,'Chakra Petch SemiBold',red if i>=42 else ink,al=.5)
        c.new_path(); c.arc(50,50,42.6,an(.7),an(1)); c.set_source_rgba(*red,1); c.set_line_width(1.6); c.stroke()
        txt(c,'dB REDUCTION',50,68.5,3.8,'Chakra Petch SemiBold',ink,al=.5)
        P=[(24,82),(38,82),(41,79),(44,82),(47,82),(49,85),(52,70.5),(55,89),(57,82),(62,82),(65,78.5),(68,82),(76,82)]; line(c,P,.9,red)
        txt(c,'ALL BUTTONS IN',50,94,3.3,'Chakra Petch SemiBold',ink,.8,al=.5)
    v.lay(face,glow=.75); t=an(.44)
    def nd(c,dx=0,dy=0,col=(1,.93,.8),al=1):
        c.save(); c.translate(50+dx,50+dy); c.rotate(t); c.move_to(-11,-1.5); c.line_to(39,-.35); c.line_to(39,.35); c.line_to(-11,1.5); c.close_path(); c.set_source_rgba(*col,al); c.fill(); c.restore(); c.arc(50+dx,50+dy,4.6,0,7); c.fill()
    v.lay(lambda c:nd(c,1.4,2.4,(0,0,0),.42),blur=.9); v.lay(nd,glow=.9); v.lay(lambda c:(c.arc(50,50,3,0,7),rad(c,49,49,4,((0,(.6,.55,.5,1)),(1,(.12,.1,.1,1)))),c.fill()))
def schlafwagen(v,a):
    A=v.A; hi=mix(a,W,.5); rn=random.Random(8)
    v.lay(lambda c:(grad(c,0,0,0,70,((0,(.03,.025,.03,1)),(.6,(.24,.11,.04,1)),(1,(.55,.27,.08,1)))),c.paint()))
    def stars(c):
        for _ in range(170): c.arc(rn.uniform(0,A),rn.uniform(0,45),rn.uniform(.08,.33),0,7); c.set_source_rgba(.9,.93,1,rn.uniform(.2,.9)); c.fill()
    mx=A*.70
    v.lay(lambda c:(c.arc(mx,25,9.5,0,7),rad(c,mx,25,9.5,((0,(1,.80,.45,.9)),(.8,(1,.62,.25,.8)),(1,(.9,.5,.2,.6)))),c.fill()),glow=1.1)
    v.lay(lambda c:[(c.arc(mx+x,25+y,r,0,7),c.set_source_rgba(.65,.58,.48,.35),c.fill()) for x,y,r in ((-3,-2,2.2),(3,3,1.7),(2,-4,1.1),(-2,4.5,1.2))],blur=.4)
    for k,(b,mn,mx_,col,wd) in enumerate(((88,18,46,(.17,.085,.035),7),(94,14,40,(.075,.042,.022),10),(101,10,30,(.018,.013,.012),13))):
        bl=[]; x=-4
        while x<A+4: w=rn.uniform(.5,1.2)*wd; bl.append((x,w,rn.uniform(mn,mx_)*(1.25 if rn.random()<.14 else .8))); x+=w+rn.uniform(-.5,1.2)
        def city(c):
            c.set_source_rgba(*col,1)
            for x,w,h in bl:
                c.rectangle(x,b-h,w,h+20); c.fill()
                if int(x*7)%3==0: c.rectangle(x+w*.2,b-h-3,w*.6,4); c.fill(); c.rectangle(x+w*.48,b-h-9,.35,8); c.fill()
        v.lay(city,blur=(.35,.2,.1)[k])
        def lights(c):
            for x,w,h in bl:
                for q in range(int(w*h/(9,6,5)[k])):
                    if rn.random()<.42: c.rectangle(x+rn.randrange(1,max(2,int(w/1.1)))*1.1,b-h+2+rn.randrange(0,max(1,int(h/1.7)))*1.7,.55,.75); c.set_source_rgba(*mix(a,W,rn.uniform(0,.6)),rn.uniform(.25,.95)); c.fill()
        v.lay(lights,glow=(.5,.8,1.0)[k])
        v.lay(lambda c:(grad(c,0,b-44,0,b+6,((0,(.8,.42,.12,0)),(1,(.8,.42,.12,.22)))),c.paint()),op=(1,.8,.3)[k],blur=1)
    v.lay(lambda c:(rr(c,A*.86,52,6,24,1),c.set_source_rgba(*a,1),c.set_line_width(.7),c.stroke(),[(c.rectangle(A*.86+1.5,55+q*5,3,2.6),c.fill()) for q in range(4)]),glow=1.4)
    # the optical cell: reading lamp reflected in the pane, with the scale
    def sc(c):
        X,Y=A*.27,71; R=50
        for i in range(25):
            t=math.radians(-145+110*i/24); b=i%4==0; line(c,[(X+R*math.cos(t),Y+R*math.sin(t)),(X+(R+(4.5 if b else 2.4))*math.cos(t),Y+(R+(4.5 if b else 2.4))*math.sin(t))],.6,hi,.95 if b else .55)
            if b: txt(c,['20','10','7','5','3','1','0'][i//4],X+(R+9)*math.cos(t),Y+(R+9)*math.sin(t)+2,5.6,'Chakra Petch SemiBold',hi,al=.5)
        t=math.radians(-72); line(c,[(X+21*math.cos(t),Y+21*math.sin(t)),(X+(R+1)*math.cos(t),Y+(R+1)*math.sin(t))],.9,W); txt(c,'GAIN REDUCTION',X,Y-9,4.6,'Chakra Petch SemiBold',hi,.95,al=.5)
    v.lay(lambda c:(rr(c,A*.27-25,57.2,50,6.6,1.5),c.set_source_rgba(.03,.018,.01,.88),c.fill())); v.lay(sc,glow=1.0)
def gewaltenteilung(v,a):
    A=v.A; hi=mix(a,W,.6)
    v.lay(lambda c:(grad(c,0,0,0,100,((0,(.035,.05,.075,1)),(1,(.015,.02,.03,1)))),c.paint()))
    vals=((.62,-5.1,2.0,'LOW','20 - 160 Hz'),(.80,-2.4,3.8,'MID','160 - 2.8 kHz'),(.52,-6.7,4.9,'HIGH','2.8 - 20 kHz'))
    for i,(h,dn,up,nm,rg) in enumerate(vals):
        X=A*(.18+.32*i); w=19
        def pil(c):
            c.move_to(X-w*1.5,6); c.line_to(X+w*1.5,6); c.line_to(X+w*1.3,10); c.line_to(X-w*1.3,10); c.close_path(); c.set_source_rgba(.34,.40,.47,1); c.fill()
            for q in (-1,1): c.arc(X+q*w*1.02,13.4,3.9,0,7); c.set_source_rgba(.29,.35,.42,1); c.fill(); c.arc(X+q*w*1.02,13.4,1.7,0,7); c.set_source_rgba(.08,.1,.13,1); c.fill()
            c.rectangle(X-w,10,2*w,4); c.set_source_rgba(.24,.29,.35,1); c.fill()
            for k in range(9):
                x=X-w+2*w*k/9; f=2*w/9; c.rectangle(x,17,f,64); s=.55+.45*math.sin(math.pi*(k+.5)/9); grad(c,x,0,x+f,0,((0,(.03*s,.045*s,.06*s,1)),(.5,(.17*s,.21*s,.26*s,1)),(1,(.03*s,.04*s,.055*s,1)))); c.fill()
            for q,(y,e) in enumerate(((81,1.12),(84,1.3))): c.rectangle(X-w*e,y,2*w*e,3); c.set_source_rgba(.27+q*.04,.32+q*.04,.38+q*.04,1); c.fill()
        v.lay(pil)
        top=81-64*h
        def fill(c):
            for k in range(9):
                x=X-w+2*w*k/9; f=2*w/9; c.rectangle(x+f*.2,top,f*.6,81-top); s=.45+.55*math.sin(math.pi*(k+.5)/9); grad(c,0,top,0,81,((0,(*mix(a,W,.35),s)),(1,(*mix(a,(0,0,.1),.55),s)))); c.fill()
            line(c,[(X-w,top),(X+w,top)],.8,W)
        v.lay(fill,glow=.75)
        def lab(c): txt(c,nm,X,96.5,8,'Chakra Petch SemiBold',hi,al=.5); txt(c,'%.1f'%dn,X+w+5,40,6.4,col=hi); txt(c,'+%.1f'%up,X+w+5,64,6.4,col=hi); txt(c,'DOWN',X+w+5,32.5,4,col=a,a=.8); txt(c,'UP',X+w+5,56.5,4,col=a,a=.8)
        v.lay(lab,glow=.5)
    for i in range(2): v.lay(lambda c:(c.set_dash([1.5,1.5]),line(c,[(A*(.34+.32*i)+7,8),(A*(.34+.32*i)+7,92)],.35,a,.5)))
def schattenmann(v,a):
    A=v.A; hi=W; X=A*.20
    v.lay(lambda c:(grad(c,0,0,0,100,((0,(.05,.05,.055,1)),(1,(.02,.02,.022,1)))),c.paint()))
    v.lay(lambda c:(rad(c,X,44,58,((0,(.95,.90,.78,.95)),(.45,(.62,.58,.48,.55)),(1,(.1,.1,.1,0)))),c.paint()),blur=2)
    def blinds(c):
        for k in range(12): c.rectangle(-5,k*9-2,A*.55,3.6); c.set_source_rgba(.012,.012,.014,.9); c.fill()
    v.lay(blinds,blur=.55)
    def man(c,dx=0):
        x=X+dx; c.set_source_rgba(.008,.008,.01,1)
        c.save(); c.translate(x,31); c.scale(1,.21); c.arc(0,0,21,0,7); c.restore(); c.fill()
        c.move_to(x-12.5,31); c.curve_to(x-13,14,x-8,13,x-3,16); c.curve_to(x,17.5,x+2,16.5,x+5,14.5); c.curve_to(x+11,13,x+12.5,20,x+12.5,31); c.close_path(); c.fill()
        c.move_to(x-9,31); c.curve_to(x-9.5,45,x-5,52,x,52); c.curve_to(x+6,52,x+9.5,45,x+9,31); c.close_path(); c.fill()
        c.move_to(x-29,101); c.curve_to(x-29,68,x-22,63,x-9,59); c.line_to(x-12,47); c.line_to(x-3,54); c.line_to(x+4,54); c.line_to(x+13,46); c.line_to(x+10,59); c.curve_to(x+22,63,x+29,68,x+30,101); c.close_path(); c.fill()
    v.lay(lambda c:man(c),blur=.35)
    x0,x1=A*.42,A-9; ps=[]
    def f0(t): return 77-8*math.sin(t*5.2)-(14 if t>.38 else 0)*min(1,(t-.38)/.05 if t>.38 else 0)+(9 if t>.72 else 0)*min(1,(t-.72)/.05 if t>.72 else 0)
    T=[i/300 for i in range(301)]
    def grid(c):
        for i in range(6): line(c,[(x0,16+i*14),(x1,16+i*14)],.2,a,.22)
    v.lay(grid)
    def harm(c):
        for k,(o,al) in enumerate(((14,.9),(22,.35),(28,.25),(33,.18))):
            pts=[(x0+(x1-x0)*t,f0(t)-o+(0 if k else 0)) for t in T]; line(c,pts,2.6 if k==0 else .7,mix(a,W,.3) if k==0 else a,al)
    v.lay(harm,glow=.9); v.lay(lambda c:(c.set_dash([1.4,1.7]),line(c,[(x0+(x1-x0)*t,f0(t)) for t in T],.9,a,.9)),glow=.4)
    xx=x1; yy=f0(1)-14
    v.lay(lambda c:(c.arc(xx-1,yy,2.6,0,7),c.set_source_rgba(1,1,1,1),c.fill()),glow=1.8)
    v.lay(lambda c:(txt(c,'FOLLOWING  A3  220 Hz',x0,11,6,col=hi),txt(c,'2nd HARMONIC  +4.5 dB',x1,92,5.2,col=a,al=1),txt(c,'AUDIO | MIDI',x0,92,5.2,col=a)),glow=.45)
def faustschlag(v,a):
    A=v.A; hi=mix(a,W,.6); cx,cy=A*.31,50; rn=random.Random(12)
    v.lay(lambda c:(rad(c,cx,cy,A*.6,((0,(.42,.13,.035,1)),(.35,(.16,.05,.02,1)),(1,(.03,.015,.012,1)))),c.paint()))
    n=220
    def wave(c):
        for i in range(n):
            t=i/(n-1); x=cx+(A-6-cx)*t; e=math.exp(-t*13)*1.0+.26*math.exp(-t*2.6); h=46*e*(.62+.38*abs(math.sin(i*1.9)+.5*math.sin(i*.73))/1.5); line(c,[(x,cy-h),(x,cy+h)],.55,mix(hi,a,min(1,t*2.4)),.95)
    v.lay(wave,glow=.9)
    def cr(c):
        for k in range(17):
            t=math.radians(95+170*k/16+rn.uniform(-5,5)); x,y=cx,cy; L=rn.uniform(26,cx*1.0); pts=[(x,y)]; s=0
            while s<L: st=rn.uniform(4,10); t2=t+rn.uniform(-.38,.38); x+=st*math.cos(t2); y+=st*math.sin(t2); pts.append((x,y)); s+=st
            for i in range(len(pts)-1): line(c,[pts[i],pts[i+1]],max(.25,1.5*(1-i/len(pts))),hi,.95)
            if len(pts)>3:
                q=pts[2]; t3=t+rn.choice((-1,1))*.8; line(c,[q,(q[0]+8*math.cos(t3),q[1]+8*math.sin(t3))],.45,a,.9)
    v.lay(cr,glow=.9)
    def ring(c):
        for r,al in ((13,.8),(22,.45),(33,.22)):
            for k in range(14): t0=k*math.pi/7+r; c.new_sub_path(); c.arc(cx,cy,r,t0,t0+.33); c.set_source_rgba(*hi,al); c.set_line_width(.7); c.stroke()
    v.lay(ring,glow=.5); v.lay(lambda c:(rad(c,cx,cy,17,((0,(1,1,1,1)),(.3,(*hi,.9)),(1,(*a,0)))),c.paint()),add=True)
    v.lay(lambda c:(txt(c,'ATTACK +7.5 dB',A-6,13,6.5,col=hi,al=1),txt(c,'SUSTAIN -3.0 dB',A-6,94,5.5,col=a,al=1)),glow=.5)
def tuersteher(v,a):
    A=v.A; hi=mix(a,W,.55); 
    v.lay(lambda c:(grad(c,0,0,0,100,((0,(.055,.04,.065,1)),(1,(.03,.02,.035,1)))),c.paint()))
    def bricks(c):
        rn=random.Random(3)
        for j in range(16):
            for i in range(-1,11): x=i*10+(5 if j%2 else 0); q=rn.uniform(.7,1.25); c.rectangle(x+.3,j*5.2+.3,9.4,4.6); c.set_source_rgba(.105*q,.06*q,.11*q,1); c.fill()
    v.lay(bricks,blur=.12); x0,x1,y0,y1=A*.30,A*.70,20,82
    v.lay(lambda c:(c.rectangle(0,82,A,18),c.set_source_rgba(.035,.025,.04,1),c.fill()))
    v.lay(lambda c:(c.move_to(x0+4,82),c.line_to(x1,82),c.line_to(x1+22,101),c.line_to(x0-20,101),c.close_path(),grad(c,0,82,0,100,((0,(*a,.8)),(1,(*a,.05)))),c.fill()),blur=1.6)
    v.lay(lambda c:(c.rectangle(x0,y0,x1-x0,y1-y0),grad(c,0,y0,0,y1,((0,(*hi,1)),(.5,(*a,1)),(1,(*mix(a,(.3,0,.2),.4),1)))),c.fill()),glow=1.1)
    def haze(c):
        rn=random.Random(6)
        for _ in range(12): 
            x=rn.uniform(x0+4,x1-3); h=rn.uniform(17,24); c.set_source_rgba(.13,.0,.07,.75); c.arc(x,82-h,2.1,0,7); c.fill(); rr(c,x-3,82-h+2.3,6,h,2.5); c.fill()
            if rn.random()<.5: line(c,[(x+2,82-h+5),(x+4,82-h-6)],1.3,(.13,0,.07),.75)
    v.lay(haze,blur=.35)
    v.lay(lambda c:(c.move_to(x0,y0),c.line_to(x0+13,y0+4),c.line_to(x0+13,y1+5),c.line_to(x0,y1),c.close_path(),grad(c,x0,0,x0+13,0,((0,(.02,.012,.02,1)),(1,(.09,.05,.075,1)))),c.fill()))
    def b(c):
        x=A*.80; c.set_source_rgba(.008,.005,.01,1); c.arc(x,35,5.2,0,7); c.fill(); c.rectangle(x-3.4,37,6.8,7); c.fill()
        c.move_to(x-9.5,96); c.line_to(x-9.5,66); c.curve_to(x-13,62,x-17,60,x-16.5,52); c.curve_to(x-16,44.5,x-11,42.5,x-5,41.5); c.line_to(x+5,41.5); c.curve_to(x+11,42.5,x+16,44.5,x+16.5,52); c.curve_to(x+17,60,x+13,62,x+9.5,66); c.line_to(x+10,96); c.line_to(x+1.6,96); c.line_to(x,72); c.line_to(x-1.6,96); c.close_path(); c.fill()
    v.lay(b); v.lay(lambda c:(line(c,[(A*.80-4.6,33),(A*.80-5.3,37)],.7,a,.8),c.curve_to(0,0,0,0,0,0),line(c,[(A*.80-14.6,59),(A*.80-16.3,52),(A*.80-14.6,46),(A*.80-10,43.2)],.6,a,.8),line(c,[(A*.80-9.7,67),(A*.80-9.7,95)],.6,a,.7),line(c,[(A*.80-13,55),(A*.80-3,58),(A*.80+7,54.5)],.45,a,.35),line(c,[(A*.80+13,55),(A*.80+4,59),(A*.80-6,60)],.45,a,.3)),glow=.5)
    v.lay(lambda c:(line(c,[(A*.80-14.5,54.5),(A*.80+14.5,54.5)],.01,a)))
    v.lay(lambda c:(txt(c,'OPEN',A/2,13.5,10,'Chakra Petch SemiBold',hi,al=.5)),glow=1.3)
    v.lay(lambda c:[(rr(c,4+i*(A-8)/16+.4,93,(A-8)/16-.9,3.6,.6),c.set_source_rgba(*(W if i==6 else a),1 if i in (0,3,4,6,8,11,12,14) else .16),c.fill()) for i in range(16)],glow=.7)
def glanzstueck(v,a):
    A=v.A; hi=mix(a,W,.65); cx,cy=A*.5,47; rn=random.Random(5)
    v.lay(lambda c:(rad(c,cx,cy,A*.5,((0,(.21,.155,.06,1)),(.4,(.075,.055,.028,1)),(1,(.012,.011,.012,1)))),c.paint()))
    x,y=spec(260,21); 
    def sp(c):
        for i in range(0,260,3):
            t=x[i]; X=6+(A-12)*t; h=y[i]*46+ (26*max(0,t-.5)**1.1 if t>.5 else 0); line(c,[(X,92),(X,92-h)],.8,mix(mix(a,(.3,.15,0),.55),hi,t),.35+.5*t)
    v.lay(sp,glow=.7)
    k=1.13; T=[(-17,-22),(17,-22),(31,-6),(0,33),(-31,-6)]; pt=lambda q:(cx+q[0]*k,cy+q[1]*k)
    fac=[((-17,-22),(-31,-6),(-12,-6),.55),((-17,-22),(-12,-6),(0,-22),.95),((0,-22),(-12,-6),(12,-6),.72),((0,-22),(12,-6),(17,-22),1.),((17,-22),(12,-6),(31,-6),.45),((-31,-6),(-12,-6),(0,33),.35),((-12,-6),(12,-6),(0,33),.85),((12,-6),(31,-6),(0,33),.22),((-31,-6),(-21.5,-6),(0,33),.62),((12,-6),(20,-6),(0,33),.5)]
    def dia(c):
        for p_,q,r,s in fac: c.move_to(*pt(p_)); c.line_to(*pt(q)); c.line_to(*pt(r)); c.close_path(); g=C.LinearGradient(*pt(p_),*pt(r)); g.add_color_stop_rgba(0,*mix((.10,.06,.02),hi,s),1); g.add_color_stop_rgba(1,*mix((.06,.035,.01),a,s*.75),1); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*hi,.75); c.set_line_width(.35); c.stroke()
    v.lay(dia,glow=.6)
    def star(c,X,Y,r):
        for t in (0,math.pi/2): 
            c.save(); c.translate(X,Y); c.rotate(t); c.move_to(-r,0); c.curve_to(-r*.1,-.25,-r*.1,-.25,0,-r*.05); c.curve_to(r*.1,-.25,r*.1,-.25,r,0); c.curve_to(r*.1,.25,r*.1,.25,0,r*.05); c.curve_to(-r*.1,.25,-r*.1,.25,-r,0); c.set_source_rgba(1,1,1,1); c.fill(); c.restore()
        c.arc(X,Y,r*.06,0,7); c.fill()
    def stars(c):
        star(c,cx+17*k,cy-22*k,19); star(c,cx-29*k,cy-7*k,10); star(c,cx+6,cy+17,7)
        for _ in range(26): t=rn.uniform(.55,.99); star(c,6+(A-12)*t,rn.uniform(20,74),rn.uniform(1.2,4.6))
    v.lay(stars,glow=1.5)
    v.lay(lambda c:(txt(c,'HARMONICS',6,12,5.5,col=a),txt(c,'2nd  61%',6,20,5,col=hi),txt(c,'3rd  24%',6,27,5,col=hi),txt(c,'AIR +3.5 dB',A-6,12,6,col=hi,al=1)),glow=.4)
def endstation(v,a):
    A=v.A; hi=mix(a,W,.35)
    v.lay(lambda c:(c.set_source_rgba(.022,.022,.024,1),c.paint()))
    def flap(c,t,x,y,w,h,col=(.93,.91,.85),font='Chakra Petch SemiBold'):
        rr(c,x,y,w,h,1); grad(c,0,y,0,y+h,((0,(.115,.115,.12,1)),(.49,(.075,.075,.08,1)),(.51,(.105,.105,.11,1)),(1,(.06,.06,.064,1)))); c.fill()
        c.select_font_face(font,0,0); c.set_font_size(h*.92); e=c.text_extents(t); c.set_source_rgba(*col,1); c.move_to(x+w/2-e[4]/2,y+h*.83); c.show_text(t)
        c.rectangle(x,y+h/2-.28,w,.56); c.set_source_rgba(0,0,0,.9); c.fill(); c.rectangle(x,y+h/2+.3,w,.22); c.set_source_rgba(1,1,1,.07); c.fill()
        for q in (x-.1,x+w-.9): c.rectangle(q,y+h/2-2,1,4); c.set_source_rgba(.19,.19,.2,1); c.fill()
    def row(c,s,x,y,w,h,g,col=(.93,.91,.85)):
        for i,ch in enumerate(s): flap(c,ch,x+i*(w+g),y,w,h,col)
    def board(c):
        row(c,'-9.0',9,16,19,31,1.4,a); row(c,'LUFS',94,16,19,31,1.4)
        row(c,'TRUE PEAK',A-9-9*13.4+1.4,8,12,17.5,1.4); row(c,'-1.0 DBTP ',A-9-9*13.4+1.4,28,12,17.5,1.4,a) if False else row(c,'-1.0 DBTP',A-9-9*13.4+1.4,28,12,17.5,1.4,a)
    v.lay(board); 
    v.lay(lambda c:txt(c,'INTEGRATED',9,11.5,5,'Chakra Petch SemiBold',a,.9),glow=.3)
    y=67; x0,x1=11,A-24
    def tr(c):
        line(c,[(x0,y),(x1,y)],2.6,a)
        for i,t in enumerate(('-18','-12','-9','-6','-3','-2','-1')):
            x=x0+(x1-x0)*i/6.9; c.new_path(); c.arc(x,y,3,0,7); c.set_source_rgba(.02,.02,.022,1); c.fill_preserve(); c.set_source_rgba(*(W if i<5 else a),1); c.set_line_width(1.1); c.stroke(); txt(c,t,x,y+13,6,'Chakra Petch SemiBold',(.9,.89,.84),al=.5)
    v.lay(tr,glow=.35)
    tx=x0+(x1-x0)*.80
    def train(c):
        for k in range(4): 
            X=tx-k*31; rr(c,X-29,y-9.5,28,11,2.6 if k==0 else 1); c.set_source_rgba(.86,.85,.80,1); c.fill(); c.rectangle(X-29,y-2.3,28,1.6); c.set_source_rgba(*a,1); c.fill()
            for q in range(4): rr(c,X-27+q*6.4,y-7.7,4.8,4,.5); c.set_source_rgba(.07,.07,.08,1); c.fill()
    v.lay(lambda c:(c.rectangle(tx-125,y-1,125,5),c.set_source_rgba(0,0,0,.6),c.fill()),blur=1); v.lay(train)
    def buf(c):
        X=x1+7
        for k in range(5): c.save(); c.rectangle(X,y-15,9,23); c.clip(); c.move_to(X-10,y-15+k*8); c.line_to(X+19,y-29+k*8); c.line_to(X+19,y-25+k*8); c.line_to(X-10,y-11+k*8); c.close_path(); c.set_source_rgba(*a,1); c.fill(); c.restore()
        c.rectangle(X,y-15,9,23); c.set_source_rgba(*a,1); c.set_line_width(.8); c.stroke(); c.rectangle(X-3.4,y-6,3.4,5); c.set_source_rgba(.5,.5,.5,1); c.fill()
    v.lay(buf,glow=.4); v.lay(lambda c:(txt(c,'GAIN REDUCTION 3.2 dB   NO SERVICE BEYOND CEILING',11,95,5,col=a,a=.9)),glow=.3)
def tiefgarage(v,a):
    A=v.A; hi=mix(a,W,.6); rn=np.random.default_rng(4)
    lv=(('1','80',.30),('2','40',.62),('3','20',1.))
    for i,(n,f,s) in enumerate(lv):
        y0=i*33.4; y1=y0+31; d=1-.18*i
        v.lay(lambda c:(c.rectangle(0,y0,A,31),grad(c,0,y0,0,y1,((0,(.13*d,.125*d,.115*d,1)),(1,(.055*d,.053*d,.05*d,1)))),c.fill()))
        v.lay(lambda c:(c.move_to(0,y1),c.line_to(0,y1-3),c.line_to(A*.3,y1-10),c.line_to(A*.7,y1-10),c.line_to(A,y1-3),c.line_to(A,y1),c.close_path(),c.set_source_rgba(.085*d,.08*d,.075*d,1),c.fill()))
        def lamps(c):
            for q in (.22,.5,.78): c.rectangle(A*q-7,y0+2.2,14,1.1); c.set_source_rgba(*hi,.95); c.fill()
        v.lay(lamps,glow=1.25)
        v.lay(lambda c:[(c.move_to(A*q-6,y0+3),c.line_to(A*q+6,y0+3),c.line_to(A*q+15,y1-6),c.line_to(A*q-15,y1-6),c.close_path(),grad(c,0,y0,0,y1,((0,(*a,.22)),(1,(*a,0)))),c.fill()) for q in (.22,.5,.78)],blur=1.5)
        def pil(c):
            for x in (A*.355,A*.645):
                c.rectangle(x-2.4,y0,4.8,31); grad(c,x-2.4,0,x+2.4,0,((0,(.05,.05,.048,1)),(.4,(.24*d,.23*d,.21*d,1)),(1,(.045,.045,.043,1)))); c.fill()
                c.rectangle(x-2.4,y0+22,4.8,5); c.set_source_rgba(*a,.8*d); c.fill(); c.rectangle(x-2.4,y0+23.6,4.8,1.6); c.set_source_rgba(.04,.04,.04,1); c.fill()
        v.lay(pil)
        P=[(A*t/400,y0+18-(4+8*s)*math.sin(t/400*math.pi*2*(8/(2**i)))*(math.sin(math.pi*t/400)**.35)) for t in range(401)]
        v.lay(lambda c:line(c,P,1.0+.9*s,mix(hi,W,.2),.55+.45*s),glow=.5+.9*s)
        v.lay(lambda c:(rr(c,3,y0+7,15,14,1.5),c.set_source_rgba(.05,.05,.048,.93),c.fill(),rr(c,A-24,y0+7,21,9,1.5),c.fill(),txt(c,'-'+n,10.5,y0+18.3,12.5,'Chakra Petch SemiBold',(.93,.91,.85),1,al=.5),txt(c,f+' Hz',A-13.5,y0+13.6,5.6,col=hi,al=.5)))
        v.lay(lambda c:(c.rectangle(0,y1,A,2.6),grad(c,0,y1,0,y1+2.6,((0,(.21,.205,.195,1)),(1,(.035,.035,.034,1)))),c.fill()))
def breitwand(v,a):
    A=v.A; hi=mix(a,W,.4); 
    v.lay(lambda c:(c.set_source_rgba(.02,.008,.008,1),c.paint())); x0,x1,y0,y1=A*.13,A*.87,9,73
    def scr(c): c.move_to(x0,y0); c.curve_to(A*.35,y0+4,A*.65,y0+4,x1,y0); c.line_to(x1,y1); c.curve_to(A*.65,y1-4,A*.35,y1-4,x0,y1); c.close_path()
    v.lay(lambda c:(scr(c),rad(c,A/2,42,A*.42,((0,(.72,.66,.55,1)),(.6,(.55,.46,.32,1)),(1,(.30,.22,.13,1)))),c.fill()),glow=.55)
    bands=((.05,'LOW'),(.34,'LO MID'),(.55,'HI MID'),(.76,'HIGH')); rn=np.random.default_rng(3)
    def lis(c):
        for k,(w,n) in enumerate(bands):
            y=61-k*13.2; h=9.6; W2=(x1-x0)*.46*w+3
            for j in range(-60,61):
                t=j/60; e=(1-abs(t)**2.4)*(.45+.55*rn.random()); X=A/2+t*W2; line(c,[(X,y-h*.5*e),(X,y+h*.5*e)],max(.35,W2/75),(.17,.06,.03),.9)
    v.lay(lis); v.lay(lambda c:[txt(c,n,A*.155+4,63-k*13.2,4.4,'Chakra Petch SemiBold',(.25,.10,.05),.9) for k,(w,n) in enumerate(bands)])
    v.lay(lambda c:[txt(c,'%d%%'%q,A*.845-4,63-k*13.2,4.6,'Chakra Petch SemiBold',(.25,.10,.05),.9,al=1) for k,q in enumerate((0,85,140,190))])
    def cur(c):
        for s in (0,1):
            n=13; ww=A*.155
            for i in range(n):
                x=i*ww/n if s==0 else A-(i+1)*ww/n; f=ww/n; b=1-.35*i/n; c.move_to(x,0); c.line_to(x+f,0); c.line_to(x+f,86); c.line_to(x,86); c.close_path(); grad(c,x,0,x+f,0,((0,(.10*b,.008,.012,1)),(.45,(.52*b,.035,.05,1)),(1,(.09*b,.006,.01,1)))); c.fill()
        n=46
        for i in range(n): x=i*A/n; f=A/n; c.move_to(x,0); c.line_to(x+f,0); c.line_to(x+f,8); c.curve_to(x+f*.8,10.5,x+f*.2,10.5,x,8); c.close_path(); grad(c,x,0,x+f,0,((0,(.09,.006,.01,1)),(.5,(.45,.03,.045,1)),(1,(.09,.006,.01,1)))); c.fill()
    v.lay(cur)
    def seats(c):
        for r,(y,n,s) in enumerate(((86,34,1),(95,29,1.18))):
            for i in range(n):
                w=A/n; x=i*w; rr(c,x+w*.1,y,w*.8,20,2.4*s); c.set_source_rgba(.055-.02*r,.012,.016,1); c.fill()
                if (i*7+r*3)%5==0: c.arc(x+w/2,y-1.6,2.5*s,0,7); c.set_source_rgba(.02,.008,.01,1); c.fill()
    v.lay(lambda c:(grad(c,0,72,0,92,((0,(*a,.0)),(.4,(*a,.17)),(1,(0,0,0,.4)))),c.paint())); v.lay(seats)
def doppelgaenger(v,a):
    A=v.A; hi=mix(a,W,.55)
    v.lay(lambda c:(rad(c,A/2,50,A*.5,((0,(.05,.16,.145,1)),(1,(.01,.03,.03,1)))),c.paint()))
    def prof(c,x,s,k=1):
        P=((9,-36,16,-30,17,-21),(17.3,-18.5,16.2,-17,16.6,-15),(18,-11.5,22.5,-7,23.2,-4.6),(23.4,-3,20.5,-2.6,18.6,-2.2),(18.2,-1,20.6,0,20.2,1.6),(19.9,2.6,18.6,2.7,18.4,3.1),(19.4,3.6,20.2,4.6,19.3,6),(18.6,7,17.6,7.2,17.8,8.4),(18.8,11,18,14.5,13.5,15),(9.5,15.4,6,14.5,3.6,17.5),(2,22,3,28,5,32),(9,37,19,38,23,53))
        c.move_to(x-s*27,100); c.curve_to(x-s*24,86,x-s*13,85,x-s*13.5,72); c.curve_to(x-s*14,64,x-s*21,58,x-s*21,38); c.curve_to(x-s*21,20,x-s*12,9,x,9)
        for q in P: c.curve_to(x+s*q[0],46+q[1],x+s*q[2],46+q[3],x+s*q[4],46+q[5])
    for x,s,o in ((A*.335,1,1),(A*.665,-1,.85)):
        v.lay(lambda c:(prof(c,x,s),c.close_path(),grad(c,x-s*20,0,x+s*24,0,((0,(*a,.02)),(1,(*a,.34)))),c.fill()))
        for k in range(3): v.lay(lambda c:(prof(c,x-s*k*3.6,s),c.set_source_rgba(*(hi if k==0 else a),(1,.42,.18)[k]*o),c.set_line_width(1.0 if k==0 else .6),c.stroke()),glow=(1.1,.5,.2)[k])
    T=[i/500 for i in range(501)]
    for k in range(5):
        P=[(A*t,50+ (17-2*k)*math.sin(t*math.pi*7+k*.42)*(.25+.75*math.exp(-((t-.5)/.23)**2))) for t in T]; v.lay(lambda c:line(c,P,1.1 if k==0 else .6,hi if k==0 else a,1 if k==0 else .5-.07*k),glow=.9 if k==0 else .3)
    v.lay(lambda c:(txt(c,'VOICES 4',6,12,6,col=hi),txt(c,'0.42 Hz',A-6,12,6,col=hi,al=1),txt(c,'MODE I + II',A/2,12,5.2,col=a,al=.5)),glow=.45)
def karussell(v,a):
    hi=mix(a,W,.5)
    v.lay(lambda c:(rad(c,50,50,56,((0,(.25,.085,.21,1)),(.6,(.115,.03,.12,1)),(1,(.045,.01,.055,1)))),c.paint()))
    def tent(c):
        for i in range(24):
            t0=i*math.pi/12; c.move_to(50,50); c.arc(50,50,52,t0,t0+math.pi/12); c.close_path()
            if i%2: rad(c,50,50,52,((0,(.75,.45,.28,.05)),(1,(.80,.42,.25,.26)))); c.fill()
            else: c.new_path()
    v.lay(tent)
    for R,n,ph,dr,w in ((39,12,.1,1,1.),(23.5,8,.5,-1,1.)):
        def tr(c): c.arc(50,50,R,0,7); c.set_source_rgba(*a,.4); c.set_line_width(.4); c.stroke()
        v.lay(tr,glow=.3)
        for i in range(n):
            t=ph+i*2*math.pi/n; b=(.25+.75*(1-i/n))
            def tail(c):
                for q in range(26): t1=t-dr*q*.014*(1.0 if R>30 else 1.5); c.new_sub_path(); c.arc(50+R*math.cos(t1),50+R*math.sin(t1),2.3*(1-q/27),0,7); c.set_source_rgba(*(mix(hi,W,.4) if q==0 else a),b*(1-q/26)**1.6*(1 if q==0 else .4)); c.fill()
            v.lay(tail,glow=.55*b)
    def comb(c):
        P=[]
        for i in range(120): t=i/119; P.append((36+28*t,50-6.5*(abs(math.cos(t*math.pi*4.5))**.5*2-1)))
        line(c,P,1.0,W)
    v.lay(lambda c:(c.arc(50,50,16.5,0,7),c.set_source_rgba(.05,.012,.055,.92),c.fill())); v.lay(comb,glow=1.0)
    v.lay(lambda c:(txt(c,'A 0.31 Hz',50,41,3.6,col=hi,al=.5),txt(c,'B 0.47 Hz',50,63,3.6,col=hi,al=.5)),glow=.4)
def luftpumpe(v,a):
    A=v.A; hi=mix(a,W,.6)
    v.lay(lambda c:(grad(c,0,0,0,100,((0,(.035,.07,.095,1)),(1,(.012,.025,.035,1)))),c.paint())); x0,x1,y0,y1=8,A-8,20,82; n=4
    def cv(t): t=t%1; return min(1,max(0,(t-.03)/.62))**.62 if t>.03 else 1-t/.03 if t<.0 else 0
    def grid(c):
        for i in range(17): line(c,[(x0+(x1-x0)*i/16,y0),(x0+(x1-x0)*i/16,y1)],.22,a,.5 if i%4==0 else .2)
        for i in range(5): line(c,[(x0,y0+(y1-y0)*i/4),(x1,y0+(y1-y0)*i/4)],.2,a,.2)
    v.lay(grid); T=[i/1200 for i in range(1201)]; Y=lambda t:y1-(y1-y0)*(cv(t*n) if t<1 else 1)
    rn=np.random.default_rng(2)
    def wav(c):
        for i in range(420): t=i/420; h=(y1-y0)*.46*cv(t*n)*(.35+.65*rn.random()); X=x0+(x1-x0)*t; m=(y0+y1)/2; line(c,[(X,m-h),(X,m+h)],.35,a,.42)
    v.lay(wav,glow=.3)
    P=[(x0+(x1-x0)*t,Y(t)) for t in T]
    v.lay(lambda c:(c.move_to(x0,y1),[c.line_to(*q) for q in P],c.line_to(x1,y1),c.close_path(),grad(c,0,y0,0,y1,((0,(*a,.30)),(1,(*a,.0)))),c.fill())); v.lay(lambda c:line(c,P,1.4,hi),glow=1.2)
    def nodes(c):
        for k in range(n):
            for t in (.03,.17,.36,.65): X=x0+(x1-x0)*(k+t)/n; c.new_sub_path(); c.arc(X,Y((k+t+1e-4)/n),1.9,0,7); c.set_source_rgba(.02,.05,.07,1); c.fill_preserve(); c.set_source_rgba(1,1,1,1); c.set_line_width(.7); c.stroke()
    v.lay(nodes,glow=.5); v.lay(lambda c:(txt(c,'1/4  128 BPM',x0,13,6,col=hi),txt(c,'DRAW YOUR CURVE',x1,13,5,col=a,al=1),[txt(c,str(k+1),x0+(x1-x0)*k/4+1,93,6,col=a) for k in range(4)]),glow=.4)
def schluckauf(v,a):
    A=v.A; hi=mix(a,W,.5); rn=np.random.default_rng(5)
    v.lay(lambda c:(c.set_source_rgba(.018,.022,.02,1),c.paint())); x0,x1=7,A-7; n=16; w=(x1-x0)/n
    base=[rn.random(26)*np.linspace(1,.35,26) for _ in range(5)]
    seq=[(0,0,1),(1,0,1),(2,0,1),(2,3,1),(2,-3,1),(2,5,.9),(2,-5,.9),(3,0,1),(4,0,1),(4,0,-1),(0,0,1),(1,0,1),(1,4,.8),(1,-4,.6),(3,0,2),(3,0,3)]
    def draw(c,only=None,dx=0,col=None,al=1):
        for i,(b,dy,m) in enumerate(seq):
            rep=dy!=0
            if only is not None and rep!=only: continue
            X=x0+i*w+dx; y=50+dy*2.1
            rr(c,X+.6,y-27,w-1.2,54,1.2); c.set_source_rgba(*(col or a),(.20 if rep else .07)*al); c.fill()
            q=base[b][::-1] if m==-1 else base[b]
            for j in range(26):
                jj=j if m<2 else int(j*(.55 if m==2 else .28)); h=24*q[jj]*(1 if m<2 else 1-.35*j/26*(m-1)); xx=X+1.3+(w-2.6)*j/25; line(c,[(xx,y-h),(xx,y+h)],.42,col or (hi if rep else a),(1 if rep else .55)*al)
    v.lay(lambda c:draw(c,False),glow=.35); v.lay(lambda c:draw(c,True,-1.6,a,.30)); v.lay(lambda c:draw(c,True),glow=.95)
    def ui(c):
        for i in range(n+1): line(c,[(x0+i*w,10),(x0+i*w,14 if i%4 else 17)],.4,a,.6)
        for i0,i1,t in ((3,7,'STUTTER 1/16'),(9,10,'REV'),(12,14,'STUTTER'),(14,16,'TAPE STOP')):
            line(c,[(x0+i0*w+1,87),(x0+i1*w-1,87)],1.0,hi); txt(c,t,x0+(i0+i1)/2*w,95.5,5.4,col=hi,al=.5)
    v.lay(ui,glow=.5); X=x0+5.4*w; v.lay(lambda c:line(c,[(X,9),(X,89)],.7,W),glow=1.2)
if __name__=='__main__':
    want=sys.argv[1:]
    for q in P:
        if want and q['slug'] not in want: continue
        sh,x,y,w,h=WIN[q['lay']]; v=Cv(w,h,(.02,.02,.025),(.01,.01,.012)); globals()[q['slug']](v,hx(q['acc'])); no=P.index(q)+1; v.crt(hx(q['acc']),{'endstation':.25,'tuersteher':.35,'blutdruck':.3,'schlafwagen':.4}.get(q['slug'],.72),no,sh=='c'); v.save(f"winmin/{q['slug']}.png"); print(q['slug'],flush=True)
