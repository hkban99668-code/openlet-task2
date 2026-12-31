"""Convert only the SG100 features of the unscaled ACT 100k checkpoint."""
class Grip:
    def observe(self, obs):
        q = obs['observation.state'].clone()
        for start in (7, 25):
            q[...,start:start+11] /= 1.57
        obs['observation.state'] = q

    def apply(self, u):
        for start in (7, 25):
            u[start:start+11] *= 1.57
        return u
