import sys,os,math,random
SL=sys.argv[1]; SPP=int(sys.argv[2]); PCT=int(sys.argv[3])
src=open('/home/claude/HEULSUSE/tools/design/scene.py').read()
src=src[src.index('# ---------- materials'):src.index('VAL=dict')]
import bpy,bmesh
from mathutils import Vector
from spec import *
random.seed(hash(SL)%1000 if 0 else sum(map(ord,SL)))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; W,H=15.0,8.2; D='/home/claude/gui/fonts/'
exec(src)
src=open('/home/claude/HEULSUSE/tools/design/A_parts.py').read(); exec(src[src.index('def turned('):src.index("face=turned(")])
q=dict([p for p in P if p['slug']==SL][0])
KEEP=dict(fettnapf=['INPUT','TUBE','IRON','OUTPUT'],zahnarzt=['DEPTH','SHARPNESS','DE-ESS','RELEASE','MIX'],wachhund=['LOW','BAND','HIGH','FOLLOW'],blutdruck=['INPUT','ATTACK','OUTPUT','RELEASE'],
gewaltenteilung=['LOW','MID','HIGH','TIME','DEPTH'],schattenmann=['HARMONIC','WIDTH','SENSE','MIX'],faustschlag=['SUSTAIN','SENSE','CLIP','MIX'],glanzstueck=['WARMTH','PRESENCE','AIR','MIX'],endstation=['GAIN','CLIP','CEILING','RELEASE','LINK'],
tiefgarage=['SUB','TUNE','DRIVE','MIX'],breitwand=['LOW','LOW MID','HIGH MID','HIGH','OUTPUT'],doppelgaenger=['RATE','DEPTH','SPREAD','MIX'],karussell=['SPEED','PHASER','FLANGER','MIX'],luftpumpe=['RATE','SMOOTH','SWING','MIX'],schluckauf=['SLICE','REPEATS','PITCH','CHANCE','MIX'],
klebstoff=['THRESHOLD','ATTACK','RELEASE','MIX'],hellseher=['RECOVER','TAME','SPEED','MIX'],bandsalat=['WOW','DROPOUTS','HISS','AGE','MIX'],tuersteher=['THRESHOLD','ATTACK','RELEASE','SWING'])
q['knobs']=q['knobs'] if os.environ.get('PRO') else KEEP.get(SL,q['knobs'][:5]); q['body']=('powder','17191c'); q['knob']='black'
if q.get('extra') not in('steps','bulbs'): q.pop('extra',None)
lin=lambda s:tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in hx(s)); acc=lin(q['acc']); bk,bc=q['body']; bcol=lin(bc)
if bk=='powder': body=mat('b',bcol,.50,0,.10,120,.05)
if bk=='lacquer': body=mat('b',bcol,.17,0,.015,3,.07,coat=1,dust=.3)
if bk=='brushed': body=mat('b',tuple(min(1,c*4.5+.05) for c in bcol),.36,1,.09,60,.08,stretch=(1,45,1))
if bk=='wood': body=mat('b',lin('241a15'),.44,0,.2,85,.07,dust=.3)
nt=body.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord')
def nz(sx,sy,det,lo,hi,off):
    mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sx,sy,1); mp.inputs['Location'].default_value=(off,off*2,0); nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=.68; nt.links.new(mp.outputs[0],n.inputs['Vector'])
    m=nt.nodes.new('ShaderNodeMapRange'); m.inputs['From Min'].default_value=lo; m.inputs['From Max'].default_value=hi; nt.links.new(n.outputs['Fac'],m.inputs['Value']); return m.outputs[0]
def mixc(f,c1,c2,base=None):
    m=nt.nodes.new('ShaderNodeMix'); m.data_type='RGBA'; nt.links.new(f,m.inputs['Factor'])
    if base: nt.links.new(base,m.inputs[6])
    else: m.inputs[6].default_value=(*c1,1)
    m.inputs[7].default_value=(*c2,1); return m.outputs[2]
