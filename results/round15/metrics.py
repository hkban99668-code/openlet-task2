"""Offline diagnostics only. Never used by the policy."""
import datetime
import argparse,bisect,csv,json,re,math,statistics
from pathlib import Path

def measure(p):
    def read(name):
        with (p/'obs'/(name+'.csv')).open() as f: return list(csv.DictReader(f))
    commands=read('hand_cmd')
    text=(p/'eval.log').read_text(errors='replace')
    actions=list(map(int,re.findall(r'Step (\d+): Executing action',text)))
    assert actions==list(range(len(actions))) and len(actions)>1
    params=(p/'deploy.yaml').read_text()
    requested=int(re.search(r'start_seed: (\d+)',params)[1])
    table=json.loads((p/'scores/average.json').read_text())
    assert table['valid_rounds']==1 and table['model_name']=='r15'+p.name
    rnd=table['rounds'][0]
    assert rnd['task_id']==2 and rnd['seed']==requested
    assert rnd['finish_reason']=='success' or len(actions)==650
    t0=float(commands[0]['t_wall']); t1=float(commands[-1]['t_wall'])
    flags=read('flags'); boxes=read('boxes')
    dt=float(re.findall('average step time: ([0-9.]+)s',text)[-1])
    r=dict(tag=p.name,seed=requested,steps=len(actions),commands=len(commands),wall_hz=round(1/dt,3),
           total=rnd['score'],**rnd['score_values']['components'])
    base=read('base'); xt=[float(b['t_wall']) for b in base]; yt=[float(b['t_sim']) for b in base]
    def sim(t):
        j=min(max(1,bisect.bisect_right(xt,t)),len(xt)-1)
        return yt[j-1]+(t-xt[j-1])*(yt[j]-yt[j-1])/max(1e-8,xt[j]-xt[j-1])
    r['sim_hz']=round((len(commands)-1)/(sim(t1)-sim(t0)),3)
    r['reason']=rnd['finish_reason']
    for i in (1,2):
        z=[(float(b['t_wall']),float(b['pz'])) for b in boxes if 'box_%s/'%i in b['topic'] and t0<=float(b['t_wall'])<=t1+1.0]
        z0=statistics.median(b[1] for b in z[:8])
        # The simulator publishes bimanual_grasped only on transitions.
        runs=[]; first=None
        for f in flags:
            if f['kind']!='held%d'%i: continue
            t=float(f['t_wall'])
            if not t0<=t<=t1+1.0: continue
            if f['value']=='1' and first is None: first=t
            if f['value']=='0' and first is not None:
                runs.append((first,t)); first=None
        if first is not None:runs.append((first,min(xt[-1],t1+1.0)))
        r['holds%d'%i]=len(runs)
        raised=[]; since=None
        for t,h in z:
            if h-z0>=.05:
                if since is None:since=t
                raised.append(sim(t)-sim(since))
            else:since=None
        r['above50mm_%d_s'%i]=round(max([0]+raised),4)
        r['held%d_s'%i]=round(max([0]+[sim(b)-sim(a) for a,b in runs]),4)
        r['dz%d_mm'%i]=round((max(b[1] for b in z)-z0)*1000,2)
        r['held%d_dz_mm'%i]=round(1000*max([0]+[h-z0 for t,h in z if any(a<=t<=b for a,b in runs)]),2)
    end=re.findall(r'(20[0-9-]+ [0-9:,]+) - .*Step [0-9]+: Executing action',text)[-1]
    t=datetime.datetime.strptime(end,'%Y-%m-%d %H:%M:%S,%f').replace(tzinfo=datetime.timezone(datetime.timedelta(hours=8)))
    event=re.findall(r'\[([0-9.]+)\]: model entry: task 2 seed [0-9]+ score=',(p/'sim.log').read_text(errors='replace'))
    if event:r['last_command_to_score_wall_s']=round(float(event[-1])-t.timestamp(),3)
    return r
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('paths',type=Path,nargs='+')
    for path in parser.parse_args().paths:
        result=measure(path)
        print(json.dumps(result))
        (path/'metrics.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
