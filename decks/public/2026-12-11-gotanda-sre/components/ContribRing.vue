<script setup lang="ts">
import type { Component } from 'vue'
import { mulberry32, type Point, segment, wobbly } from '../lib/hand'
import markBlack from '../images/github-invertocat-black.svg'
import markWhite from '../images/github-invertocat-white.svg'
import avatar from '../images/icon.jpeg'
import PhBookOpenText from '~icons/ph/book-open-text'
import PhChats from '~icons/ph/chats'
import PhCopy from '~icons/ph/copy'
import PhEyeSlash from '~icons/ph/eye-slash'
import PhGhost from '~icons/ph/ghost'
import PhStack from '~icons/ph/stack'
import PhTrafficCone from '~icons/ph/traffic-cone'

const props = withDefaults(defineProps<{ stage?: number }>(), { stage: 0 })

const W = 1000
const H = 460
const CX = 500
const CY = 250
const RX = 365
const RY = 160
const BOX_W = 128
const BOX_H = 42
const GAP = 8
const BAND_L = 320
const BAND_R = 680

type Owner = 'contributor' | 'github' | 'maintainer'
const stages: { label: string, deg: number, owner: Owner }[] = [
  { label: '公開される', deg: -74, owner: 'github' },
  { label: 'Issueが立つ', deg: -106, owner: 'github' },
  { label: '担当を名乗る', deg: -145, owner: 'contributor' },
  { label: 'PRを出す', deg: 145, owner: 'contributor' },
  { label: 'PRが開く', deg: 106, owner: 'github' },
  { label: 'CIが回る', deg: 74, owner: 'github' },
  { label: 'レビュー', deg: 35, owner: 'maintainer' },
  { label: 'マージ', deg: -35, owner: 'maintainer' },
]
const extras: { label: string, at: Point, owner: Owner }[] = [
  { label: 'Issueを立てる', at: [765, 66], owner: 'maintainer' },
  { label: '修正する', at: [190, 414], owner: 'contributor' },
]

const rad = (deg: number) => (deg * Math.PI) / 180
const onRing = (deg: number): Point => [CX + RX * Math.cos(rad(deg)), CY + RY * Math.sin(rad(deg))]
const inBox = ([x, y]: Point, [bx, by]: Point) =>
  Math.abs(x - bx) < BOX_W / 2 + GAP && Math.abs(y - by) < BOX_H / 2 + GAP

const rand = mulberry32(7)

type Side = 'top' | 'right' | 'bottom' | 'left'
interface Tail { side: Side, base: number, tip: Point }

function roundedBox([x, y]: Point, bw = BOX_W, bh = BOX_H, tail?: Tail) {
  const w = bw / 2
  const h = bh / 2
  const r = 9
  const corner = (cx: number, cy: number, from: number): Point[] =>
    [0, 1, 2, 3].map(i => [cx + r * Math.cos(rad(from + i * 30)), cy + r * Math.sin(rad(from + i * 30))])
  const edge = (side: Side, [ax, ay]: Point, [bx, by]: Point, n: number): Point[] => {
    if (tail?.side !== side) return segment(ax, ay, bx, by, n)
    const half = 11 * Math.sign(bx - ax + by - ay)
    const [p1, p2]: Point[] = ay === by
      ? [[tail.base - half, ay], [tail.base + half, ay]]
      : [[ax, tail.base - half], [ax, tail.base + half]]
    return [...segment(ax, ay, ...p1, 3), tail.tip, ...segment(...p2, bx, by, 3)]
  }
  const pts: Point[] = [
    ...edge('top', [x - w + r, y - h], [x + w - r, y - h], 6),
    ...corner(x + w - r, y - h + r, -90),
    ...edge('right', [x + w, y - h + r], [x + w, y + h - r], 2),
    ...corner(x + w - r, y + h - r, 0),
    ...edge('bottom', [x + w - r, y + h], [x - w + r, y + h], 6),
    ...corner(x - w + r, y + h - r, 90),
    ...edge('left', [x - w, y + h - r], [x - w, y - h + r], 2),
    ...corner(x - w + r, y - h + r, 180),
  ]
  return wobbly(pts, 1.1, rand, true)
}

