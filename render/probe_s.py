import sys; sys.argv=[sys.argv[0]]+['__none__']; exec(open('/home/claude/r3d/probe_w.py').read().split("if __name__")[0])
bad=0
for name in exercises.EX:
    for o in list(bpy.data.objects):
        if o.name not in ('body','rig','cam','key','fill','rim','floor'): bpy.data.objects.remove(o,do_unlink=True)
    E=exercises.EX[name](); mm=equip.M(); E.build(dict(mm=mm)); TL=motion.timeline(name,E); tr=[];w=[]
    for i,(t,dd) in enumerate(TL):
        P=motion.pose(E,name,t,B,TL[(i-2)%len(TL)][0]); T=B.pose(P); E.update(t,T,dict(mm=mm)); pts={}
        for S in 'LR':
            L=B.L[S]
            for k,b,j in (('sh','upperarm01.','sh'),('el','lowerarm01.','el'),('wr','wrist.','wr'),('hip','upperleg01.','hip'),('kn','lowerleg01.','kn'),('an','foot.','an')): pts[k+S]=T[b+S]@L[j]
            pts['tip'+S]=T['wrist.'+S]@(L['wr']+L['yh']*0.17); pts['toe'+S]=T['foot.'+S]@(L['an']+Vector((0,-0.2,0)))
            e,dv,pr,_=measure(T,S); hd=P['hand'][S]
            if hd.get('curl',.85)>=.3 and not hd.get('wr') and (e>19 or e<-12 or abs(dv)>20): w.append((name,round(t,2),S,e,dv))
        tr.append(pts)
    n=len(tr); worst=(0,'')
    for k in tr[0]:
        for i in range(n):
            a=(tr[(i+1)%n][k]-tr[i][k]).length; b=(tr[i][k]-tr[i-1][k]).length; c=((tr[(i+1)%n][k]-tr[i][k])-(tr[i][k]-tr[i-1][k])).length
            worst=max(worst,(round(c*100,1),k,i))
    if worst[0]>7 or w: bad+=1; print(name,'accel cm',worst,'wrist',w[:2],len(w))
print('checked',len(exercises.EX),'flag',bad)
