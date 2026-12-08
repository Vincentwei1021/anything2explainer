#!/usr/bin/env python3
"""帧号重排映射（配音重做 / 语速改变后，解说词与字幕块不变时用）：旧时间轴 → 新时间轴。
用法：先把旧的 script/timeline.json 备份为 script/timeline_prev.json（或用 RETIME_OLD 指定），重跑 tts_build.py 得到新 timeline.json，然后
      python3 scripts/retime_map.py            → 打印锚点表（每句 from / 每块 c_k / to 旧 → 新）+ 镜头新区间，写 script/retime_map.json
      python3 scripts/retime_map.py 1217 1247  → 把若干旧帧号按分段线性映射成新帧号（取整）
镜头区间从 分镜表.md 的「| SCxx … | a–b |」行按句 id 反推不可靠，本脚本改为读 src/shots/G*/index.ts 里的旧区间，并按「首句 from−8 / 下一句 from−9 / 章末 to+2」
规则重算——需要在 SHOTS 表里写清每个镜头的首句 / 下一镜头首句（第六片写法见下）。
构建组重排规则：锚点帧直接查表；「锚点 + 偏移」保留偏移；动作时长不变，只挪起点。"""
import json, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD_PATH = os.environ.get('RETIME_OLD', f'{ROOT}/script/timeline_prev.json')
old = json.load(open(OLD_PATH))
new = json.load(open(f'{ROOT}/script/timeline.json'))
O = {s['id']: s for s in old['sentences']}; Nn = {s['id']: s for s in new['sentences']}
pairs = []  # (old, new, label)
ids = [s['id'] for s in old['sentences']]
for i, sid in enumerate(ids):
    o, n = O[sid], Nn[sid]
    pairs.append((o['from'], n['from'], f'{sid}.from'))
    for k, (ob, nb) in enumerate(zip(o['subs'], n['subs'])):
        if k: pairs.append((ob['from'], nb['from'], f'{sid}.c{k+1}'))
    pairs.append((o['to'], n['to'], f'{sid}.to'))
pairs.append((0, 0, 'origin')); pairs.append((old['total_frames'], new['total_frames'], 'TOTAL'))
pairs.sort()
def remap(x: float) -> int:
    for (a0, b0, _), (a1, b1, _) in zip(pairs, pairs[1:]):
        if a0 <= x <= a1:
            return round(b0 + (b1 - b0) * (x - a0) / max(1, a1 - a0))
    return round(x + (pairs[-1][1] - pairs[-1][0]))
if len(sys.argv) > 1:
    for a in sys.argv[1:]: print(a, '→', remap(int(a)))
    sys.exit()
json.dump({'pairs': [{'old': a, 'new': b, 'label': l} for a, b, l in pairs], 'old_total': old['total_frames'], 'new_total': new['total_frames']}, open(f'{ROOT}/script/retime_map.json', 'w'), ensure_ascii=False, indent=0)
print(f'old total {old["total_frames"]} → new total {new["total_frames"]}')
print('| 锚点 | 旧 | 新 | Δ |'); print('|---|---|---|---|')
for a, b, l in pairs:
    if l in ('origin',): continue
    print(f'| {l} | {a} | {b} | {b - a:+d} |')
# 镜头区间（按分镜规则）：首句 from−8 → 下一句 from−9；章末 to+2
print('\n## 镜头区间 旧 → 新（首句 from−8 … 下一句 from−9 / 章末 to+2）')
# 第六片《Eval-First 的 ADLC》的镜头 → 首句 / 下一镜头首句 表（每片按自己的分镜改）：
shots = [('SC01','S01','S03'),('SC02','S03','S04'),('SC03','S04','S07'),('SC04','S07','S08'),('SC05','S08',None),('SC06','S10','S12'),('SC07','S12','S14'),('SC08','S14','S16'),('SC09','S16','S18'),('SC10','S18',None),('SC11','S19','S20'),('SC12','S20','S22'),('SC13','S22','S23'),('SC14','S23','S25'),('SC15','S25','S27'),('SC16','S27','S28'),('SC17','S28',None),('SC18','S29','S31'),('SC19','S31','S33'),('SC20','S33','S34'),('SC21','S34','S36'),('SC22','S36','S37'),('SC23','S37','S38'),('SC24','S38','S39'),('SC25','S39',None)]
last = {'SC05':'S09','SC10':'S18','SC17':'S28','SC25':'S40'}
print('| 镜头 | 旧区间 | 新区间 |'); print('|---|---|---|')
for sc, a, b in shots:
    of = O[a]['from'] - 8; nf = Nn[a]['from'] - 8
    if b: ot = O[b]['from'] - 9; nt = Nn[b]['from'] - 9
    else:
        L = last[sc]; ot = O[L]['to'] + 2; nt = Nn[L]['to'] + 2
        if sc == 'SC25': ot, nt = O[L]['to'] + 23, Nn[L]['to'] + 23
    print(f'| {sc} | {of}–{ot} | {nf}–{nt} |')
