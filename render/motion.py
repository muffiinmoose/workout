"""Timing and overlap for every move: a rep has a quick, smooth lift, a short squeeze and a slower return,
the head trails the body slightly, and walking or alternating moves run as true loops."""
import math
# moves whose t=1 end is the stretched / bottom position (so 0->1 is the slow part)
DOWN={'a1','a4','b1','x_goblet','x_split','x_slrdl','x_bbsquat','x_bbrdl','x_kneepu','x_pushup','x_diamond','x_pike','x_bwsquat','x_revlunge','x_dip'}
QUICK={'x_kbswing','x_jj','x_wallball','x_jumpsquat'}
def mj(u): return u*u*u*(10-15*u+6*u*u)
def soft(u): return 0.5-0.5*math.cos(math.pi*u)
def timeline(name,E):
    """[(t, duration ms)] for one full loop"""
    if getattr(E,'cycle',False):
        n=getattr(E,'frames',24); d=getattr(E,'dur',60); return [(i/n,d) for i in range(n)]
    if getattr(E,'orbit',0): return [(i/28,95) for i in range(28)]
    if name in QUICK: up=down=11; du=dd=50; h0=h1=90; fu=fd=soft
    else: up,down=11,17; du,dd=62,72; h0,h1=380,420; fu,fd=mj,soft
    first,second=(('d',down,dd,fd),('u',up,du,fu)) if name in DOWN else (('u',up,du,fu),('d',down,dd,fd))
    out=[(0.0,h0)]
    k,n,d,f=first; out+=[(f(i/n),d) for i in range(1,n)]; out.append((1.0,h1))
    k,n,d,f=second; out+=[(1-f(i/n),d) for i in range(1,n)]
    return out
def plan(E,B,n=31):
    """elbow path for a bar held in both hands: cheapest path over the whole rep, then smoothed, so it can't snap"""
    import numpy as np
    out={}; C={'L':[],'R':[]}
    for i in range(n):
        P=E.P(i/(n-1),B)
        for S,h in P['hand'].items():
            h['bar']=True; h.setdefault('under',getattr(E,'under',False)); h['plan']=[]
        B.pose(P)
        for S in 'LR': C[S].append(P['hand'][S]['plan'])
    q=np.arange(-32,33)*4.0; tr=0.10*(q[:,None]-q[None,:])**2
    for S in 'LR':
        c=np.array(C[S]); D=c[0].copy(); bk=[]
        for i in range(1,n):
            m=D[None,:]+tr; k=m.argmin(1); bk.append(k); D=c[i]+m[np.arange(len(q)),k]
        j=int(D.argmin()); path=[j]
        for k in reversed(bk): j=int(k[j]); path.append(j)
        a=np.radians(q[path[::-1]]); g=np.exp(-0.5*(np.arange(-7,8)/2.6)**2); g/=g.sum(); pad=np.concatenate([2*a[0]-a[7:0:-1],a,2*a[-1]-a[-2:-9:-1]])
        out[S]=np.convolve(pad,g,'valid')
    return out
def pose(E,name,t,B,tprev=None):
    import numpy as np
    P=E.P(t,B)
    if getattr(E,'bar',False):
        if getattr(E,'_plan',None) is None: E._plan=plan(E,B); P=E.P(t,B)
        for S,h in P.get('hand',{}).items():
            h['bar']=True; h.setdefault('under',getattr(E,'under',False)); pl=E._plan[S]; h['swing']=float(np.interp(t*(len(pl)-1),range(len(pl)),pl))
    if tprev is not None and not getattr(E,'orbit',0):
        for k in ('neck','neck_turn'):
            if k in P:
                a=E.P(tprev,B).get(k,P[k]); P[k]=P[k]*0.45+a*0.55
        E.P(t,B)   # restore any state the class keeps
    return P
