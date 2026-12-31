"""Offline event timing. Read-only analysis of three completed Task 2 runs."""
import bisect, csv, re, sys, math, statistics
from pathlib import Path
from timing import wall
from overlap import read

def fmt(x):
    return round(x,6) if isinstance(x,float) else x

def table(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:fmt(v) for k,v in r.items()})

class Series:
    def __init__(self,rows):
        self.r=sorted(rows,key=lambda a:float(a['t_wall']))
        self.t=[float(a['t_wall']) for a in self.r]
    def at(self,t):
        i=bisect.bisect_right(self.t,t)-1
        if i<0:raise ValueError("no earlier sample")
        return self.r[i]
    def linear(self,t,k):
        i=bisect.bisect_right(self.t,t)
        assert 0<i<len(self.t)
        a,b=self.t[i-1:i+1]
        return float(self.r[i-1][k])+(t-a)/(b-a)*(float(self.r[i][k])-float(self.r[i-1][k]))

def yaw(r):
    x,y,z,w=(float(r['q'+k]) for k in 'xyzw')
    return math.atan2(2*(w*z+x*y),1-2*(y*y+z*z))

def measure(tag,box,edge,last,dest):
    p=Path(tag)
    def source(key):return read(p/'obs'/(key+'.csv'))
    commands=list(source('hand_cmd'))
    stamps=[float(c['hdr_stamp']) for c in commands]
    recv=[float(c['t_wall']) for c in commands]
    assert len(stamps)==650 and stamps==sorted(stamps) and recv==sorted(recv)
    origin=stamps[edge]
    log=(p/'eval.log').read_text(errors='replace')
    clipped=[(wall(t),list(map(float,u.split()))) for t,u in re.findall(r'(20[0-9-]+ [0-9:,]+) - .*?clip action: \[([^\]]+)\]',log)]
    infer={int(i):(wall(t),float(s)) for t,i,s in re.findall(r'(20[0-9-]+ [0-9:,]+) - .*?step (\d+), action infer time: ([0-9.]+)s',log)}
    assert len(clipped)==len(stamps)==len(infer) and all(len(a)==39 for _,a in clipped)
    times=[float(c['t_wall']) for c in commands]
    poses=Series(r for r in source('boxes') if 'box_'+str(box)+'/' in r['topic'] and times[0]<=float(r['t_wall'])<=times[-1]+1)
    z0=statistics.median(float(r['pz']) for r in poses.r[:8])
    def height(t):return 1000*(poses.linear(t,'pz')-z0)
    def sim(t):return poses.linear(t,'t_sim')
    t0=sim(origin)
    flags=list(source('flags'))
    hold=Series(r for r in flags if r['kind']=='held'+str(box))
    score=Series(r for r in flags if r['kind']=='score'+str(box))
    def first_bit(bit):
        return next((t for t,r in zip(score.t,score.r) if times[0]<=t<=times[-1]+1 and int(r['value'])&bit),None)
    arrival,placed=first_bit(2),first_bit(4)
    loss=next(t for t,r in zip(hold.t,hold.r) if recv[last]<=t<recv[last+1] and int(r['value'])==0)
    assert height(loss)>=5
    lo=origin-4
    hi=max(origin+4,loss+4)
    def window(key):return (r for r in source(key) if lo<float(r['t_wall'])<hi)
    arm=Series(window('eef_fk'))
    hand=Series(window('hand_state'))
    base=Series(window('base'))
    vel=Series(r for r in window('misc') if r['kind']=='cmd_vel')
    wrists=list(window('hands'))
    wrists=[Series(r for r in wrists if s+'_hand_base' in r['topic']) for s in 'lr']
    def sample(t):
        z=height(t)
        l,r=[a.at(t) for a in wrists]
        b=base.at(t)
        # Pose finite difference over approximately 60 ms of simulation.
        u=sim(t)
        bl=[float(x['t_sim']) for x in base.r]
        f=bisect.bisect_left(bl,u-.030)
        g=bisect.bisect_left(bl,u+.030)
        assert 0<f<g<len(bl)
        d1,d2=base.r[f],base.r[g]
        v=[(float(d2[k])-float(d1[k]))/(bl[g]-bl[f]) for k in ('px','py')]
        angle=yaw(b)
        w=math.remainder(yaw(d2)-yaw(d1),2*math.pi)/(bl[g]-bl[f])
        m=vel.at(t)
        result=dict(wall_rel_s=t-origin,sim_rel_s=u-t0,dz_mm=z,
            held=int(hold.at(t)['value']),score_bits=int(score.at(t)['value']),
            arrived_seen=int(arrival is not None and arrival<=t),placed_seen=int(placed is not None and placed<=t),
            wrist_distance_mm=1000*math.dist([float(l[k]) for k in ('px','py','pz')],[float(r[k]) for k in ('px','py','pz')]),
            left_z_mm=1000*float(l['pz']),right_z_mm=1000*float(r['pz']),
            cmd_vel_age_ms=(t-float(m['t_wall']))*1000,cmd_vel_x=float(m['a']),cmd_vel_y=float(m['b']),cmd_vel_yaw=float(m['c']),
            base_forward_m_s=v[0]*math.cos(angle)+v[1]*math.sin(angle),
            base_lateral_m_s=v[1]*math.cos(angle)-v[0]*math.sin(angle),base_yaw_rad_s=w,
            hand_age_ms=(t-float(hand.at(t)['t_wall']))*1000,arm_age_ms=(t-float(arm.at(t)['t_wall']))*1000)
        for side in 'LR':
            for j in range(11):result[side+'finger'+str(j)+'_fb']=float(hand.at(t)[side+str(j)])
            for j in range(7):result[side+'arm'+str(j)+'_fb']=float(arm.at(t)[side+'_j'+str(j)])
        return result
    rows=[]
    steps=sorted(set(range(edge-5,edge+6)) | set(range(last-5,last+6)))
    for i in steps:
        t=stamps[i]
        row=dict(tag=tag,box=box,step=i,cmd_header_wall_s=t,recv_rel_s=recv[i]-origin,
            dt_header_ms=(t-stamps[i-1])*1000,dt_recv_ms=(recv[i]-recv[i-1])*1000,
            dt_sim_ms=(sim(t)-sim(stamps[i-1]))*1000,infer_ms=infer[i][1]*1000,
            infer_done_rel_s=infer[i][0]-origin,clip_rel_s=clipped[i][0]-origin)
        row.update(sample(t))
        for n,side in enumerate('LR'):
            for j in range(11):row[side+'finger'+str(j)+'_target']=float(commands[i][side+str(j)])
            for j in range(7):row[side+'arm'+str(j)+'_target']=clipped[i][1][n*18+j]
        for j,k in enumerate(('vx','vy','yaw')):row['base_'+k+'_target']=clipped[i][1][36+j]
        j=bisect.bisect_left(vel.t,t)
        if j<len(vel.t) and vel.t[j]<stamps[i+1]:
            row['next_cmd_vel_delay_ms']=(vel.t[j]-t)*1000
            for k,name in zip('abc',('vx','vy','yaw')):
                row['next_cmd_vel_'+name]=float(vel.r[j][k])
        else:
            for name in ('delay_ms','vx','vy','yaw'):row['next_cmd_vel_'+name]='NA'
        rows.append(row)
    table(dest/(tag+'-boundary.csv'),rows)
    peak=max(poses.r,key=lambda r:float(r['pz']))
    peak_t=float(peak['t_wall'])
    # Count only a subsequent downward threshold crossing, not a transient dip before the peak.
    def drop(threshold):
        for j in range(bisect.bisect_right(poses.t,peak_t),len(poses.t)):
            a,b=poses.t[j-1:j+1]
            h1,h2=[1000*(float(x['pz'])-z0) for x in poses.r[j-1:j+1]]
            if h1>=threshold>h2:return a+(b-a)*(h1-threshold)/(h1-h2)
    events=[('arrived',arrival),('peak',peak_t),('peak_minus_5mm',drop(height(peak_t)-5)),('before_refill',stamps[edge-1]),
            ('first_header',origin),('first_observed',recv[edge]),('lost',loss),('below_5mm',drop(5)),('placed',placed)]
    ev=[]
    for event,t in events:
        if t is None:continue
        row=dict(tag=tag,box=box,event=event,header_step=bisect.bisect_right(stamps,t)-1,recv_step=bisect.bisect_right(recv,t)-1,
            wall_rel_s=t-origin,sim_rel_s=sim(t)-t0,dz_mm=height(t),held=int(hold.at(t)['value']),score_bits=int(score.at(t)['value']))
        ev.append(row)
    ev.sort(key=lambda r:r['wall_rel_s'])
    table(dest/(tag+'-events.csv'),ev)
    samples=[]
    for k in sorted({origin+x/1000 for x in range(-50,411,10)} | {loss+x/1000 for x in range(-250,201,10)} | {loss,origin,recv[edge]}):
        samples.append(dict(tag=tag,box=box,header_step=bisect.bisect_right(stamps,k)-1,**sample(k)))
    table(dest/(tag+'-transient.csv'),samples)
    print(tag,'median dt and infer ms (window excluding refill)',*[round(statistics.median(r[key] for r in rows[:11] if r['step']!=edge),2) for key in ['dt_header_ms','infer_ms']])
    for e in ev:print(e['event'],e['header_step'],e['recv_step'],*[round(e[k],5) for k in ['wall_rel_s','sim_rel_s','dz_mm','held','score_bits']])

if __name__=='__main__':
    dest=Path(sys.argv[1])
    for case in [('base30',2,100,100),('base31',1,300,300),('rad31',2,100,130)]:
        measure(*case,dest)