function openArrowHead(points: Point[]) {
  const [ex, ey] = points[points.length - 1]
  const [px, py] = points[Math.max(points.length - 4, 0)]
  const a = Math.atan2(ey - py, ex - px)
  const wing = (s: number): Point => [ex - 13 * Math.cos(a + s * 0.45), ey - 13 * Math.sin(a + s * 0.45)]
  return `${wobbly([wing(1), [ex, ey]], 0.6, rand)} ${wobbly([[ex, ey], wing(-1)], 0.6, rand).replace('M', 'L')}`
}

function arcOutsideBoxes(from: number, to: number): Point[] {
  const a = stages[from].deg
  let b = stages[to].deg
  while (b > a) b -= 360
  const start = onRing(a)
  const end = onRing(b)
  const steps = 60
  return Array.from({ length: steps + 1 }, (_, i) => onRing(a + ((b - a) * i) / steps))
    .filter(p => !inBox(p, start) && !inBox(p, end))
}

function stroke(points: Point[]) {
  return [wobbly(points, 1.2, rand), wobbly(points, 1.6, rand)]
}

function curve(s: Point, c: Point, e: Point, n = 24): Point[] {
  return Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n
    return [
      (1 - t) ** 2 * s[0] + 2 * (1 - t) * t * c[0] + t ** 2 * e[0],
      (1 - t) ** 2 * s[1] + 2 * (1 - t) * t * c[1] + t ** 2 * e[1],
    ]
  })
}

const boxes = [...stages.map(s => ({ ...s, at: onRing(s.deg) })), ...extras]
  .map(b => ({ ...b, d: [roundedBox(b.at), roundedBox(b.at)] }))
// 公開から次の Issue へは、メンテナが Issue を立てる箱を経由するので円周ではつながない
const arrows = stages.slice(1).map((_, i) => {
  const pts = arcOutsideBoxes(i + 1, (i + 2) % stages.length)
  return { d: stroke(pts), head: openArrowHead(pts) }
})

function link(pts: Point[], label: string, at: Point, kind = '') {
  return { d: stroke(pts), head: openArrowHead(pts), label, at, kind }
}

const [release, issue, claim, send, pr, ci, review, merge] = stages.map(st => onRing(st.deg))
const [open, fix] = extras.map(e => e.at)
const requestPts = curve([review[0] - BOX_W / 2 - 6, review[1] + 6], [330, 320], [fix[0] + 50, fix[1] - BOX_H / 2 - 6])
const links = [
  link(curve([open[0] - BOX_W / 2 - 6, open[1] - 6], [560, 36], [issue[0] + 30, issue[1] - BOX_H / 2 - 6]), '', [0, 0]),
  link(curve([release[0] + BOX_W / 2 + 4, release[1] + 2], [720, 118], [open[0] - 10, open[1] + BOX_H / 2 + 6]), '次のIssueへ', [674, 142], 'next end'),
  link(requestPts, '修正を依頼', [560, 326], 'rework'),
  link(curve([fix[0] + BOX_W / 2 + 6, fix[1] + 6], [292, fix[1] + 8], [pr[0] - BOX_W / 2 - 6, fix[1] + 6]), 'PRを更新', [276, 452], 'rework'),
]

const regions = [
  { owner: 'contributor', x: 0, w: BAND_L, label: 'コントリビューター', labelW: 180 },
  { owner: 'github', x: BAND_L, w: BAND_R - BAND_L, label: 'GitHub', labelW: 76 },
  { owner: 'maintainer', x: BAND_R, w: W - BAND_R, label: 'メンテナ', labelW: 80 },
]
const borders = [BAND_L, BAND_R].map(x => wobbly(segment(x, 0, x, H, 20), 1.6, rand))
const ICON = 24
const iconX = (r: typeof regions[number]) => r.x + r.w / 2 - r.labelW / 2 - ICON - 6

