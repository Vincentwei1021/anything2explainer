#!/usr/bin/env python3
"""按帧号排列 f_*.jpg 和 frame_*.jpg，每 step 张抽一张生成 QC 缩略图 HTML。用法：sheet.py <frames_dir> <out.html> [step=60] [cols=6]"""
import html
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import quote

d, out = sys.argv[1], sys.argv[2]
step = int(sys.argv[3]) if len(sys.argv) > 3 else 60
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 6
frames = []
for path in Path(d).glob('*.jpg'):
    match = re.fullmatch(r'(?:f|frame)_([0-9]+)\.jpg', path.name)
    if match and path.is_file():
        frames.append((int(match[1]), path.name))
frames.sort()
rel = os.path.relpath(d, os.path.dirname(os.path.abspath(out)))
image_dir = quote(rel.replace(os.sep, '/'), safe='/')
tl = None
tlp = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'script', 'timeline.json')
if os.path.exists(tlp):
    with open(tlp, encoding='utf-8') as timeline:
        tl = json.load(timeline)
def sent_at(n):
    if not tl: return ''
    for s in tl['sentences']:
        # 解说词可能来自用户给的文章/调研摘录，转义后再进 HTML
        if s['from'] <= n <= s['to']: return html.escape(f"{s['id']} {s['text'][:18]}")
    return ''
cells = []
for i in range(0, len(frames), step):
    n, name = frames[i]
    src = html.escape(f'{image_dir}/{name}', quote=True)
    cells.append(f'<div class="c"><img loading="lazy" src="{src}"><div class="l">f{n} ({n/30:.1f}s) <span>{sent_at(n)}</span></div></div>')
page = f'''<!doctype html><meta charset="utf-8"><title>sheet</title>
<style>body{{background:#111;color:#ddd;font:12px/1.4 -apple-system,sans-serif;margin:8px}} .g{{display:grid;grid-template-columns:repeat({cols},1fr);gap:6px}} .c img{{width:100%;display:block}} .l{{padding:2px 0 6px}} .l span{{color:#9a8}}</style>
<h3>成片缩略图 · 每 {step} 帧一张 · 共 {len(frames)} 帧</h3><div class="g">{''.join(cells)}</div>'''
Path(out).write_text(page, encoding='utf-8')
print('sheet', out, len(cells), 'cells')
