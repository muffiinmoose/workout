import numpy as np, pickle, sys
sys.path.insert(0,'/home/claude/r3d'); import fig
CO=np.load(fig.p('rest.npy')).astype(np.float64)
W=np.load(fig.p('weights.npz'))
J={k:np.array(v) for k,v in pickle.load(open(fig.p('joints.pkl'),'rb')).items()}
def j(n): return J[n+'____head']
def nz(v): return v/np.linalg.norm(v)
def wsum(names,S):
    return sum(W[n+('.'+S if n in SIDED else '')] for n in names)
SIDED={'upperarm01','upperarm02','lowerarm01','lowerarm02','wrist','upperleg01','upperleg02','lowerleg01','lowerleg02','foot','shoulder01','clavicle','pelvis','breast'}
def cylpatch(co,p0,p1,front,s_c,s_r,a_c,a_r):
    a=p1-p0; L=np.linalg.norm(a); a=a/L
    e1=nz(front-a*front.dot(a)); e2=np.cross(e1,a)
    d=co-p0; s=d@a/L; x=d@e1; y=d@e2
    ang=np.degrees(np.arctan2(y,x))
    da=(ang-a_c+180)%360-180
    return 1-np.sqrt(((s-s_c)/s_r)**2+(da/a_r)**2)
def torso(co,z_c,z_r,a_c,a_r,yc=-0.02):
    x=-(co[:,1]-yc); y=co[:,0]   # angle 0 = front, + toward left (+x)
    ang=np.degrees(np.arctan2(y,x)); da=(ang-a_c+180)%360-180
    return 1-np.sqrt(((co[:,2]-z_c)/z_r)**2+(da/a_r)**2)
def gate(f,w,th=0.45,k=3.0): return np.minimum(f,(w-th)*k)
def side(S):
    sg=1 if S=='L' else -1; co=CO*np.array([sg,1,1])   # evaluate left-side definitions on mirrored coords
    sh=j('upperarm01.L'); el=j('lowerarm01.L'); wr=j('wrist.L')
    hip=j('upperleg01.L'); kn=j('lowerleg01.L'); an=j('foot.L')
    F=np.array([0,-1.0,0]); B=np.array([0,1.0,0])
    w_ua=wsum(['upperarm01','upperarm02'],S); w_sh=wsum(['upperarm01','upperarm02','shoulder01','clavicle'],S)
    w_fa=wsum(['lowerarm01','lowerarm02'],S); w_th=wsum(['upperleg01','upperleg02'],S); w_sn=wsum(['lowerleg01','lowerleg02'],S)
    w_t=sum(W[n] for n in ['spine01','spine02','spine03','spine04','spine05','root','neck01'])+W['clavicle.'+S]+W['breast.'+S]+W['pelvis.'+S]+W['shoulder01.'+S]*0.5
    w_gl=W['pelvis.'+S]+W['root']+W['upperleg01.'+S]*0.6
    o={}
    o['front_delts']=gate(cylpatch(co,sh,el,F,0.08,0.30,-10,52),w_sh,0.5)
    o['side_delts']=gate(cylpatch(co,sh,el,F,0.08,0.30,75,45),w_sh,0.5)
    o['rear_delts']=gate(cylpatch(co,sh,el,F,0.08,0.30,150,45),w_sh,0.5)
    o['biceps']=gate(cylpatch(co,sh,el,F,0.60,0.32,-5,58),w_ua,0.5)
    o['triceps']=gate(cylpatch(co,sh,el,F,0.52,0.42,175,70),w_ua,0.45)
    o['forearms']=gate(cylpatch(co,el,wr,F,0.35,0.42,0,400),w_fa,0.4)
    o['chest']=gate(torso(co,1.505,0.095,32,30),w_t,0.5)
    o['abs']=gate(torso(co,1.255,0.15,0,25),w_t,0.5)
    o['obliques']=gate(torso(co,1.245,0.11,52,20),w_t,0.5)
    o['traps']=gate(torso(co,1.70,0.085,150,42,0.0),w_t+W['neck01']*0.5,0.4)
    o['mid_back']=gate(torso(co,1.49,0.10,165,17,0.0),w_t,0.5)
    o['lats']=gate(torso(co,1.38,0.14,126,26,0.0),w_t,0.5)
    o['lower_back']=gate(torso(co,1.19,0.11,170,16,0.0),w_t,0.5)
    o['glutes']=gate(torso(co,1.0,0.105,140,40,0.0)*1.0,w_gl,0.45) 
    o['quads']=gate(cylpatch(co,hip,kn,F,0.55,0.48,10,72),w_th,0.45)
    o['hamstrings']=gate(cylpatch(co,hip,kn,F,0.60,0.38,180,58),w_th,0.45)
    o['calves']=gate(cylpatch(co,kn,an,F,0.32,0.30,180,70),w_sn,0.45)
    return o
_L=side('L'); _R=side('R')
F={k:np.maximum(_L[k],_R[k]) for k in _L}
def field(names):
    if not names: return np.full(len(CO),-1.0)
    return np.max([F[n] for n in names],0)
