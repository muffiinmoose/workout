import os
F=os.environ.get('FIG','m')
SUF='' if F=='m' else '_'+F
R='/home/claude/r3d/'
def p(name):
    b,e=name.rsplit('.',1); return R+b+SUF+'.'+e
OUT=R+('out' if F=='m' else 'out_'+F)