sd=sum(map(ord,SL))%97; bl=None; prev=None
None
bcol=tuple(c*1.0 for c in bcol)
L=sum(c*w for c,w in zip(hx(bc),(.3,.59,.11)))
ink=mat('ink',lin('f0eee6'),.6,emit=lin('f0eee6'),es=.22); dimk=mat('dimk',lin('c9c6bd'),.6,emit=lin('c9c6bd'),es=.12); accm=mat('accm',acc,.45,emit=acc,es=.35)
dk=mat('dk',(.006,.006,.008),.5); rub=mat('rub',(.012,.012,.014),.5,0,.2,120,.08)
black=mat('blk',(.013,.013,.015),.27,0,.06,60,.1,coat=.4); blacktop=mat('bt',(.022,.022,.025),.38,0,.12,150,.1); cream=mat('cr',lin('d9cdb4'),.33,0,.06,40,.1,coat=.4)
sat={'alu':((.17,.175,.19),(.40,.41,.44),(.15,.155,.17)),'chrome':((.36,.37,.39),(.62,.63,.66),(.26,.27,.29)),'brass':((.36,.21,.095),(.60,.36,.17),(.24,.14,.065))}
kt=q['knob']; col=sat.get(kt,sat['alu'])
face=turned('face',col[0],.27 if kt!='chrome' else .16,.88 if kt!='chrome' else .4); edge=turned('edge',col[1],.07,0); side=turned('side',col[2],.30,0); gap=mat('gap',(.003,.003,.004),.6)
chrome=mat('chrome',(.80,.81,.83),.10,1); brass=mat('brass',(.80,.57,.26),.2,1,.04,60,.1)
steel=mat('steel',(.20,.205,.22),.26,1,.07,70,.10); bronze=mat('bronze',(.30,.18,.085),.30,1,.10,60,.12)
metals=[]
def lam(x,y,r=.075,on=1):
    lathe(x,y,.12,[(r*1.6,0),(r*1.6,.03),(r*1.2,.05)],black,48)
    lathe(x,y,.13,[(r,0),(r*.9,.05),(r*.5,.08),(.004,.085)],mat('l%f%f'%(x,y),tuple(c*.3 for c in acc),.12,emit=acc if on else None,es=5),32)
