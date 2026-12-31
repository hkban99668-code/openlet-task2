"""Offline diagnostics for A vs C. Run beside round15 and round16 analysis scripts."""
import csv,sys,re,json,statistics,bisect,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'round15'))
from overlap import read,analyze
from boundary import Series,table

HAND=list(range(7,18))+list(range(25,36))
def run(tag,dest):
    p=Path(tag)
    def obs(key):return read(p/'obs'/(key+'.csv'))
    mt=json.loads((p/'metrics.json').read_text())
    wall=[float(r['t_wall']) for r in obs('hand_cmd')]
    cmd=list(obs('hand_cmd'))
    ts=[float(r['hdr_stamp']) for r in cmd]
    txt=(p/'eval.log').read_text(errors='replace')
    raw=[list(map(float,s.split())) for s in re.findall(r'Step \d+: Executing action \[([^\]]+)\]',txt)]
    sent=[list(map(float,s.split())) for s in re.findall(r'INFO: action: \[([^\]]+)\]',txt)]
    refill={int(i):int(f) for i,f in re.findall(r'C_REFILL (\d+) ([01])',txt)}
    candidate=tag.startswith('c')
    assert len(ts)==len(raw)==len(sent)==mt['steps']==650 and all(len(u)==39 for u in raw+sent)
    nonhand=max(abs(raw[k][j]-sent[k][j]) for k in range(len(raw)) for j in range(39) if j not in HAND)
    # NumPy chooses display precision for the entire 39-vector. Report text precision explicitly.
    assert nonhand<1e-7,nonhand
    if candidate:assert sorted(refill)==list(range(100,len(raw),100))
    state=Series(obs('hand_state'))
    flags=list(obs('flags'))
    rows=[];events=[]
    def val(k,j):return float(cmd[k]['LR'[j//11]+str(j%11)])
    errors=[]
    for k in range(650):
        block,offset=divmod(k,100)
        a=block*100
        for j,x in enumerate(HAND):
            t=raw[k][x]
            if refill.get(a,0) and offset<5:
                w=(offset+1)/5
                t=(1-w)*val(a-1,j)+w*t
            errors.append(abs(t-sent[k][x]))
    assert max(errors)<1e-6,max(errors)
    # Limits in deploy_total.yaml, applied by the SG100 publisher after action clipping.
    lo=[0.,-2.62,-1.05,-1.57,0.,-1.05,0.,-1.05,0.,0.,-1.05]*2
    hi=[2.18,0.,1.57,0.,2.18,1.57,2.18,1.57,3.14,2.18,1.57]*2
    clip=[list(map(float,u.split())) for u in re.findall(r'clip action: \[([^\]]+)\]',txt)]
    assert len(clip)==len(cmd)
    sg_err=max(abs(min(hi[j],max(lo[j],clip[k][x]))-val(k,j)) for k in range(len(cmd)) for j,x in enumerate(HAND))
    assert sg_err<1e-6,sg_err
    lifts=list(analyze(p))
    table(dest/(tag+'-lift.csv'),[dict(zip('tag box joint_lift_s start_step end_step sustained_0_5s peak_dz_mm peak_step contact_at_peak sim_gaps wall_pauses'.split(),r)) for r in lifts])
    for box in (1,2):
        poses=Series(r for r in obs('boxes') if 'box_'+str(box)+'/' in r['topic'] and wall[0]<=float(r['t_wall'])<=wall[-1]+1)
        z0=statistics.median(float(r['pz']) for r in poses.r[:8])
        hold=Series(r for r in flags if r['kind']=='held'+str(box))
        score=Series(r for r in flags if r['kind']=='score'+str(box))
        def h(t):return (poses.linear(t,'pz')-z0)*1000
        def sim(t):return poses.linear(t,'t_sim')
        def held(t):return int(hold.at(t)['value'])
        def bit(b):
            return next((t for t,v in zip(score.t,score.r) if wall[0]<=t<=wall[-1]+1 and int(v['value'])&b),None)
        arrival,place=bit(2),bit(4)
        for a in range(100,650,100):
            t=ts[a]
            falls=[val(a-1,j)-raw[a][x] for j,x in [(0,7),(11,25)]]
            eligible=int(min(falls)>=.4)
            if candidate:assert refill[a]==eligible
            loss=next((x for x,r in zip(hold.t,hold.r) if t<=x<=wall[-1] and int(r['value'])==0),None) if held(t) else None
            start=bisect.bisect_right(poses.t,t)-1
            pre=0.0
            if held(t) and h(t)>=5:
                last_change=max(x for x in hold.t if x<=t)
                j=start
                while j>0 and poses.t[j]>=last_change and (float(poses.r[j]['pz'])-z0)*1000>=5:j-=1
                pre=max(0,sim(t)-float(poses.r[min(j+1,start)]['t_sim']))
            def rel(x):return None if x is None else x-t
            def step(x):return None if x is None else bisect.bisect_right(wall,x)-1
            events.append(dict(tag=tag,box=box,edge=a,eligible=eligible,trigger=refill.get(a,0),
                    drop_L=falls[0],drop_R=falls[1],header_dt_ms=(t-ts[a-1])*1000,
                    recv_delay_ms=(wall[a]-t)*1000,held_before=held(t),dz_mm=h(t),pre_joint_s=pre,
                    lost_wall_s=rel(loss),lost_sim_s=None if loss is None else sim(loss)-sim(t),
                    arrive_step=step(arrival),arrive_wall_s=rel(arrival),place_step=step(place),place_wall_s=rel(place)))
            for k in range(a-2,a+7):
                u=ts[k]
                r=dict(tag=tag,edge=a,step=k,trigger=refill.get(a,0),box=box,wall_rel_s=u-t,sim_rel_s=sim(u)-sim(t),dz_mm=h(u),held=held(u),score_bits=int(score.at(u)['value']))
                fb=state.at(u)
                r['feedback_age_ms']=1000*(u-float(fb['t_wall']))
                for j,x in enumerate(HAND):
                    key='LR'[j//11]+str(j%11)
                    r[key+'_raw']=raw[k][x]
                    r[key+'_sent']=sent[k][x]
                    r[key+'_sg100']=val(k,j)
                    r[key+'_fb']=float(fb[key])
                rows.append(r)
    table(dest/(tag+'-hands.csv'),rows)
    table(dest/(tag+'-events.csv'),events)
    with (dest/(tag+'-log.txt')).open('w') as f:
        print(tag,'steps',len(ts),'arm_base_max_text_difference',nonhand,'max_formula_error_rad',max(errors),'max_SG100_error_rad',sg_err,file=f)
        for s in txt.splitlines():
            if 'C_REFILL' in s or re.search(r'Step (0|649): Executing action|average step time:|Episode 1 completed',s):
                print(s.split(' | /')[0][:144],file=f)
        print('score',mt['total'],'valid_rounds',json.loads((p/'scores/average.json').read_text())['valid_rounds'],file=f)
    print(tag,'max_err',max(errors),'score',mt['total'],'held+5',[(r[2],r[3],r[4]) for r in lifts])
    for r in events:
        if r['eligible'] or r['held_before']:print('box/step/eligible/held/dz/pre/loss/arrival/place',*[round(v,4) if isinstance(v,float) else v for v in [r[k] for k in ['box','edge','eligible','held_before','dz_mm','pre_joint_s','lost_wall_s','arrive_step','place_step']]])
if __name__=='__main__':
    for t in sys.argv[2:]:run(t,Path(sys.argv[1]))
