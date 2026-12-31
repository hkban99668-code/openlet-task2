"""Align policy events with recorded ROS feedback. Offline only."""
from pathlib import Path
import csv,sys,re,bisect
def summarize(p):
    def read(key,topic=''):
        with (p/'obs'/(key+'.csv')).open() as f:
            return [r for r in csv.DictReader(f) if topic in r.get('topic','')]
    cmds=read('hand_cmd')
    def align(key,topic=''):
        records=read(key,topic)
        times=[float(v['t_wall']) for v in records]
        return [records[max(0,bisect.bisect_right(times,float(c['t_wall']))-1)] for c in cmds]
    arm=align('eef_fk'); state=align('hand_state'); box=align('boxes','box_2'); base=align('base')
    hands=[align('hands',x+'_hand_base') for x in ['l','r']]
    text=(p/'eval.log').read_text(errors='replace')
    a=[list(map(float,g.split())) for g in re.findall(r'Step \d+: Executing action \[([^\]]+)\]',text)]
    assert all(len(x)==39 for x in a)
    down=next((i for i,u in enumerate(a[:120]) if u[3]>-1.30 and u[21]>-1.30),None)
    if down is None:return []
    close=next((i for i in range(down,min(len(cmds),120)) if min(float(cmds[i][side+'0']) for side in 'LR')>=1.80),None)
    nominal=next((i for i in range(down,min(len(a),120)) if min(a[i][7],a[i][25])*1.57>=1.8),None)
    lift=next((i for i in range((nominal or down)+1,min(len(a),120)) if a[i][3]<max(u[3] for u in a[down:i])-.1 and a[i][21]<max(u[21] for u in a[down:i])-.1),None)
    out=[]
    for phase,i in [('down',down),('close' if close is not None else 'nominal_only',close if close is not None else nominal),('lift',lift)]:
        if i is None or i>=len(cmds): continue
        b=box[i]
        x,y,z,w=[float(b[k]) for k in ('qx','qy','qz','qw')]
        for n,s in enumerate(['L','R']):
            h=hands[n][i]
            dx,dy,dz=[float(h[k])-float(b[k]) for k in ('px','py','pz')]
            lateral=dx*2*(x*y-z*w)+dy*(1-2*x*x-2*z*z)+dz*2*(y*z+x*w)
            out.append(dict(tag=p.name,phase=phase,step=i,side=s,
              base_dy_mm=round(1000*(float(base[i]['py'])-float(b['py'])),2),
              wall_dy_mm=round(1000*(lateral-(.21 if n==0 else -.21)),2),
              hand_z_mm=round(dz*1000,2),
              elbow_target=round(a[i][3+n*18],4),elbow_sensor=round(float(arm[i][s+'_j3']),4),
              thumb_target=round(float(cmds[i][s+'0']),4),thumb_sensor=round(float(state[i][s+'0']),4),
              index_target=round(float(cmds[i][s+'3']),4),index_sensor=round(float(state[i][s+'3']),4)))
    return out
if __name__=='__main__':
    for path in map(Path,sys.argv[1:]):
        rows=summarize(path)
        if rows:
            with (path/'phases.csv').open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
