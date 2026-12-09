import React from 'react';
import {useCurrentFrame} from 'remotion';
import {VIDEO} from '../config';
import {FONT_HEAVY} from './lib';
import {kf} from './easing';
import {fitChapterLabel} from './textfit';
import {TOTAL_FRAMES, CHAPTER_STARTS, SENTENCES} from './timeline';

/**
 * 底部章节进度条（半透明条体 y687–720、填充右缘 x=1280·N/TOTAL、n−1 根分隔线、章节名粗黑斜体 24px）。
 * 章节分隔线、标题中心与标题宽度都按 timeline.ts 的真实时间区间计算；当前章高亮保持到片尾。章名 ≤6 字为宜。
 */
export const PROGRESS_ALPHA = 0.52;
export const FILL_RGBA = 'rgba(190,170,250,0.52)';
export const TRACK_RGBA = 'rgba(243,243,243,0.32)';
export const BAR_TOP = 687;
export const BAR_H = 720 - BAR_TOP;
export const DIVIDER_W = 4;
export const LABEL_SIZE = 24;
// 当前章高亮切在**章节卡起始帧**（上一章末句 to+3），不是本章首句帧——否则章节卡宣告新章的 45 帧里进度条还亮着上一章（QC v1 C2 #1；lessons「覆盖层」）
const cardStart = (c: {n: number; from: number}) => {
  const prev = [...SENTENCES].reverse().find((x) => x.chapter < c.n);
  return prev ? prev.to + 3 : c.from;
};
// 第一章的可视区间从片头 x=0 开始；后续边界与章节卡切换帧对齐。
const CHAPTER_BOUNDS = CHAPTER_STARTS.map((c, i) => (i === 0 ? 0 : cardStart(c)));
const frameToX = (frame: number) => Math.round((1280 * frame) / TOTAL_FRAMES);
export const DIVIDERS = CHAPTER_BOUNDS.slice(1).map(frameToX);
export const CHAPTERS = CHAPTER_STARTS.map((c, i) => {
  const left = frameToX(CHAPTER_BOUNDS[i] ?? 0);
  const right = frameToX(CHAPTER_BOUNDS[i + 1] ?? TOTAL_FRAMES);
  const width = Math.max(0, right - left);
  return {
    n: c.n,
    left,
    width,
    from: i === 0 ? c.from : cardStart(c),
    label: fitChapterLabel(c.title, VIDEO.chapterShortTitles[c.n], width, LABEL_SIZE),
  };
});
export const CHAPTER_HIGHLIGHT_END = TOTAL_FRAMES + 1;
export const LABEL_SCALE_Y = 0.9;
export const LABEL_TOP = 690.5;
export const LABEL_SKEW = -10;
export const LABEL_DIM_ALPHA = 0.55;

export const currentChapter = (N: number) => {
  if (N >= CHAPTER_HIGHLIGHT_END) return -1;
  let idx = -1;
  for (let i = 0; i < CHAPTERS.length; i++) if (N >= CHAPTERS[i].from) idx = i;
  return idx; // 片头（第一章开始前）无高亮
};

export const ProgressBar: React.FC<{dimKf?: Array<[number, number]>; frame?: number}> = ({dimKf = [], frame}) => {
  const cur = useCurrentFrame();
  const N = frame ?? cur + 1;
  const fillW = (1280 * N) / TOTAL_FRAMES;
  const dim = dimKf.length ? kf(N, dimKf) : 1;
  const ch = currentChapter(N);
  const active = CHAPTERS[ch];
  return (
    <div style={{position: 'absolute', left: 0, top: BAR_TOP, width: 1280, height: BAR_H, pointerEvents: 'none'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1280, height: BAR_H, transform: 'translateY(0.25px)'}}>
        <div style={{position: 'absolute', left: fillW, top: 0, width: 1280 - fillW, height: BAR_H, background: TRACK_RGBA}} />
        <div style={{position: 'absolute', left: 0, top: 0, width: fillW, height: BAR_H, background: FILL_RGBA}} />
        {dim < 0.999 ? <div style={{position: 'absolute', left: 0, top: 0, width: 1280, height: BAR_H, background: '#000', opacity: 1 - dim}} /> : null}
      </div>
      {DIVIDERS.map((x, i) => (
        <div key={i} style={{position: 'absolute', left: x - DIVIDER_W / 2, top: 693 - BAR_TOP, width: DIVIDER_W, height: 22, background: 'rgba(255,255,255,0.9)'}} />
      ))}
      {/* 没有文字可高亮时，用细线标出当前章，不改变分段宽度。 */}
      {active && !active.label && (
        <div style={{position: 'absolute', left: active.left, bottom: 0, width: active.width, height: 2, background: '#fff'}} />
      )}
      {CHAPTERS.map((c, i) => c.label && (
        <div key={c.n} style={{position: 'absolute', left: c.left, top: 0, width: c.width, height: BAR_H, overflow: 'hidden'}}>
          <div
            style={{
              position: 'absolute', left: '50%', top: LABEL_TOP - BAR_TOP,
              transform: `translateX(-50%) skewX(${LABEL_SKEW}deg) scaleY(${LABEL_SCALE_Y})`, transformOrigin: '50% 50%',
              whiteSpace: 'nowrap', fontFamily: FONT_HEAVY, fontWeight: 900, fontSize: c.label.fontSize, lineHeight: 1,
              color: i === ch ? 'rgba(255,255,255,1)' : `rgba(255,255,255,${LABEL_DIM_ALPHA})`,
            }}
          >
            {c.label.text}
          </div>
        </div>
      ))}
    </div>
  );
};
