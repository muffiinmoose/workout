# Minimal analytic pose solver for the MakeHuman default skeleton.
import bpy, math
from mathutils import Vector, Matrix, Quaternion
def V(*a): return Vector(a if len(a)==3 else a[0])
def nz(v): v=Vector(v); return v.normalized() if v.length>1e-9 else v
def frame(y,x):
    """orthonormal 3x3 with Y=y, X≈x"""
    y=nz(y); x=nz(Vector(x)-y*Vector(x).dot(y)); z=x.cross(y); return Matrix((x,y,z)).transposed()
def rigid(R,p0,p1):
    """4x4: rotate by R about p0 then move p0->p1"""
    M=R.to_4x4(); M.translation=Vector(p1)-R@Vector(p0); return M
def rot_about(p,axis,ang):
    return rigid(Matrix.Rotation(ang,3,nz(axis)),p,p)
class Body:
    def __init__(s):
        s.rig=bpy.data.objects['rig']; s.arm=s.rig.data; mw=s.rig.matrix_world
        s.rest={b.name:(mw@b.matrix_local) for b in s.arm.bones}
        s.H={b.name:mw@b.head_local for b in s.arm.bones}; s.Tl={b.name:mw@b.tail_local for b in s.arm.bones}
        for pb in s.rig.pose.bones: pb.rotation_mode='QUATERNION'
        s.L={}
        for S in 'LR':
            sh=s.H[f'upperarm01.{S}']; el=s.H[f'lowerarm01.{S}']; wr=s.H[f'wrist.{S}']
            u=nz(el-sh); f=nz(wr-el); h=nz(u.cross(f))
            yh=nz(s.H[f'finger3-1.{S}']-wr); t=s.H[f'finger1-1.{S}']-wr; t=nz(t-yh*t.dot(yh))
            palm=nz(yh.cross(t)) if S=='L' else nz(t.cross(yh))
            grip=wr+yh*0.085+palm*0.03
            hip=s.H[f'upperleg01.{S}']; kn=s.H[f'lowerleg01.{S}']; an=s.H[f'foot.{S}']
            s.L[S]=dict(sh=sh,el=el,wr=wr,u=u,f=f,h=h,yh=yh,palm=palm,grip=grip,a=(el-sh).length,b=(wr-el).length,
                        hip=hip,kn=kn,an=an,lu=nz(kn-hip),ll=nz(an-kn),la=(kn-hip).length,lb=(an-kn).length)
        s.spine=['spine05','spine04','spine03','spine02','spine01']
    # ---------- pose ----------
    def pose(s,P):
        """P: dict with keys
          pelvis_R (3x3 Matrix), pelvis_at (world pos of root joint 'spine05' head)
          spine: list of 5 (axis, angle) or flex (rad, forward +) ; twist
          neck: flex angle; clav: {'L':(elev,prot)}
          hand: {'L': dict(grip=pos, fing=dir, palm=dir, pole=dir, curl=0..1)}
          foot: {'L': dict(at=ankle pos, fwd=dir, up=dir, pole=dir)}"""
        T={}
        R=P.get('pelvis_R',Matrix.Identity(3)); p0=s.H['spine05']; p1=P.get('pelvis_at',p0)
        Tp=rigid(R,p0,p1)
        # if a foot can't reach its floor target (shorter legs on the female figure), lower the hips just enough
        short=0.0
        for S_,fd_ in P.get('foot',{}).items():
            if fd_ is None or fd_.get('space')=='pelvis': continue
            L_=s.L[S_]; d_=(Vector(fd_['at'])-Tp@L_['hip']).length-(L_['la']+L_['lb']-0.004)
            short=max(short,d_)
        if short>0 and not P.get('no_drop'):
            p1=Vector(p1)-Vector((0,0,short)); Tp=rigid(R,p0,p1)
        for n in ['root','pelvis.L','pelvis.R']: T[n]=Tp
        flex=P.get('flex',0.0); side=P.get('side',0.0); tw=P.get('twist',0.0)
        dist=P.get('flex_dist',[0.15,0.2,0.2,0.2,0.25])
        cur=Tp
        for i,n in enumerate(s.spine):
            j=s.H[n]
            r=Matrix.Rotation(flex*dist[i],3,Vector((1,0,0)))@Matrix.Rotation(side*dist[i],3,Vector((0,-1,0)))@Matrix.Rotation(tw*dist[i],3,Vector((0,0,1)))
            cur=cur@rigid(r,j,j); T[n]=cur
        Tc=cur; T['breast.L']=T['breast.R']=T['spine02']
        nf=P.get('neck',0.0); nt=P.get('neck_turn',0.0)
        Tn=Tc@rigid(Matrix.Rotation(nf,3,Vector((1,0,0)))@Matrix.Rotation(nt,3,Vector((0,0,1))),s.H['neck01'],s.H['neck01'])
        for n in ['neck01','neck02','neck03','head']: T[n]=Tn
        hands=P.get('hand',{}); feet=P.get('foot',{})
        for S in 'LR':
            L=s.L[S]; sg=1 if S=='L' else -1
            el_,pr_=P.get('clav',{}).get(S,(0.0,0.0))
            ch=s.H[f'clavicle.{S}']
            Tcl=Tc@rigid(Matrix.Rotation(el_,3,Vector((0,sg*-1,0)) )@Matrix.Rotation(pr_,3,Vector((0,0,sg))),ch,ch)
            T[f'clavicle.{S}']=T[f'shoulder01.{S}']=Tcl
            hd=hands.get(S)
            if hd is not None and hd.get('space')=='chest':
                R3=Tc.to_3x3(); hd=dict(hd); hd['grip']=Tc@Vector(hd['grip'])
                for k in ('fing','palm','pole'): hd[k]=R3@Vector(hd[k])
            if hd is not None and hd.get('space')=='pelvis':
                R3=Tp.to_3x3(); hd=dict(hd); hd['grip']=Tp@Vector(hd['grip'])
                for k in ('fing','palm','pole'): hd[k]=R3@Vector(hd[k])
            if hd is None:
                for n in ['upperarm01','upperarm02','lowerarm01','lowerarm02','wrist']: T[f'{n}.{S}']=Tcl
                Th=Tcl
            else:
                if 'hang' in hd:
                    hd=dict(hd); hd['grip']=(Tcl@L['sh'])+nz(Vector(hd.get('hang_dir',(0,-0.1,-1))))*hd['hang']
                Rh=frame(hd['fing'],hd['palm'])@frame(L['yh'],L['palm']).inverted()
                Sw=Tcl@L['sh']
                if hd.get('bar'):
                    # both hands fixed on a straight bar: swing the elbow until the forearm lines up with the grip,
                    # staying on the side where an overhand (or underhand) grip is possible
                    W=Vector(hd['grip'])-Rh@(L['grip']-L['wr']); ax0=nz(W-Sw); y0=nz(Rh@L['yh']); p0=nz(Rh@L['palm']); th0=nz(p0.cross(y0))
                    want=(105,190) if hd.get('under') else (-15,88)
                    def cost(aa):
                        pl=Matrix.Rotation(aa,3,ax0)@Vector(hd['pole']); Ek=s.ik(Sw,W,L['a'],L['b'],pl); f_=nz(W-Ek); u_=nz(Ek-Sw); n_=u_.cross(f_); sn_=n_.length; n_=nz(n_)
                        dv=abs(math.degrees(math.asin(max(-1,min(1,f_.dot(th0)))))); pp_=p0-f_*p0.dot(f_)
                        pr=math.degrees(math.atan2(pp_.dot(n_)*sg,pp_.dot(f_.cross(n_)))); pr=pr+360 if pr<-90 else pr
                        ex=max(0,want[0]-pr,pr-want[1])
                        return max(0,dv-6)**2+0.03*math.degrees(aa)**2+min(1,sn_*2)*1.2*ex**2
                    if 'plan' in hd: hd['plan'][:]=[cost(math.radians(q*4)) for q in range(-32,33)]
                    if 'swing' in hd: lo_=hi_=hd['swing']
                    else:
                        best=min((cost(math.radians(q*4)),math.radians(q*4)) for q in range(-32,33)); lo_,hi_=best[1]-math.radians(4),best[1]+math.radians(4)
                        for _ in range(16):
                            m1=lo_+(hi_-lo_)/3; m2=hi_-(hi_-lo_)/3
                            if cost(m1)<cost(m2): hi_=m2
                            else: lo_=m1
                    hd=dict(hd); hd['pole']=Matrix.Rotation((lo_+hi_)/2,3,ax0)@Vector(hd['pole'])
                for _k in range(8):
                    W=Vector(hd['grip'])-Rh@(L['grip']-L['wr'])
                    E=s.ik(Sw,W,L['a'],L['b'],hd['pole'])
                    Rn=s.wrist_limit(S,L,Sw,E,W,Rh,hd)
                    if Rn is None: break
                    Rh=Rn
                W=Vector(hd['grip'])-Rh@(L['grip']-L['wr']); E=s.ik(Sw,W,L['a'],L['b'],hd['pole'])
                u=nz(E-Sw); f=nz(W-E); n=u.cross(f)
                if n.length<1e-4: n=Vector(hd.get('hinge',(1,0,0)))
                n=nz(n)
                Rua=frame(u,n)@frame(L['u'],L['h']).inverted()
                Tua=rigid(Rua,L['sh'],Sw)
                Rfa=frame(f,n)@frame(L['f'],L['h']).inverted()
                # twist residual between forearm frame and hand frame about forearm axis
                Rres=Rfa.inverted()@Rh
                q=Rres.to_quaternion(); ax=L['f']
                swing_twist=q.to_swing_twist('Y') if False else None
                # twist angle about rest forearm axis
                v=Vector((q.x,q.y,q.z)); proj=ax*v.dot(ax); tq=Quaternion((q.w,proj.x,proj.y,proj.z)).normalized()
                ang=2*math.atan2(proj.length*(1 if v.dot(ax)>=0 else -1),q.w)
                if ang>math.pi: ang-=2*math.pi
                if ang<-math.pi: ang+=2*math.pi
                Tfa=rigid(Rfa,L['el'],E)
                T[f'upperarm01.{S}']=T[f'upperarm02.{S}']=Tua
                T[f'lowerarm01.{S}']=Tfa@rot_about(L['el'],L['f'],ang*0.35)
                T[f'lowerarm02.{S}']=Tfa@rot_about(L['el'],L['f'],ang*0.75)
                Th=rigid(Rh,L['wr'],W); T[f'wrist.{S}']=Th
            curl=hd.get('curl',0.85) if hd else 0.15
            thumb=hd.get('thumb',0.6) if hd else 0.1
            for n in s.arm.bones.keys():
                if n.endswith('.'+S) and (n.startswith('metacarpal') or n.startswith('finger')):
                    T[n]=Th
            for k in range(2,6):
                cur=Th
                for seg,mx in zip((1,2,3),(1.25,1.45,0.9)):
                    bn=f'finger{k}-{seg}.{S}'; j=s.H[bn]; d=nz(s.Tl[bn]-j)
                    axis=d.cross(L['palm']); cur=cur@rot_about(j,axis,mx*curl); T[bn]=cur
            cur=Th
            for seg,mx in zip((1,2,3),(0.5,0.6,0.7)):
                bn=f'finger1-{seg}.{S}'; j=s.H[bn]; d=nz(s.Tl[bn]-j)
                axis=d.cross(L['palm']); cur=cur@rot_about(j,axis,mx*thumb); T[bn]=cur
            # legs
            fd=feet.get(S)
            if fd is not None and fd.get('space')=='pelvis':
                R3=Tp.to_3x3(); fd=dict(fd); fd['at']=Tp@Vector(fd['at'])
                for k in ('fwd','up','pole'): fd[k]=R3@Vector(fd[k])
            if fd is None:
                for n in s.arm.bones.keys():
                    if n.endswith('.'+S) and (n.startswith(('upperleg','lowerleg','foot','toe'))): T[n]=Tp
            else:
                Hw=Tp@L['hip']; A=Vector(fd['at'])
                K=s.ik(Hw,A,L['la'],L['lb'],fd['pole'])
                u=nz(K-Hw); f=nz(A-K); n=u.cross(f)
                if n.length<1e-3: n=Tp.to_3x3()@Vector((1,0,0))
                n=nz(n)
                h0=Vector((1,0,0))
                Rth=frame(u,n)@frame(L['lu'],h0).inverted(); Rsh=frame(f,n)@frame(L['ll'],h0).inverted()
                T[f'upperleg01.{S}']=T[f'upperleg02.{S}']=rigid(Rth,L['hip'],Hw)
                T[f'lowerleg01.{S}']=T[f'lowerleg02.{S}']=rigid(Rsh,L['kn'],K)
                Rf=frame(fd['fwd'],fd.get('side',(sg,0,0)))@frame(Vector((0,-1,0)),Vector((sg,0,0))).inverted() if 'fwd' in fd else Rsh
                up=fd.get('up')
                if up is not None:
                    fw=nz(fd['fwd']); upv=nz(Vector(up)); x=nz(fw.cross(upv))*-1
                    Rf=frame(fw,x)@frame(Vector((0,-1,0)),Vector((1,0,0))).inverted()
                Tf=rigid(Rf,L['an'],A)
                tb=fd.get('toe',0.0)
                Tt=Tf
                if tb:
                    piv=sum((s.H[f'toe{k}-1.{S}'] for k in range(1,6)),Vector())/5
                    Tt=Tf@rot_about(piv,Vector((1,0,0)),tb)
                for n in s.arm.bones.keys():
                    if n.endswith('.'+S) and n.startswith('foot'): T[n]=Tf
                    if n.endswith('.'+S) and n.startswith('toe'): T[n]=Tt
        for n in s.arm.bones.keys():
            if n not in T: T[n]=Tn
        s.apply(T); s.last_hands=hands; return T
    def wrist_limit(s,S,L,Sw,E,W,Rh,hd):
        """keep the wrist inside what a real one can do. Returns a corrected hand rotation or None if it is fine.
        ext + = bent back; dev = sideways. hd['wr']=(min ext,max ext,max dev); hd['bar']: the thumb axis is fixed by a straight bar."""
        flat=hd.get('curl',0.85)<0.3
        lo,hi,dv=hd.get('wr') or ((-10,84,14) if flat else (-6,16,9))
        lo,hi,dv=(math.radians(v) for v in (lo,hi,dv))
        f=nz(W-E); u=nz(E-Sw); y=nz(Rh@L['yh']); p=nz(Rh@L['palm']); sg=1 if S=='L' else -1
        th=nz(p.cross(y))*sg
        dev=math.asin(max(-1,min(1,f.dot(th)))); done=True
        if not hd.get('bar'):
            # turning of the forearm: palm fully up .. palm fully down
            n=u.cross(f)
            if n.length>0.12:
                n=nz(n); q=f.cross(n); pp=p-f*p.dot(f)
                if pp.length>1e-3:
                    pr=math.degrees(math.atan2(pp.dot(n)*sg,pp.dot(q)))
                    if pr<-90: pr+=360
                    P0,P1=hd.get('pron',(2,184))
                    ex=(pr-P1 if pr>P1 else (pr-P0 if pr<P0 else 0))
                    if abs(ex)>0.8 and not flat:
                        best=None
                        for sn in (1,-1):
                            M=Matrix.Rotation(math.radians(ex*sn),3,f); p2=M@p; pp2=p2-f*p2.dot(f)
                            v=math.degrees(math.atan2(pp2.dot(n)*sg,pp2.dot(q)))
                            v=v if v>=-90 else v+360; e2=max(0,v-P1,P0-v)
                            if best is None or e2<best[0]: best=(e2,M)
                        Rh=best[1]@Rh; y=nz(Rh@L['yh']); p=nz(Rh@L['palm']); th=nz(p.cross(y))*sg; dev=math.asin(max(-1,min(1,f.dot(th)))); done=False
            if abs(dev)>dv+0.01:
                d2=max(-dv,min(dv,dev)); th=nz(nz(th-f*f.dot(th))*math.cos(d2)+f*math.sin(d2)); done=False
                y=nz(y-th*y.dot(th)); p=nz(y.cross(th))*sg if False else nz(p-th*p.dot(th)-y*nz(p-th*p.dot(th)).dot(y))
        fp=f-th*f.dot(th)
        if fp.length<0.2: return None if done else frame(y,p)@frame(L['yh'],L['palm']).inverted()
        fp=nz(fp); ext=math.atan2(fp.dot(p),fp.dot(y)); e2=max(lo,min(hi,ext))
        if abs(e2-ext)>0.01:
            g=nz(p*math.cos(ext)-y*math.sin(ext))
            y=fp*math.cos(e2)-g*math.sin(e2); p=g*math.cos(e2)+fp*math.sin(e2); done=False
        if done: return None
        return frame(y,p)@frame(L['yh'],L['palm']).inverted()
    def ik(s,S,W,a,b,pole):
        d=W-S; L=d.length; L=min(max(L,abs(a-b)+1e-4),a+b-1e-4)
        dn=nz(d); x=(a*a-b*b+L*L)/(2*L); h=math.sqrt(max(a*a-x*x,0))
        p=Vector(pole); p=nz(p-dn*p.dot(dn))
        return S+dn*x+p*h
    def apply(s,T):
        mw=s.rig.matrix_world; mwi=mw.inverted()
        for pb in s.rig.pose.bones:
            b=pb.bone; n=b.name
            Ta=mwi@T[n]@mw   # armature space
            if b.parent:
                Tp=mwi@T[b.parent.name]@mw
                basis=b.matrix_local.inverted()@Tp.inverted()@Ta@b.matrix_local
            else:
                basis=b.matrix_local.inverted()@Ta@b.matrix_local
            pb.matrix_basis=basis
    def key(s,frame_no):
        for pb in s.rig.pose.bones:
            pb.keyframe_insert('location',frame=frame_no); pb.keyframe_insert('rotation_quaternion',frame=frame_no)