accs=tuple(c**2.1*.95+.004 for c in acc)
segon=mat('segon',accs,.4,emit=accs,es=1.5); segoff=mat('segoff',tuple(.012+c*.02 for c in acc),.35)
def knob(x,y,R,h,v):
    a=ang(v)+random.uniform(-.02,.02)
    N=25 if R<.8 else 41; sw=.75*2*math.pi
    for i in range(N):
        t=ang(i/(N-1)); r0,r1=R*1.27,R*1.27+(.10 if R<.8 else .17); rm=(r0+r1)/2; on=i/(N-1)<=v
        box(x-math.sin(t)*rm,y+math.cos(t)*rm,.115,sw*rm/N*.66,r1-r0,.02,segon if on else segoff,.004,t)
    if kt in sat:
        n=60 if R<.8 else 110; m6=n*6; bm=bmesh.new(); rings=[]; dp=.013
        for r,z,d in ((R,.03,0),(R,.05,dp),(R*.905,h-.03,dp),(R*.895,h-.012,0)):
            rings.append([bm.verts.new(((r-d*abs(((i/6)%1)*2-1))*math.cos(2*math.pi*i/m6),(r-d*abs(((i/6)%1)*2-1))*math.sin(2*math.pi*i/m6),z)) for i in range(m6)])
        for p_,q_ in zip(rings,rings[1:]):
            for i in range(m6): bm.faces.new((p_[i],p_[(i+1)%m6],q_[(i+1)%m6],q_[i]))
        me=bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free(); s=add(me,'k',side,(x,y,.12),0,False)
        lathe(x,y,.12,[(R*1.08,0),(R*1.08,.012),(R*1.05,.02)],gap,96)
        e=lathe(x,y,.12,[(R*.895,h-.012),(R*.845,h+.022),(R*.835,h+.024),(R*.825,h+.012)],edge,192); e.modifiers.clear(); b2=bmesh.new(); b2.from_mesh(e.data); bmesh.ops.delete(b2,geom=[w for w in b2.faces if len(w.verts)>4],context='FACES_ONLY'); b2.to_mesh(e.data); b2.free()
        f=lathe(x,y,.12,[(R*.825,h+.012),(R*.81,h+.014),(R*.5,h+.008),(R*.2,h+.003),(R*.02,h+.001)],face,192); f.modifiers.clear(); metals.extend((s,e,f))
        r=R*.56; box(x-math.sin(a)*r,y+math.cos(a)*r,.12+h+.008,.045+R*.03,R*.44,.012,mat('pp%f%f'%(x,y),lin('f2efe6'),.4,emit=lin('f2efe6'),es=.9),.004,a)
    else:
        top=cream if kt=='cream' else blacktop; fl=9 if R>.8 else 7
        lathe(x,y,.12,[(R*1.10,0),(R*1.10,.05),(R*1.05,.09),(R*1.0,.10)],black,160)
        lathe(x,y,.12,[(R*.98,.09),(R*.94,h*.7),(R*.90,h-.06),(R*.86,h-.015),(R*.80,h)],cream if kt=='cream' else black,252,fl*3,R*.055,(.1,h-.05),a)
        f=lathe(x,y,.12,[(R*.80,h),(R*.79,h+.004),(R*.4,h-.012),(R*.02,h-.018)],top,128); f.modifiers.clear()
        r=R*.60; box(x-math.sin(a)*r,y+math.cos(a)*r,.12+h-.012,.055+R*.02,R*.52,.02,mat('ptr%f%f'%(x,y),lin('f2efe6'),.4,emit=lin('f2efe6'),es=.5),.004,a)
def cap(s,x,y,maxw,size=.255,m=ink):
    o=text(s,x,y,.125,size,'ChakraPetch-SemiBold',m,sp=1.06); bpy.context.view_layer.update()
    if o.dimensions.x>maxw: o.scale.x=maxw/o.dimensions.x
    return o
neon=mat('neon',accs,.3,emit=accs,es=3.2)
def name(x,y,size,al='LEFT',maxw=9):
    s=q['name']; f='ChakraPetch-Bold'; tr=.10*size; objs=[]; X=x
    for i,ch in enumerate(s):
        o=text(ch,X,y,.125,size,f,ink,'LEFT'); bpy.context.view_layer.update(); w=o.dimensions.x
        if i==q['neon']: o.data.offset=-.010*size/.6; o.data.extrude=.01; o.data.materials.clear(); o.data.materials.append(neon); o.location.z=.19
        objs.append(o); X+=w+tr
    T=X-tr-x; k=min(1,maxw/T)
    if k<1:
        for o in objs: o.location.x=x+(o.location.x-x)*k; o.scale=(k,k,1)
    return T*k
NO=1+[p["slug"] for p in P].index(SL)
def cham(x,y,w,h,*k):
    a,b,c,d=[max(.02,z) for z in k]; X,Y=w/2,h/2
    return [(x+X-a,y+Y),(x-X+b,y+Y),(x-X,y+Y-b),(x-X,y-Y+c),(x-X+c,y-Y),(x+X-d,y-Y),(x+X,y-Y+d),(x+X,y+Y-a)]
