from reflex import Grip,HAND
from types import SimpleNamespace as NS
env=NS(action_space=NS(low=[-4]*39,high=[4]*39),sg100_joint_min=[-3]*22,sg100_joint_max=[3]*22)
for a,b,active in [(0.55,0.55,True),(0.6,0.6,True),(0.61,0.5,False),(0.5,0.601,False),(1.,1.,False)]:
    g=Grip(env)
    old=[1.]*39
    for _ in range(100):assert g.apply(old.copy())==old
    for k in range(1,8):
        raw=[j*.01+k*.005 for j in range(39)]
        raw[7],raw[25]=a,b
        out=g.apply(raw.copy())
        for j in range(39):
            expected=(1-k/5)+k/5*raw[j] if active and j in HAND and k<5 else raw[j]
            assert abs(out[j]-expected)<1e-9
        if k==5:assert raw==out
    assert Grip(env).apply(raw.copy())==raw
g=Grip(env)
for i in range(301):
    q=[1. if i%100 else 0. for _ in range(39)]
    result=g.apply(q.copy())
    assert abs(result[7]-(.8 if i and i%100==0 else q[7]))<1e-8
print('PASS: both, exact threshold, either below threshold, no release, step 5, reset, arms/base, repeated refill')
