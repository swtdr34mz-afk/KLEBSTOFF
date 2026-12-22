import cv2,numpy as np,sys,cairocffi as C,math
from spec import *
tag=cv2.imread('/home/claude/HEULSUSE/res/swtdr34mz-tag.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255
def go(q):
    im=cv2.imread(f"min/{q['slug']}_raw.png",cv2.IMREAD_UNCHANGED).astype(np.float32)/255; a=im[...,3:]; im=im[...,:3]; h,w=im.shape[:2]; u=w/15
    acc=np.array(hx(q['acc']))[::-1]
    mx=im.max(2,keepdims=True); ch=im-im.mean(2,keepdims=True); ac=acc-acc.mean(); cor=(ch@ac)[...,None]/(np.linalg.norm(ch,axis=2,keepdims=True)*np.linalg.norm(ac)+1e-4); s0=mx-im.min(2,keepdims=True)
    m=np.clip((cor-.80)/.12,0,1)*np.clip((mx-.45)/.25,0,1)*np.clip((s0-.10)/.12,0,1)*.62; im=im*(1-m)+acc*mx*m
    mx=im.max(2,keepdims=True); sat=mx-im.min(2,keepdims=True); br=im*np.clip((mx-.55)/.3,0,1)*np.clip(sat/.35,0,1)
    for sg,g in ((.05,.30),(.16,.26),(.45,.20)): im=1-(1-np.clip(im,0,1))*(1-np.clip(cv2.GaussianBlur(br.astype(np.float32),(0,0),sg*u)*g,0,1))
    X=lambda x:(x+7.5)*u; Y=lambda y:(4.1-y)*u
    iy=-3.5 if q['lay']=='L1' else -3.62
    tw=1.62*u; th=tw*tag.shape[0]/tag.shape[1]; t=cv2.resize(tag,(int(tw),int(th)),interpolation=cv2.INTER_AREA); x0=int(X(6.62)-tw); y0=int(Y(iy)-th/2); al=t[...,3:]*.6; r=im[y0:y0+t.shape[0],x0:x0+t.shape[1]]; r[:]=r*(1-al)+np.array([.89,.92,.93])*al
    su=C.ImageSurface(C.FORMAT_ARGB32,w,h); c=C.Context(su); cx={'L1':3.0,'L5':3.35}.get(q['lay'],0.0); rad=.155*u
    if q['lay']=='L1': cx=2.55
    col=hx(q['acc'])
    col=(.62,.64,.66); rad*=.86; cx=3.55 if q['lay'] in('L1','L5') else 6.24; ty=iy if q['lay'] in('L1','L5') else 3.30
    for k,x in enumerate((X(cx-.24),X(cx+.24))):
        c.new_path(); c.arc(x,Y(ty),rad,0,7); c.set_source_rgba(.02,.02,.025,.8); c.fill_preserve(); c.set_source_rgba(*col,.75); c.set_line_width(.022*u); c.stroke()
        if k==0: c.select_font_face('Chakra Petch',0,1); c.set_font_size(.21*u); e=c.text_extents('?'); c.move_to(x-e[4]/2,Y(ty)+.072*u); c.show_text('?')
        else:
            y=Y(ty); s=.012*u; c.rectangle(x-6*s,y-4*s,8.4*s,8*s); c.fill(); c.arc(x+2.6*s,y-.8*s,2.6*s,-1.4,1.4); c.set_line_width(1.3*s); c.stroke()
    import os
    pro=bool(os.environ.get('PRO')); px=X(cx-.98); pw,ph=.62*u,.27*u; c.new_path(); r_=ph/2; y=Y(ty)
    c.arc(px+pw/2-r_,y,r_,-math.pi/2,math.pi/2); c.arc(px-pw/2+r_,y,r_,math.pi/2,1.5*math.pi); c.close_path(); A_=hx(q['acc'])
    if pro: c.set_source_rgba(*A_,.95); c.fill()
    else: c.set_source_rgba(.62,.64,.66,.75); c.set_line_width(.022*u); c.stroke()
    c.set_source_rgba(*((.05,.05,.06) if pro else (.72,.74,.76)),1); c.select_font_face('Chakra Petch',0,1); c.set_font_size(.175*u); e=c.text_extents('PRO'); c.move_to(px-e[4]/2,y+.06*u); c.show_text('PRO')
    b=np.frombuffer(su.get_data(),np.uint8).reshape(h,su.get_stride()//4,4)[:,:w].astype(np.float32)/255; im=im*(1-b[...,3:])+b[...,:3]
    bg=np.full_like(im,.035); im=im*a+bg*(1-a)
    cv2.imwrite(f"min/{q['slug']}.png",(np.clip(im,0,1)*255+.5).astype(np.uint8))
for q in P:
    if len(sys.argv)<2 or q['slug'] in sys.argv[1:]: go(q)