const corner = ([x, y]: Point, sx: number, sy: number): Point => [x + sx * BOX_W / 2, y + sy * BOX_H / 2]
const problems: { at: Point, lines: string[], c: Point, side: Side, base: number, icon: Component, iconAt: Point }[] = [
  { at: onRing(-122), lines: ['1つのIssueに複数のPRが来る'], c: [500, 180], side: 'left', base: 172, icon: PhCopy, iconAt: [640, 214] },
  { at: corner(claim, 1, 1), lines: ['着手を宣言せずにPRが来る'], c: [480, 190], side: 'left', base: 188, icon: PhEyeSlash, iconAt: [612, 220] },
  { at: corner(send, 1, -1), lines: ['1人が何本もPRを抱える'], c: [480, 280], side: 'left', base: 290, icon: PhStack, iconAt: [606, 250] },
  { at: corner(ci, 1, -1), lines: ['PRが重なりCIがパンクして進まない'], c: [500, 272], side: 'bottom', base: 640, icon: PhTrafficCone, iconAt: [352, 236] },
  { at: requestPts[9], lines: ['テストの程度が分からず', '確認を聞き返す往復'], c: [470, 252], side: 'bottom', base: 470, icon: PhChats, iconAt: [600, 212] },
  { at: requestPts[18], lines: ['修正依頼してから音信不通のPR'], c: [500, 280], side: 'bottom', base: 386, icon: PhGhost, iconAt: [640, 240] },
  { at: corner(merge, -1, 1), lines: ['ドキュメント修正が忘れられがち'], c: [500, 200], side: 'right', base: 192, icon: PhBookOpenText, iconAt: [352, 168] },
]
const MARK_R = 13
const LINE = 26
const P_ICON = 44
const textW = (t: string) => [...t].reduce((w, ch) => w + (ch.charCodeAt(0) < 128 ? 11 : 20), 0)

function bubble({ at, lines, c, side, base }: typeof problems[number]) {
  const w = Math.max(...lines.map(textW)) + 28
  const h = lines.length * LINE + 18
  const mid: Point = side === 'top' || side === 'bottom'
    ? [base, c[1] + (side === 'top' ? -h : h) / 2]
    : [c[0] + (side === 'left' ? -w : w) / 2, base]
  const len = Math.hypot(mid[0] - at[0], mid[1] - at[1])
  const reach = MARK_R + 4
  const tip: Point = [at[0] + (mid[0] - at[0]) * reach / len, at[1] + (mid[1] - at[1]) * reach / len]
  return [roundedBox(c, w, h, { side, base, tip }), roundedBox(c, w, h, { side, base, tip })]
}

const marks = problems.map((pb, i) => ({
  ...pb,
  num: String(i + 1),
  ring: wobbly(Array.from({ length: 19 }, (_, k): Point => [pb.at[0] + MARK_R * Math.cos(rad(k * 20)), pb.at[1] + MARK_R * Math.sin(rad(k * 20))]), 0.9, rand),
}))
const bubbles = problems.map(bubble)
</script>

<template>
  <svg class="contrib-ring" :viewBox="`0 0 ${W} ${H}`" role="img" aria-label="中央の帯がGitHub、左がコントリビューター、右がメンテナ。Issueを立ててから公開されるまでが一周する輪">
    <rect v-for="r in regions" :key="r.owner" :x="r.x" y="0" :width="r.w" :height="H" :class="['region', r.owner]" />
    <path v-for="(d, i) in borders" :key="i" :d="d" class="border" />
    <text v-for="r in regions" :key="r.label" :x="r.x + r.w / 2" y="24" class="region-name">{{ r.label }}</text>
    <ph-users-three :x="iconX(regions[0])" y="4" :width="ICON" :height="ICON" class="region-icon" />
    <image :href="markBlack" :x="iconX(regions[1])" y="4" :width="ICON" :height="ICON" class="mark-light" />
    <image :href="markWhite" :x="iconX(regions[1])" y="4" :width="ICON" :height="ICON" class="mark-dark" />
    <clipPath id="cr-avatar">
      <circle :cx="iconX(regions[2]) + ICON / 2" :cy="4 + ICON / 2" :r="ICON / 2" />
    </clipPath>
    <image :href="avatar" :x="iconX(regions[2])" y="4" :width="ICON" :height="ICON" clip-path="url(#cr-avatar)" preserveAspectRatio="xMidYMid slice" />

    <g v-for="(a, i) in arrows" :key="i" class="arrow">
      <path :d="a.d[0]" />
      <path :d="a.d[1]" class="retrace" />
      <path :d="a.head" />
    </g>

    <g v-for="l in links" :key="l.label + l.at[0]" :class="['arrow', l.kind]">
      <path :d="l.d[0]" />
      <path :d="l.d[1]" class="retrace" />
      <path :d="l.head" />
      <text v-if="l.label" :x="l.at[0]" :y="l.at[1]" class="link-label">{{ l.label }}</text>
    </g>

    <g v-for="b in boxes" :key="b.label" :class="['box', b.owner]">
      <path :d="b.d[0]" class="box-bg" />
      <path :d="b.d[1]" class="retrace" />
      <text :x="b.at[0]" :y="b.at[1] + 6" class="box-label">{{ b.label }}</text>
    </g>

    <g v-for="(m, i) in marks" v-show="i < props.stage" :key="m.num" class="problem">
      <path :d="m.ring" class="mark" />
      <text :x="m.at[0]" :y="m.at[1] + 5.5" class="mark-num">{{ m.num }}</text>
    </g>

    <g v-for="(m, i) in marks" v-show="i === props.stage - 1" :key="'b' + m.num" class="bubble">
      <path :d="bubbles[i][0]" class="bubble-bg" />
      <path :d="bubbles[i][1]" class="retrace" />
      <circle :cx="m.iconAt[0]" :cy="m.iconAt[1]" :r="P_ICON / 2 + 2" class="icon-bg" />
      <component :is="m.icon" :x="m.iconAt[0] - P_ICON / 2" :y="m.iconAt[1] - P_ICON / 2" :width="P_ICON" :height="P_ICON" class="problem-icon" />
      <text v-for="(ln, k) in m.lines" :key="k" :x="m.c[0]" :y="m.c[1] + 7 + (k - (m.lines.length - 1) / 2) * LINE" class="bubble-text">{{ ln }}</text>
    </g>
  </svg>
