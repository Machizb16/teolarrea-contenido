import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920; F='/home/claude/tlc/assets/fuentes/'
import glob
COURB=[f for f in glob.glob(F+'*') if 'ourier' in f and 'old' in f][0]
keys=[cv2.imread(f'key/k{i:04d}.jpg') for i in range(0,121,4)]
def tarjeta(lineas,y,size):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=ImageFont.truetype(COURB,size); lh=int(size*1.22); w=max(d.textlength(t,font=f) for t,_ in lineas)
    x0=(W-w)/2-44; d.rounded_rectangle((x0,y,W-x0,y+lh*len(lineas)+56),10,fill=(246,239,228,240))
    for k,(t,c) in enumerate(lineas): d.text(((W-d.textlength(t,font=f))/2,y+26+k*lh),t,font=f,fill=c)
    a=np.asarray(im); return a[...,2::-1].astype(np.float32),a[...,3:].astype(np.float32)/255
T=(58,46,42); R=(186,32,44)
L=[(tarjeta([('ESTE LIBRO',T),('NO SE LEE:',T),('SE ESCRIBE',R)],190,92),0,2.9),(tarjeta([('LO TIENES',T),('EN AMAZON',R)],190,96),3.3,9)]
N=192; solo=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else None
p=None if solo else subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','pista.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','muestra.mp4'],stdin=subprocess.PIPE)
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); ult=-1; rng=np.random.default_rng(1)
for n in (solo or range(N)):
    t=n/30; u=min(1,n/(N-1))*30; i=min(29,int(u)); a=u-i
    if i!=ult:
        g0,g1=[cv2.cvtColor(k,cv2.COLOR_BGR2GRAY) for k in keys[i:i+2]]; f01=dis.calc(g0,g1,None); f10=dis.calc(g1,g0,None); ult=i
    A=cv2.remap(keys[i],gx-a*f01[...,0],gy-a*f01[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); B=cv2.remap(keys[i+1],gx-(1-a)*f10[...,0],gy-(1-a)*f10[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    im=cv2.addWeighted(A,1-a,B,a,0)
    for (c,al),t0,t1 in L:
        k=min(1,max(0,(t-t0)/.35 if t0 else 1),max(0,(t1-t)/.35))
        if k>0: im=(im*(1-al*k)+c*al*k).astype(np.uint8)
    im=np.clip(im+rng.normal(0,2.2,(H,W,1)),0,255).astype(np.uint8)
    if solo: cv2.imwrite(f'prev/m{n:03d}.jpg',cv2.resize(im,(480,853)))
    else: p.stdin.write(cv2.cvtColor(im,cv2.COLOR_BGR2RGB).tobytes())
if p: p.stdin.close(); print(p.wait())
