s=open('scene.py').read()
def R(a,b,opt=False):
    global s
    if a not in s:
        assert opt,a
        return
    s=s.replace(a,b)
R("q=[p for p in P if p['slug']==SL][0]","""q=dict([p for p in P if p['slug']==SL][0])
KEEP=dict(klebstoff=['THRESHOLD','ATTACK','RELEASE','MIX'],hellseher=['RECOVER','TAME','SPEED','MIX'],bandsalat=['WOW','DROPOUTS','HISS','AGE','MIX'],tuersteher=['THRESHOLD','ATTACK','RELEASE','SWING'])
q['knobs']=KEEP.get(SL,q['knobs'][:5]); q['body']=('powder','17191c'); q['knob']='black'
if q.get('extra')!='steps': q.pop('extra',None)""")
# calm surface: no chips, no grime, no dust, no bolts, no seams
R("bl=b.inputs['Base Color'].links; prev=bl[0].from_socket if bl else None","bl=None; prev=None")
i=s.index("g1=mixc("); j=s.index("\nbcol=tuple(c*1.0"); s=s[:i]+"None"+s[j:]
R("body=mat('b',bcol,.46,0,.22,85,.07,dust=.3)","body=mat('b',bcol,.50,0,.10,120,.05)")
i=s.index("for x,y in((-7.18,3.72)"); j=s.index("# the light slot") if "# the light slot" in s else s.index("# seams between"); s=s[:i]+s[j:]
R("def groove(x0,x1,y): box(","def groove(x0,x1,y): return\ndef _g(x0,x1,y): box(")
R("cham(0,0,W-.06,H-.06,.62,.22,.62,.22)","cham(0,0,W-.06,H-.06,.34,.12,.34,.12)")
# thin frame round the glass
R("slab(hole(.02,.34),[hole(-.22,.25)],-.28,.05,rub,.05)","slab(hole(.02,.34),[hole(-.07,.30)],-.28,.06,rub,.02)")
R("ww*(.955 if sh=='r' else 1),wh*(.93 if sh=='r' else 1)","ww*(.985 if sh=='r' else 1),wh*(.97 if sh=='r' else 1)")
R("[hole(-.02,0)],.08,.27,steel,.06)","[hole(-.02,0)],.08,.18,rub,.04)"); R("hole(.42,0)","hole(.16,0)")
# print: name and what it is, nothing else
i=s.index("if lay in('L2','L3','L4'): text('RIGHT CLICK"); j=s.index("if ex=='steps'"); s=s[:i]+"ex=q.get('extra')\n"+s[j:]
i=s.index("; text(q['jp'],X0+nw+.31"); j=s.index("\nelif lay in('L2'"); s=s[:i]+s[j:]; R("X0+nw+.30,IY+.14","X0+nw+.36,IY-.05")
# fewer, larger knobs with air
R("pw=13.0 if n>6 else 11.5","pw=13.0"); R("R=.50 if n>=8 else .55; ky=-1.78 if q.get('extra')!='pads' else -1.7","R=.60; ky=-1.72"); R("cap(k,x,ky-1.0,","cap(k,x,ky-1.12,")
R("x=-6.5+13.0*(i+.5)/n; knob(x,-2.17,.47,.46,rv(i)); cap(k,x,-3.05","x=-6.5+13.0*(i+.5)/n; knob(x,-2.22,.56,.48,rv(i)); cap(k,x,-3.27")
i=s.index("        c,r=(i//2,i%2)"); j=s.index("elif lay=='L5'"); s=s[:i]+"        x=[-5.1,-5.1,5.1,5.1][i]; y=[1.20,-1.55][i%2]; knob(x,y,.74,.52,rv(i)); cap(k,x,y-1.34,2.6)\n"+s[j:]
R("yy=(1.02,-1.02) if q.get('extra')=='steps' else (.85,-1.55)","yy=(1.10,-1.02)"); R("x=[.65,3.15,5.65][i%3]; y=yy[i//3]","x=[1.35,4.85][i%2]; y=yy[i//2]")
R("ring","ring",True)
open('scene_min.py','w').write(s.replace("out/%s_raw","min/%s_raw"))
w=open('win.py').read()
w=w.replace("        if not round_:\n","        if False:\n").replace("sc=.80+.20*np.cos","sc=.91+.09*np.cos").replace("for _ in range(0 if no in (3,4,14) else 3)","for _ in range(0)")
open('win_min.py','w').write(w.replace('f"win/','f"winmin/'))
p=open('post.py').read()
a=p.index("    for k,x in enumerate((X(cx-.24)"); p=p[:a]+"    col=(.62,.64,.66); rad*=.86; cx=3.55 if q['lay'] in('L1','L5') else 3.55\n"+p[a:]
p=p.replace('f"out/','f"min/').replace("c.set_source_rgba(*col,.95)","c.set_source_rgba(*col,.75)").replace("*.85; r=im","*.6; r=im")
open('post_min.py','w').write(p)
