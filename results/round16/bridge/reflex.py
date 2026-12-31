"""C: only interpolate 22 SG100 targets on a simultaneous thumb release at an ACT refill."""
HAND = tuple(range(7,18))+tuple(range(25,36))

class Grip:
    def __init__(self, env):
        low, high = env.action_space.low, env.action_space.high
        self.bounds = [(max(float(low[i]),float(env.sg100_joint_min[k])),
                        min(float(high[i]),float(env.sg100_joint_max[k]))) for k,i in enumerate(HAND)]
        self.prev = None
        self.anchor = None
        self.index = 0

    def apply(self, u):
        assert len(u)==39
        pos = self.index % 100
        raw = [float(u[i]) for i in HAND]
        def bounded(x):
            return [min(hi,max(lo,v)) for v,(lo,hi) in zip(x,self.bounds)]
        if pos==0 and self.prev is not None:
            current = bounded(raw)
            trigger = all(self.prev[i]-current[i]>=0.4 for i in (0,11))
            self.anchor = self.prev if trigger else None
            print("C_REFILL",self.index,int(trigger),self.prev[0],self.prev[11],current[0],current[11],flush=True)
        if self.anchor is not None and pos<5:
            k=pos+1
            if k<5:
                for j,i in enumerate(HAND):
                    u[i]=(1-k/5)*self.anchor[j]+(k/5)*raw[j]
            else:
                self.anchor=None
        self.prev = bounded([float(u[i]) for i in HAND])
        self.index+=1
        return u
