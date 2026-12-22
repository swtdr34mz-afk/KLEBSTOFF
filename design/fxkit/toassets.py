# traced parts -> a plugin's res/:  toassets.py <L1..L5> <repo>
import cv2,numpy as np,sys
lay,to=sys.argv[1:3]; A='/home/claude/gui/assets/'
p=cv2.imread(A+f'panel_{lay}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255; a=p[...,3:]; im=p[...,:3]*a+.035*(1-a)
cv2.imwrite(to+'/res/panel.jpg',(im*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
for n,k,c in (('big','1.12',6),('small','.54',8)):
    for i in range(c):
        q=cv2.imread(A+f'knob_{k}_{i}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255; h=q.shape[0]; y,x=np.mgrid[0:h,0:h]; r=np.hypot(x-h/2+.5,y-h/2+.5)/(h/2)*1.55; f=np.clip((1.5-r)/.36,0,1); f=f*f*(3-2*f); q[...,3]*=f; q[...,:3]=q[...,:3]**1.22*.80; q=(q*255+.5).astype(np.uint8)
        if n=='big': q=cv2.resize(q,None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA)
        cv2.imwrite(to+f'/res/{n}{i}.png',q,[cv2.IMWRITE_PNG_COMPRESSION,9])