</template>

<style scoped>
.contrib-ring {
  width: 100%;
  font-family: inherit;
}

path {
  fill: none;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.retrace {
  opacity: 0.45;
}

.region.contributor {
  fill: color-mix(in srgb, var(--yano-accent) 5%, transparent);
}

.region.github {
  fill: color-mix(in srgb, var(--yano-muted) 9%, transparent);
}

.region.maintainer {
  fill: color-mix(in srgb, var(--deck-maintainer) 7%, transparent);
}

.border {
  stroke: var(--yano-muted);
  stroke-width: 1.6;
  stroke-dasharray: 8 7;
}


.region-name {
  font-size: 20px;
  text-anchor: middle;
  fill: var(--yano-accent);
  stroke: var(--yano-accent);
  stroke-width: 0.65;
}

.box path {
  stroke: var(--yano-accent);
  stroke-width: 2;
}

.box .box-bg {
  fill: color-mix(in srgb, var(--yano-accent-soft) 45%, transparent);
}

.box.maintainer path {
  stroke: var(--deck-maintainer);
}

.box.maintainer .box-bg {
  fill: color-mix(in srgb, var(--deck-maintainer) 10%, transparent);
}

.box.github path {
  stroke: var(--yano-muted);
}

.box.github .box-bg {
  fill: color-mix(in srgb, var(--yano-muted) 7%, transparent);
}

.box-label {
  font-size: 17px;
  text-anchor: middle;
  fill: currentColor;
  stroke: currentColor;
  stroke-width: 0.55;
}

.arrow path {
  stroke: var(--yano-muted);
  stroke-width: 2;
}



.arrow.rework path {
  stroke: var(--yano-accent);
}

.region-icon {
  color: var(--yano-accent);
}

.mark-dark,
:global(html.dark) .mark-light {
  display: none;
}

:global(html.dark) .mark-dark {
  display: inline;
}

.arrow.next path {
  stroke-dasharray: 3 5;
}

.link-label {
  font-size: 16px;
  text-anchor: middle;
  fill: var(--yano-muted);
  stroke: var(--yano-muted);
  stroke-width: 0.5;
}

.arrow.rework .link-label {
  fill: var(--yano-accent);
  stroke: var(--yano-accent);
}
.arrow.end .link-label {
  text-anchor: end;
}
.problem .mark {
  fill: var(--slidev-theme-background, white);
  stroke: var(--yano-emphasis);
  stroke-width: 2.2;
}

.mark-num {
  font-size: 16px;
  text-anchor: middle;
  fill: var(--yano-emphasis);
  stroke: var(--yano-emphasis);
  stroke-width: 0.5;
}

.bubble path {
  stroke: var(--yano-emphasis);
  stroke-width: 2;
}

.bubble .bubble-bg {
  fill: var(--slidev-theme-background, white);
}

.icon-bg {
  fill: var(--slidev-theme-background, white);
}

.problem-icon {
  color: var(--yano-emphasis);
}

.bubble-text {
  font-size: 20px;
  text-anchor: middle;
  fill: currentColor;
  stroke: currentColor;
  stroke-width: 0.65;
}
</style>