lay=q['lay']; sh,wx,wy,ww,wh=WIN[lay]
def hole(d,r): return circ(wx,wy,ww/2+d/2,160) if sh=='c' else cham(wx,wy,ww+d,wh+d,.40+d*.3,.14+d*.3,.40+d*.3,.14+d*.3)
slab(cham(0,0,W-.06,H-.06,.34,.12,.34,.12),[hole(0,.34)],-.3,.12,body,.035); BODY=bpy.context.scene.collection.objects[-1]
trim=q.get('extra')=='trim'
if trim: metals.append(slab(hole(.26,.45),[hole(-.02,.33)],.09,.18,bronze,.03))
elif lay=='L3': metals.append(slab(hole(.16,0),[hole(-.02,0)],.08,.18,rub,.04))
slab(hole(.02,.34),[hole(-.07,.30)],-.28,.06,rub,.02)
pic('/home/claude/gui/winmin/%s.png'%SL,wx,wy,-.2,ww*(.985 if sh=='r' else 1),wh*(.97 if sh=='r' else 1),1.0); pane(wx,wy,-.24,ww+.4,wh+.4,mat('bkg',(.004,.004,.005),.6)); g=pane(wx,wy,-.1,ww,wh,glass('g',rough=.06,k=.8))
if sh=='c': slab(circ(wx,wy,ww*.75),[circ(wx,wy,ww/2-.08,160)],-.19,-.12,rub,.01)
def bolt(x,y):
    metals.append(lathe(x,y,.115,[(.115,0),(.115,.02),(.105,.03)],steel,48)); a0=random.uniform(0,2); metals.append(slab([(x+.082*math.cos(a0+k*math.pi/3),y+.082*math.sin(a0+k*math.pi/3)) for k in range(6)],[],.14,.20,steel,.012))
# seams between the plates, the light slot
seam=mat('seam',(.002,.002,.003),.7)
def groove(x0,x1,y): return
def _g(x0,x1,y): box((x0+x1)/2,y,.112,x1-x0,.022,.012,seam,.001)
ks=q['knobs']; rv=lambda i:[.35,.62,.28,.5,.72,.4,.55,.8][i%8]+random.uniform(-.06,.06)
IY=-3.55
X0=-6.55
slot=mat('slot',acc,.4,emit=accs,es=1.6)
if lay=='L1': groove(-7.45,7.45,-3.10)
if lay in('L2','L4'): groove(-7.45,7.45,-3.36)
if lay=='L5': groove(-.55,7.45,2.02)
if lay=='L1':
    n=len(ks); pw=13.0
    R=.60; ky=-1.72
    for i,k in enumerate(ks): x=-pw/2+pw*(i+.5)/n; knob(x,ky,R,.5,rv(i)); cap(k,x,ky-1.12,pw/n-.12)
    nw=name(X0,IY,.56,maxw=5.4); text(q['sub'],X0+nw+.36,IY-.05,.125,.215,'ChakraPetch-SemiBold',dimk,'LEFT',1.1)
elif lay in('L2','L4'):
    s=1 if lay=='L2' else -1; bx=s*5.05
    nw=name(X0,3.30,.66,maxw=8); text(q['sub'],X0+nw+.32,3.21,.125,.23,'ChakraPetch-SemiBold',dimk,'LEFT',1.12)
    knob(bx,.98,1.12,.72,.64); cap(q['big'],bx,-.92,3.6,.30)
    n=len(ks)
    for i,k in enumerate(ks): x=-6.5+13.0*(i+.5)/n; knob(x,-2.13,.54,.48,rv(i)); cap(k,x,-3.10,13/n-.12)
elif lay=='L3':
    nw=name(X0,3.30,.62,maxw=4.1); text(q['sub'],X0,2.72,.125,.23,'ChakraPetch-SemiBold',dimk,'LEFT',1.12)
    for i,k in enumerate(ks):
        x=[-5.1,-5.1,5.1,5.1][i]; y=[1.20,-1.55][i%2]; knob(x,y,.74,.52,rv(i)); cap(k,x,y-1.34,2.6)
