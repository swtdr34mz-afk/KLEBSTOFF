# one grid for the whole series (units: the panel is 15 x 8.2, origin in its middle)
M=6.55            # left and right margin line: name, window, rings, tag, buttons all end here
HY=3.30           # header: name, PRO, ?, Ko-fi
WT,WB=2.66,-.46   # window top and bottom
KY,LY=-1.96,-2.91 # small knobs: centre, label
TY=-3.45          # maker's tag
G=.75             # window to large ring
ring=lambda R:R*1.27+(.10 if R<.8 else .17)
BR=1.12; BX=M-ring(BR); BY=WT-ring(BR); BL=WB+.09   # large knob: right on the margin, level with the window's top; its name level with the window's bottom
w2=2*M-2*ring(BR)-G; hh=WT-WB; cy=(WT+WB)/2
L5B=TY-.095; L5W=5.95
WIN={'L1':('r',0,cy,2*M,hh),'L2':('r',-M+w2/2,cy,w2,hh),'L4':('r',M-w2/2,cy,w2,hh),'L3':('c',0,0,5.7,5.7),'L5':('r',-M+L5W/2,(WT+L5B)/2,L5W,WT-L5B)}
SR=.54
def row(n,a,b): return [a+(b-a)*i/(n-1) for i in range(n)]
def rowx(lay,n):
    e=M-ring(SR)
    return row(n,-e,e) if lay=='L1' else row(n,-e,BX) if lay=='L2' else row(n,-BX,e)
