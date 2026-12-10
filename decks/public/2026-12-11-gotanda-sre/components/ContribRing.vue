<script setup lang="ts">
import { mulberry32, type Point, segment, wobbly } from '../lib/hand'

const W = 1000
const H = 440
const CX = 500
const CY = 228
const RX = 365
const RY = 172
const BOX_W = 128
const BOX_H = 42
const GAP = 8
const BAND_L = 320
const BAND_R = 680

type Owner = 'contributor' | 'github' | 'maintainer'
const stages: { label: string, deg: number, owner: Owner }[] = [
  { label: '公開', deg: -74, owner: 'github' },
  { label: 'Issue', deg: -106, owner: 'github' },
  { label: '担当を名乗る', deg: -145, owner: 'contributor' },
  { label: 'PRを出す', deg: 145, owner: 'contributor' },
  { label: 'PR', deg: 106, owner: 'github' },
  { label: 'CI', deg: 74, owner: 'github' },
  { label: 'レビュー', deg: 35, owner: 'maintainer' },
  { label: 'マージ', deg: -35, owner: 'maintainer' },
]

const rad = (deg: number) => (deg * Math.PI) / 180
const onRing = (deg: number): Point => [CX + RX * Math.cos(rad(deg)), CY + RY * Math.sin(rad(deg))]
const inBox = ([x, y]: Point, [bx, by]: Point) =>
  Math.abs(x - bx) < BOX_W / 2 + GAP && Math.abs(y - by) < BOX_H / 2 + GAP

const rand = mulberry32(7)

function roundedBox([x, y]: Point) {
  const w = BOX_W / 2
  const h = BOX_H / 2
  const r = 9
  const corner = (cx: number, cy: number, from: number): Point[] =>
    [0, 1, 2, 3].map(i => [cx + r * Math.cos(rad(from + i * 30)), cy + r * Math.sin(rad(from + i * 30))])
  const pts: Point[] = [
    ...segment(x - w + r, y - h, x + w - r, y - h, 6),
    ...corner(x + w - r, y - h + r, -90),
    ...segment(x + w, y - h + r, x + w, y + h - r, 2),
    ...corner(x + w - r, y + h - r, 0),
    ...segment(x + w - r, y + h, x - w + r, y + h, 6),
    ...corner(x - w + r, y + h - r, 90),
    ...segment(x - w, y + h - r, x - w, y - h + r, 2),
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

const boxes = stages.map(s => ({ ...s, at: onRing(s.deg), d: [roundedBox(onRing(s.deg)), roundedBox(onRing(s.deg))] }))
const arrows = stages.map((_, i) => {
  const pts = arcOutsideBoxes(i, (i + 1) % stages.length)
  return { d: stroke(pts), head: openArrowHead(pts) }
})

const review = onRing(35)
const ci = onRing(74)
const issue = onRing(-106)
const reworkPts = curve([review[0] - BOX_W / 2 - 6, review[1] - 4], [660, 300], [ci[0] + 10, ci[1] - BOX_H / 2 - 6])
const rework = { d: stroke(reworkPts), head: openArrowHead(reworkPts) }

const openPts = curve([735, 205], [560, 190], [issue[0] + 40, issue[1] + BOX_H / 2 + 6])
const openIssue = { d: stroke(openPts), head: openArrowHead(openPts) }

const regions = [
  { owner: 'contributor', x: 0, w: BAND_L, label: 'コントリビューター' },
  { owner: 'github', x: BAND_L, w: BAND_R - BAND_L, label: 'GitHub' },
  { owner: 'maintainer', x: BAND_R, w: W - BAND_R, label: 'メンテナ' },
]
const borders = [BAND_L, BAND_R].map(x => wobbly(segment(x, 0, x, H, 20), 1.6, rand))
</script>

<template>
  <svg class="contrib-ring" :viewBox="`0 0 ${W} ${H}`" role="img" aria-label="中央の帯がGitHub、左がコントリビューター、右がメンテナ。Issueから公開までが一周する輪">
    <rect v-for="r in regions" :key="r.owner" :x="r.x" y="0" :width="r.w" :height="H" :class="['region', r.owner]" />
    <path v-for="(d, i) in borders" :key="i" :d="d" class="border" />
    <text v-for="r in regions" :key="r.label" :x="r.x + r.w / 2" y="24" class="region-name">{{ r.label }}</text>

    <g v-for="(a, i) in arrows" :key="i" class="arrow">
      <path :d="a.d[0]" />
      <path :d="a.d[1]" class="retrace" />
      <path :d="a.head" />
    </g>

    <g class="arrow">
      <path :d="openIssue.d[0]" />
      <path :d="openIssue.d[1]" class="retrace" />
      <path :d="openIssue.head" />
    </g>
    <text x="745" y="228" class="open-label">Issueを立てる</text>

    <g class="arrow rework">
      <path :d="rework.d[0]" />
      <path :d="rework.d[1]" class="retrace" />
      <path :d="rework.head" />
    </g>
    <text x="590" y="312" class="rework-label">修正して再びCIへ</text>

    <g v-for="b in boxes" :key="b.label" :class="['box', b.owner]">
      <path :d="b.d[0]" class="box-bg" />
      <path :d="b.d[1]" class="retrace" />
      <text :x="b.at[0]" :y="b.at[1] + 6" class="box-label">{{ b.label }}</text>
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
  fill: color-mix(in srgb, var(--yano-term-green) 6%, transparent);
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
  stroke-width: 0.5;
}

.box path {
  stroke: var(--yano-accent);
  stroke-width: 2;
}

.box .box-bg {
  fill: color-mix(in srgb, var(--yano-accent-soft) 45%, transparent);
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
}

.arrow path {
  stroke: var(--yano-muted);
  stroke-width: 2;
}


.open-label {
  font-size: 15px;
  fill: var(--yano-muted);
}

.arrow.rework path {
  stroke: var(--yano-accent);
}

.rework-label {
  font-size: 15px;
  text-anchor: middle;
  fill: var(--yano-accent);
}
</style>