elif lay=='L5':
    name(-.45,3.05,.74,maxw=5.4); text(q['sub'],-.43,2.33,.125,.23,'ChakraPetch-SemiBold',dimk,'LEFT',1.12)
    yy=(1.10,-1.02) if q.get('extra')=='steps' else (.95,-1.62)
    for i,k in enumerate(ks): x=[1.35,4.85][i%2]; y=yy[i//2]; knob(x,y,.56 if q.get('extra')=='steps' else .66,.5,rv(i)); cap(k,x,y-(.98 if q.get('extra')=='steps' else 1.18),2.3)
ex=q.get('extra')
ex=q.get('extra')
if ex=='steps':
    for i in range(16):
        on=i in(0,3,4,6,8,11,12,14); x=-.10+i*.44; box(x,-2.78,.10,.345,.40,.13,mat('s%d'%i,tuple(c*(.55 if on else .05)+.01 for c in acc),.4,emit=acc if on else None,es=1.5 if on else 0),.045,random.uniform(-.015,.015))
if ex=='spikes':
    for i in range(13): x=-6.75+i*8.8/12; metals.append(lathe(x,2.83,.10,[(.115,0),(.115,.03),(.098,.045),(.075,.12),(.045,.25),(.006,.40)],chrome,48))
if ex=='bulbs':
    for i in range(28): t=2*math.pi*i/28; x,y=wx+3.17*math.cos(t),wy+3.17*math.sin(t); on=i%2==0; lathe(x,y,.12,[(.10,0),(.10,.03),(.085,.04)],steel,32); lathe(x,y,.14,[(.07,0),(.078,.05),(.05,.10),(.004,.115)],mat('bu%d'%i,(.5,.35,.2),.15,emit=acc,es=5 if on else .25),24)
if ex=='hazard':
    pts=lambda k:[(-7.30+k*.5,-3.98),(-7.05+k*.5,-3.98),(-6.83+k*.5,-3.76),(-7.08+k*.5,-3.76)]
    ym=mat('ym',lin('a3261a'),.5,0,.1,60)
    for k in range(28): slab(pts(k+.9),[],.112,.124,ym,.001)
if ex=='trim' and lay=='L1':
    for x in(-7.12,7.12):
        for y in(3.2,1.3,-.6): metals.append(lathe(x,y,.12,[(.07,0),(.066,.03),(.04,.052),(.004,.06)],bronze,32))
if ex=='pads':
    pass
world((.06,.12,.15),.45); area(-7,6,8,5,2.2,560,(.55,.85,1)); area(6,-9,5,7,1,260,(1,.62,.32)); area(0,9,3,12,.5,150,(.7,.82,1)); o=area(-3,-1,14,10,6,900,(.84,.9,1),(-1,-1.5,0)); o.visible_glossy=False
co=bpy.data.collections.new('metal')
for z in metals: co.objects.link(z)
if bk=='brushed': co.objects.link(BODY)
if metals:
    for l in (area(-6,7,11,7,3,760,(.90,.94,1)),area(7,-5,10,4,5,170,(1,.86,.70)),area(1,2,15,9,5,260,(.86,.92,1)),area(-12,3,2.5,4,8,500,(.86,.92,1)),area(12,-6,2.5,4,8,170,(1,.85,.7)),area(0,-12,3,14,3,260,(.9,.93,1))): l.light_linking.receiver_collection=co
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=W; c0=bpy.data.objects.new('c',cam); c0.location=(0,0,20); sc.collection.objects.link(c0); sc.camera=c0
r=sc.render; r.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False; sc.cycles.use_adaptive_sampling=True
r.resolution_x=1950; r.resolution_y=1066; r.resolution_percentage=PCT; r.filepath='/home/claude/gui/min/%s_raw.png'%SL; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'; sc.view_settings.exposure=.95; r.film_transparent=True; r.image_settings.color_mode='RGBA'
bpy.ops.render.render(write_still=True)
