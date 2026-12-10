<script setup lang="ts">
import { mulberry32, type Point, segment, wobbly } from '../lib/hand'

const W = 1000
const H = 420
const CX = 500
const CY = 212
const RX = 365
const RY = 172
const BOX_W = 128
const BOX_H = 42
const GAP = 8

type Owner = 'contributor' | 'github' | 'maintainer'
const stages: { label: string, deg: number, owner: Owner }[] = [
  { label: 'Issueを立てる', deg: -52, owner: 'maintainer' },
  { label: 'Issue', deg: -90, owner: 'github' },
  { label: '担当を名乗る', deg: -142, owner: 'contributor' },
  { label: 'PRを出す', deg: 165, owner: 'contributor' },
  { label: 'PR', deg: 125, owner: 'github' },
  { label: 'CI', deg: 90, owner: 'github' },
  { label: 'レビュー', deg: 52, owner: 'maintainer' },
  { label: 'マージ', deg: 17, owner: 'maintainer' },
  { label: '公開', deg: -17, owner: 'github' },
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

const boxes = stages.map(s => ({ ...s, at: onRing(s.deg), d: [roundedBox(onRing(s.deg)), roundedBox(onRing(s.deg))] }))
const arrows = stages.map((_, i) => {
  const pts = arcOutsideBoxes(i, (i + 1) % stages.length)
  return { d: stroke(pts), head: openArrowHead(pts), next: i === stages.length - 1 }
})

const review = onRing(52)
const ci = onRing(90)
const nextAt = onRing(-34)
const reworkPts: Point[] = Array.from({ length: 25 }, (_, i) => {
  const t = i / 24
  const c: Point = [650, 262]
  const s: Point = [review[0] - 40, review[1] - BOX_H / 2 - 4]
  const e: Point = [ci[0] + 20, ci[1] - BOX_H / 2 - 6]
  return [
    (1 - t) ** 2 * s[0] + 2 * (1 - t) * t * c[0] + t ** 2 * e[0],
    (1 - t) ** 2 * s[1] + 2 * (1 - t) * t * c[1] + t ** 2 * e[1],
  ]
})
const rework = { d: stroke(reworkPts), head: openArrowHead(reworkPts) }
const hub = Array.from({ length: 37 }, (_, i): Point => [CX + 95 * Math.cos(rad(i * 10)), CY + 48 * Math.sin(rad(i * 10))])
const hubD = wobbly(hub, 1.4, rand)
</script>

<template>
  <svg class="contrib-ring" :viewBox="`0 0 ${W} ${H}`" role="img" aria-label="GitHubを中心に、Issueから公開までが一周する輪。左半分がコントリビューター、右半分がメンテナの段階">
    <path :d="hubD" class="hub" />
    <text :x="CX" :y="CY + 9" class="hub-name">GitHub</text>
    <text x="10" y="40" class="side-name">コントリビューター</text>
    <text :x="W - 10" y="40" class="side-name end">メンテナ</text>

    <g v-for="(a, i) in arrows" :key="i" :class="['arrow', { next: a.next }]">
      <path :d="a.d[0]" />
      <path :d="a.d[1]" class="retrace" />
      <path :d="a.head" />
    </g>
    <text :x="nextAt[0] + 22" :y="nextAt[1] - 4" class="next-label">次のIssueへ</text>

    <g class="arrow rework">
      <path :d="rework.d[0]" />
      <path :d="rework.d[1]" class="retrace" />
      <path :d="rework.head" />
    </g>
    <text x="650" y="282" class="rework-label">修正して再びCIへ</text>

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

.hub {
  stroke: var(--yano-muted);
  stroke-width: 1.6;
  stroke-dasharray: 7 6;
}

.hub-name {
  font-size: 26px;
  text-anchor: middle;
  fill: var(--yano-muted);
  stroke: var(--yano-muted);
  stroke-width: 0.6;
}

.side-name {
  font-size: 20px;
  fill: var(--yano-accent);
  stroke: var(--yano-accent);
  stroke-width: 0.5;
}

.side-name.end {
  text-anchor: end;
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

.arrow.next path {
  stroke-dasharray: 3 5;
}

.next-label {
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
