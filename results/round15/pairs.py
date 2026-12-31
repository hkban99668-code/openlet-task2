"""Generate the issue 6 paired report from validated local records. Offline only."""
import csv
import json
import sys
from pathlib import Path
from statistics import mean
from overlap import analyze

dest=Path(sys.argv[1])
folder=dest/'metrics'
rows={}
data={}
def load(tag,seed):
    p=Path(tag)
    if not (folder/(tag+'.json')).exists():
        return False
    metrics=json.loads((folder/(tag+'.json')).read_text())
    score=json.loads((folder/(tag+'-average.json')).read_text())
    assert score['valid_rounds']==1 and score['task_id']==2
    assert metrics['tag']==tag and metrics['seed']==score['rounds'][0]['seed']==seed
    assert metrics['total']==score['rounds'][0]['score']
    assert metrics['place']%15==0
    data[tag]=metrics
    if all((p/'obs'/name).is_file() for name in ('hand_cmd.csv','flags.csv','boxes.csv')):
        rows[tag]=list(analyze(p))
    else:
        rows[tag]=[[tag,i,'NA','NA','NA','NA','NA','NA','NA','missing','NA'] for i in (1,2)]
    return True

pairs=[]
for seed in range(28,33):
    a='m112s28' if seed==28 else 'base'+str(seed)
    b='rad'+str(seed)
    if all([load(a,seed),load(b,seed)]):
        pairs.append((seed,a,b))
load('orig28',28)

with (folder/'overlap.csv').open('w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['tag','box','joint_lift_s','start_step','end_step','sustained_0_5s','peak_dz_mm','peak_step','contact_at_peak','sim_gaps','wall_pauses'])
    for rr in rows.values():
        out.writerows(rr)

def placed(t):return data[t]['place']//15
def score(t):return data[t]['total']
def lift(t):
    vals=[r[5] for r in rows[t]]
    return str(vals.count('yes')) if all(x in ('yes','no') for x in vals) else '待核'
def ref(t):return f'[{t}](metrics/{t}-average.json)'
lines=['# 单变量配对与持续抬升诊断', '',
       'A 为 v1.1.2 原策略，B 仅转换手部量纲。两侧各用 ACT 100k，chunk 100，上限 650 步。分差为 B 减 A。放置数按官方放置得分除以 15 计算。持续抬升按箱计，门槛为同一箱的双手接触与箱底升高至少 5 mm 同时连续满足 0.5 仿真秒。此项仅用于复盘，不参与控制或计分。','',
       '## 已结算配对','',
       '|种子|A|B|A 分|B 分|分差|放置数 A / B|持续抬升箱数 A / B|',
       '|---:|---|---|---:|---:|---:|---:|---:|']
for seed,a,b in pairs:
    lines.append(f'|{seed}|{ref(a)}|{ref(b)}|{score(a)}|{score(b)}|{score(b)-score(a):+}|{placed(a)} / {placed(b)}|{lift(a)} / {lift(b)}|')
lines+=['','仅纳入双方都已结算的种子。未配对的单局仍列在下方。','']
for title,group,n in [('同入口 29–32',pairs[1:] if pairs and pairs[0][0]==28 else pairs,4),('含 28 的 28–32',pairs,5)]:
    if not group:continue
    aa=[x[1] for x in group]
    bb=[x[2] for x in group]
    x,y=mean(map(score,aa)),mean(map(score,bb))
    lines.append(f'- {title} 已完成 {len(group)}/{n} 对。均分 A {x:.2f}，B {y:.2f}，差 {y-x:+.2f}。累计放置数 A {sum(map(placed,aa))}，B {sum(map(placed,bb))}。')
lines+=['','29–32 用相同镜像和直接 auto_test 入口，交错顺序，均避开镜像导出。28 的 A 是独立包菜单 3，B 是直接调用，入口和并行负载有差异。临时日志修复的 [orig28](metrics/orig28-average.json) 得 0 分，单列且不计入上述均分。','',
        '## 按箱复核','',
        '|回合|箱|最长交集（仿真秒）|起止步（含）|达标|峰值升高 mm|峰值步|峰值时双手接触|时标缺口|',
        '|---|---:|---:|---:|---|---:|---:|---|---:|']
for tag,rr in rows.items():
    for _,i,s,a,b,ok,dz,k,flag,gaps,pauses in rr:
        steps='—' if a is None else f'{a}–{b}'
        status={'yes':'是','no':'否','partial':'缺测','NA':'缺测'}[ok]
        held={1:'是',0:'否'}.get(flag,'缺测')
        lines.append(f'|[{tag}](metrics/{tag}.json)|{i}|{s}|{steps}|{status}|{dz}|{k}|{held}|{gaps}|')
lines+=['','[逐箱 CSV](metrics/overlap.csv) · [时间对齐代码](overlap.py) · [汇总代码](pairs.py)','',
        '从第一条 SG100 指令到末条后 1 墙钟秒，按每箱前 8 个底面中心高度的中位数定基线。用同箱 bimanual_grasped 的布尔变化沿恢复接触区间，按接收时刻在相邻箱体姿态消息之间线性插值高度和仿真时标。取最长连续交集，步号从 0 起，按最近已发出的指令编号。峰值取首次采样到最高点时的接触状态。短至几个毫秒的数值受采样和消息延迟影响，不代表可靠夹持。','',
        '缺少初始接触状态或观测不足时记 NA。仿真时标倒退、间隔超过 0.1 仿真秒或接收时刻不递增会断开区间，边界超出 0.25 墙钟秒也标记缺口。仅墙钟停顿而仿真时标连续的次数见 CSV 的 wall_pauses。表中 0 秒表示未观测到交集。','',
        '在保留各回合原始记录的工作目录运行 python3 pairs.py REPORT_DIR。REPORT_DIR/metrics 需含已校验的逐局指标和原始结算。原始观测只保留在本机。']
(dest/'PAIRS.md').write_text('\n'.join(lines)+'\n')
