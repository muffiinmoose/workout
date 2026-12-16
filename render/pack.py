import sys,glob,os,numpy as np
from PIL import Image
FIG=os.environ.get('FIG','m'); SUB='' if FIG=='m' else '/'+FIG
APP='/home/claude/app2'
os.makedirs(APP+'/anim'+SUB,exist_ok=True); os.makedirs(APP+'/img'+SUB,exist_ok=True)
def stage(S):
    yy,xx=np.mgrid[0:S,0:S]/S
    r=np.sqrt(((xx-0.5)/1.2)**2+((yy-0.3)/0.9)**2); r=np.clip(r/np.sqrt((0.5/1.2)**2+(0.7/0.9)**2),0,1)[...,None]
    a=np.array([0xf4,0xf6,0xf8]);b=np.array([0xdd,0xe1,0xe7])
    return Image.fromarray((a*(1-r)+b*r).astype(np.uint8),'RGB').convert('RGBA')
def bbox(ims,th=60):
    bb=None
    for im in ims:
        b=im.getchannel('A').point(lambda v:255 if v>th else 0).getbbox()
        if b: bb=b if bb is None else (min(bb[0],b[0]),min(bb[1],b[1]),max(bb[2],b[2]),max(bb[3],b[3]))
    return bb
def square(bb,W,pad=0.07,minfrac=0.55):
    x0,y0,x1,y1=bb; cx=(x0+x1)/2; cy=(y0+y1)/2; side=max(x1-x0,y1-y0)*(1+2*pad); side=max(side,W*minfrac); side=min(side,W)
    x0=cx-side/2; y0=cy-side/2
    x0=min(max(x0,0),W-side); y0=min(max(y0,0),W-side)
    return (int(x0),int(y0),int(x0+side),int(y0+side))
def comp(im,S,bg,box=None):
    if box: im=im.crop(box)
    c=bg.copy(); c.alpha_composite(im.resize((S,S),Image.LANCZOS)); return c.convert('RGB')
for e in sys.argv[1:]:
    d=f'/home/claude/r3d/out{"" if FIG=="m" else "_"+FIG}/{e}'
    fr=[Image.open(f) for f in sorted(glob.glob(d+'/f*.png'))]
    sti=Image.open(d+'/still.png'); 
    comp(sti,720,stage(720),square(bbox([sti]),sti.width)).save(f'{APP}/img{SUB}/{e}.webp','WEBP',quality=82,method=6)
    S=520; bg=stage(S); bx=square(bbox(fr),fr[0].width); fr=[comp(f,S,bg,bx) for f in fr]
    n=len(fr); seq=list(range(n))+list(range(n-2,0,-1)); dur=[70]*len(seq); dur[0]=450; dur[n-1]=450
    fs=[fr[i] for i in seq]
    fs[0].save(f'{APP}/anim{SUB}/{e}.webp','WEBP',save_all=True,append_images=fs[1:],duration=dur,loop=0,quality=68,method=6)
    print(e,os.path.getsize(f'{APP}/anim{SUB}/{e}.webp')//1024,'KB anim',os.path.getsize(f'{APP}/img{SUB}/{e}.webp')//1024,'KB still')
