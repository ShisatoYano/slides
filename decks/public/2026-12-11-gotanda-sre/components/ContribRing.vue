<script setup lang="ts">
import { computed } from 'vue'
import { mulberry32, type Point, segment, wobbly } from '../lib/hand'
import markBlack from '../images/github-invertocat-black.svg'
import markWhite from '../images/github-invertocat-white.svg'
import avatar from '../images/icon.jpeg'

const props = withDefaults(defineProps<{ stage?: number, mode?: 'jam' | 'system' }>(), { stage: 0, mode: 'jam' })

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
type Key = 'pub' | 'iss' | 'claim' | 'send' | 'pr' | 'ci' | 'rev' | 'mrg' | 'open' | 'fix' | 'bot' | 'chk' | 'ai' | 'doc'
const stages: { key: Key, label: string, deg: number, owner: Owner }[] = [
  { key: 'pub', label: '公開される', deg: -74, owner: 'github' },
  { key: 'iss', label: 'Issueが立つ', deg: -106, owner: 'github' },
  { key: 'claim', label: '担当を名乗る', deg: -145, owner: 'contributor' },
  { key: 'send', label: 'PRを出す', deg: 145, owner: 'contributor' },
  { key: 'pr', label: 'PRが開く', deg: 106, owner: 'github' },
  { key: 'ci', label: 'CIが回る', deg: 74, owner: 'github' },
  { key: 'rev', label: 'レビュー', deg: 35, owner: 'maintainer' },
  { key: 'mrg', label: 'マージ', deg: -35, owner: 'maintainer' },
]
const extras: { key: Key, label: string, at: Point, owner: Owner }[] = [
  { key: 'open', label: 'Issueを立てる', at: [765, 66], owner: 'maintainer' },
  { key: 'fix', label: '修正する', at: [190, 414], owner: 'contributor' },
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
const problems: { at: Point, lines: string[], c: Point, side: Side, base: number }[] = [
  { at: onRing(-122), lines: ['1つのIssueに複数のPRが来る'], c: [500, 180], side: 'left', base: 172 },
  { at: corner(claim, 1, 1), lines: ['着手を宣言せずにPRが来る'], c: [480, 190], side: 'left', base: 188 },
  { at: corner(send, 1, -1), lines: ['1人が何本もPRを抱える'], c: [480, 280], side: 'left', base: 290 },
  { at: corner(ci, 1, -1), lines: ['PRが重なりCIがパンクして進まない'], c: [500, 272], side: 'bottom', base: 640 },
  { at: requestPts[9], lines: ['テストの程度が分からず', '確認を聞き返す往復'], c: [470, 252], side: 'bottom', base: 470 },
  { at: requestPts[18], lines: ['修正依頼してから音信不通のPR'], c: [500, 280], side: 'bottom', base: 386 },
  { at: corner(merge, -1, 1), lines: ['ドキュメント修正が忘れられがち'], c: [500, 200], side: 'right', base: 192 },
]
const MARK_R = 13
const LINE = 26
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

// mode="system" 用。段階0を jam と同じ見た目にするため、乱数列を使い切った後に描く
const isSystem = props.mode === 'system'
// viewBox の高さを変えると段階0が jam とずれるので、下へはみ出させる
const VH = isSystem ? 500 : H
const L = computed(() => (isSystem ? props.stage : 0))

const RX_B = 409
const BAND_B: [number, number] = [240, 760]
const ringB = (deg: number): Point => [CX + RX_B * Math.cos(rad(deg)), CY + RY * Math.sin(rad(deg))]
const DEG_B: Partial<Record<Key, number>> = { pub: -74, iss: -106, claim: -150, send: 145, pr: 114, chk: 90, ci: 66, ai: 35, rev: 35, mrg: -35 }
const AT0 = Object.fromEntries(boxes.map(b => [b.key, b.at])) as Partial<Record<Key, Point>>
const CHECK = 3
const BOT: Point = [440, 250]
const BOT_W = 196
const DOC: Point = [590, 188]
const DOC_W = 196

function pos(k: Key, s: number): Point {
  if (k === 'bot') return s < CHECK ? BOT : [390, 224]
  if (k === 'doc') return DOC
  if (s < 2 && AT0[k]) return AT0[k]
  if (k === 'open') return [850, 62]
  if (k === 'fix') return [160, 414]
  if (k === 'rev' && s >= 5) return ringB(0)
  return ringB(DEG_B[k]!)
}

function degOf(k: Key, s: number) {
  if (s < 2) return stages.find(st => st.key === k)!.deg
  return k === 'rev' && s >= 5 ? 0 : DEG_B[k]!
}

function arcBetween(a: Key, b: Key, s: number): Point[] {
  const ring = s < 2 ? onRing : ringB
  const from = degOf(a, s)
  let to = degOf(b, s)
  while (to > from) to -= 360
  return Array.from({ length: 61 }, (_, i) => ring(from + ((to - from) * i) / 60))
    .filter(p => !inBox(p, pos(a, s)) && !inBox(p, pos(b, s)))
}

const requestAt = (s: number) => {
  const [rv, fx] = [pos('rev', s), pos('fix', s)]
  const end: Point = [fx[0] + 50, fx[1] - BOX_H / 2 - 6]
  if (s < CHECK) return curve([rv[0] - BOX_W / 2 - 6, rv[1] + 6], [330, 320], end)
  // チェック項目の吹き出しの上を通すため、輪の中を水平に渡ってから降ろす
  const start: Point = s < 5 ? [rv[0] - 40, rv[1] - BOX_H / 2 - 6] : [rv[0] - BOX_W / 2 - 6, rv[1] - 6]
  const mid: Point = [340, 288]
  return [...curve(start, [600, 260], mid), ...curve(mid, [300, 292], end).slice(1)]
}
const requestMark = (s: number) => requestAt(s)[s < CHECK ? 18 : 32]

interface Spec { key: string, pts: Point[], label: string, at: Point, kind: string }
function specs(s: number): Spec[] {
  const P = (k: Key) => pos(k, s)
  const arc = (a: Key, b: Key): Spec => ({ key: `${a}-${b}`, pts: arcBetween(a, b, s), label: '', at: [0, 0], kind: '' })
  const [op, is, pb, fx, pr] = [P('open'), P('iss'), P('pub'), P('fix'), P('pr')]
  const list: Spec[] = [arc('iss', 'claim')]
  if (s < 1) {
    list.push(arc('claim', 'send'))
  }
  else {
    const [cl, se, bt] = [P('claim'), P('send'), P('bot')]
    list.push(
      { key: 'claim-bot', pts: curve([cl[0] + 30, cl[1] + 27], [cl[0] + 110, bt[1] - 40], [bt[0] - BOT_W / 2 - 6, bt[1] - 8]), label: '', at: [0, 0], kind: 'auto' },
      { key: 'bot-send', pts: curve([bt[0] - BOT_W / 2 - 6, bt[1] + 8], [se[0] + 110, bt[1] + 40], [se[0] + 30, se[1] - 27]), label: '', at: [0, 0], kind: 'auto' },
    )
  }
  list.push(arc('send', 'pr'))
  list.push(...(s < 2 ? [arc('pr', 'ci')] : [arc('pr', 'chk'), arc('chk', 'ci')]))
  list.push(...(s < 5 ? [arc('ci', 'rev')] : [arc('ci', 'ai'), arc('ai', 'rev')]))
  list.push(arc('rev', 'mrg'), arc('mrg', 'pub'))
  if (s >= 6) {
    const mg = P('mrg')
    list.push({ key: 'mrg-doc', pts: curve([mg[0] - BOX_W / 2 - 6, mg[1] + 10], [740, 192], [DOC[0] + DOC_W / 2 + 6, DOC[1]]), label: '', at: [0, 0], kind: 'auto' })
  }
  const wide = s >= 2
  list.push(
    { key: 'open-iss', pts: curve([op[0] - BOX_W / 2 - 6, op[1] - 6], [560, 36], [is[0] + 30, is[1] - BOX_H / 2 - 6]), label: '', at: [0, 0], kind: '' },
    { key: 'pub-open', pts: curve([pb[0] + BOX_W / 2 + 4, pb[1] + 2], wide ? [770, 122] : [720, 118], [op[0] - 10, op[1] + BOX_H / 2 + 6]), label: '次のIssueへ', at: wide ? [748, 140] : [674, 142], kind: 'next end' },
    { key: 'request', pts: requestAt(s), label: '修正を依頼', at: s >= 5 ? [636, 246] : s >= CHECK ? [636, 275] : wide ? [600, 326] : [560, 326], kind: 'rework' },
    { key: 'update', pts: curve([fx[0] + BOX_W / 2 + 6, fx[1] + 6], wide ? [(fx[0] + pr[0]) / 2, fx[1] + 8] : [292, fx[1] + 8], [pr[0] - BOX_W / 2 - 6, fx[1] + 6]), label: 'PRを更新', at: wide ? [160, 458] : [276, 452], kind: 'rework' },
  )
  return list
}

const SYS_STAGES = 7
const sameAs = (a: Spec, b: Spec) => JSON.stringify([a.pts, a.at]) === JSON.stringify([b.pts, b.at])
const lines: (Spec & { d: string[], head: string, stages: number[], drawn: boolean })[] = []
for (let s = 0; s <= SYS_STAGES; s++) {
  for (const sp of specs(s)) {
    const prev = lines.find(l => l.key === sp.key && sameAs(l, sp))
    if (prev) {
      prev.stages.push(s)
      continue
    }
    const first = s === 0 ? [...arrows, ...links][lines.length] : { d: stroke(sp.pts), head: openArrowHead(sp.pts) }
    lines.push({ ...sp, d: first.d, head: first.head, stages: [s], drawn: s > 0 && !sp.kind.includes('next') })
  }
}

const added: { key: Key, label: string, from: number, w: number, caption?: string }[] = [
  { key: 'bot', label: 'botがIssueにアサイン', from: 1, w: BOT_W, caption: '重複は断る' },
  { key: 'chk', label: '事前チェック', from: 2, w: BOX_W, caption: 'PR_Evidence' },
  { key: 'ai', label: 'AIレビュー', from: 5, w: BOX_W, caption: '30分ごとに巡回' },
  { key: 'doc', label: 'ドキュメント自動更新', from: 6, w: DOC_W },
]
const newBoxes = added.map(a => ({ ...a, at: pos(a.key, SYS_STAGES), d: [roundedBox(pos(a.key, SYS_STAGES), a.w), roundedBox(pos(a.key, SYS_STAGES), a.w)] }))
const renames: Partial<Record<Key, { label: string, from: number, w?: number }>> = {
  claim: { label: '/claimで宣言する', from: 1, w: 152 },
  rev: { label: '承認して投稿', from: 5 },
}
const wideFrames = Object.fromEntries(Object.entries(renames).filter(([, r]) => r.w)
  .map(([k, r]) => [k, [roundedBox(AT0[k as Key]!, r.w), roundedBox(AT0[k as Key]!, r.w)]])) as Partial<Record<Key, string[]>>
const ciCaption = { lines: ['PRは一部だけ', '全部は週1回'], from: 4 }
const checkNote = {
  at: [510, 335] as Point,
  lines: ['✓確認方法　✓画像・GIF　✓担当Issue', '→ 落ちたら理由をbotがコメント'],
  d: roundedBox([510, 335], 344, 62, { side: 'bottom', base: 500, tip: [500, 383] }),
}

const translate = (dx: number, dy: number) => ({ transform: `translate(${dx}px, ${dy}px)` })
const shift = (from: Point, to: Point) => translate(to[0] - from[0], to[1] - from[1])
const boxMove = (b: typeof boxes[number]) => shift(b.at, pos(b.key, L.value))

const markGone = [1, 1, Infinity, 4, 2, Infinity, 6]
function markAt(i: number, s: number): Point {
  switch (i) {
    // 帯が広がると右上の角が破線に重なるので左上へ移す
    case 2: return corner(pos('send', s), s < 2 ? 1 : -1, -1)
    case 3: return corner(pos('ci', s), 1, -1)
    case 4: return requestAt(s)[9]
    case 5: return requestMark(s)
    case 6: return corner(pos('mrg', s), -1, 1)
    default: return problems[i].at
  }
}

const wideNow = computed(() => L.value >= 2)
const regionStyle = (i: number) => {
  if (!wideNow.value) return undefined
  const [l, r] = BAND_B
  const xs = [0, l, r, W]
  return { x: `${xs[i]}px`, width: `${xs[i + 1] - xs[i]}px`, height: `${VH}px` }
}
const borderShift = (i: number) => translate(wideNow.value ? BAND_B[i] - [BAND_L, BAND_R][i] : 0, 0)
const borderTail = [BAND_L, BAND_R].map(x => wobbly(segment(x, H, x, VH, 2), 1.6, rand))
const nameShift = (i: number) => translate(wideNow.value ? [-40, 0, 40][i] : 0, 0)

const TAG_LINE = 24
const tags = [
  { at: [130, 250] as Point, lines: ['③ 同時に開ける', 'PRは2本まで'], w: 152 },
  { at: [392, 480] as Point, lines: ['⑥ 14日で催促・28日でクローズ'], w: 284 },
  { at: [650, 480] as Point, lines: ['④ 量の調整は手作業'], w: 192 },
].map(t => ({ ...t, d: roundedBox(t.at, t.w, t.lines.length * TAG_LINE + 12) }))
const legend = [roundedBox([800, 424], 34, 18), roundedBox([800, 448], 34, 18)]
</script>

<template>
  <svg class="contrib-ring" :class="{ system: isSystem, grown: wideNow }" :viewBox="`0 0 ${W} ${H}`" role="img" aria-label="中央の帯がGitHub、左がコントリビューター、右がメンテナ。Issueを立ててから公開されるまでが一周する輪">
    <rect v-for="(r, i) in regions" :key="r.owner" :x="r.x" y="0" :width="r.w" :height="H" :style="isSystem ? regionStyle(i) : undefined" :class="['region', r.owner]" />
    <g v-for="(d, i) in borders" :key="i" :style="isSystem ? borderShift(i) : undefined" class="mover">
      <path :d="d" class="border" />
      <path v-if="isSystem" :d="borderTail[i]" :class="['border', 'fade', { hide: !wideNow }]" />
    </g>
    <g :style="isSystem ? nameShift(0) : undefined" class="mover">
      <text :x="regions[0].x + regions[0].w / 2" y="24" class="region-name">{{ regions[0].label }}</text>
      <ph-users-three :x="iconX(regions[0])" y="4" :width="ICON" :height="ICON" class="region-icon" />
    </g>
    <text :x="regions[1].x + regions[1].w / 2" y="24" class="region-name">{{ regions[1].label }}</text>
    <image :href="markBlack" :x="iconX(regions[1])" y="4" :width="ICON" :height="ICON" class="mark-light" />
    <image :href="markWhite" :x="iconX(regions[1])" y="4" :width="ICON" :height="ICON" class="mark-dark" />
    <g :style="isSystem ? nameShift(2) : undefined" class="mover">
      <text :x="regions[2].x + regions[2].w / 2" y="24" class="region-name">{{ regions[2].label }}</text>
      <clipPath id="cr-avatar">
        <circle :cx="iconX(regions[2]) + ICON / 2" :cy="4 + ICON / 2" :r="ICON / 2" />
      </clipPath>
      <image :href="avatar" :x="iconX(regions[2])" y="4" :width="ICON" :height="ICON" clip-path="url(#cr-avatar)" preserveAspectRatio="xMidYMid slice" />
    </g>

    <template v-for="(l, i) in lines" :key="i">
      <g v-if="isSystem || l.stages.includes(0)" :class="['arrow', l.kind, { hide: !l.stages.includes(L), draw: l.drawn, fade: !l.drawn }]">
        <path :d="l.d[0]" :pathLength="l.drawn ? 1 : undefined" />
        <path :d="l.d[1]" :pathLength="l.drawn ? 1 : undefined" class="retrace" />
        <path :d="l.head" :pathLength="l.drawn ? 1 : undefined" />
        <text v-if="l.label" :x="l.at[0]" :y="l.at[1]" class="link-label">{{ l.label }}</text>
      </g>
    </template>

    <g v-for="b in boxes" :key="b.label" :style="isSystem ? boxMove(b) : undefined" :class="['box', b.owner, 'mover', { auto: isSystem && b.key === 'ci' && L >= ciCaption.from }]">
      <g :class="{ fade: isSystem, hide: isSystem && wideFrames[b.key] && L >= renames[b.key]!.from }">
        <path :d="b.d[0]" class="box-bg" />
        <path :d="b.d[1]" class="retrace" />
      </g>
      <g v-if="isSystem && wideFrames[b.key]" :class="['fade', { hide: L < renames[b.key]!.from }]">
        <path :d="wideFrames[b.key]![0]" class="box-bg" />
        <path :d="wideFrames[b.key]![1]" class="retrace" />
      </g>
      <text :x="b.at[0]" :y="b.at[1] + 6" :class="['box-label', 'fade', { hide: isSystem && renames[b.key] && L >= renames[b.key]!.from }]">{{ b.label }}</text>
      <text v-if="isSystem && renames[b.key]" :x="b.at[0]" :y="b.at[1] + 6" :class="['box-label', 'fade', { hide: L < renames[b.key]!.from }]">{{ renames[b.key]!.label }}</text>
      <template v-if="isSystem && b.key === 'ci'">
        <text v-for="(ln, k) in ciCaption.lines" :key="k" :x="b.at[0]" :y="b.at[1] + BOX_H / 2 + 18 + k * 18" :class="['caption', 'fade', { hide: L < ciCaption.from }]">{{ ln }}</text>
      </template>
    </g>

    <template v-if="isSystem">
      <g v-for="b in newBoxes" :key="b.key" :style="shift(b.at, pos(b.key, L))" class="mover">
        <g :class="['box', 'auto', 'pop', { hide: L < b.from }]">
          <path :d="b.d[0]" class="box-bg" />
          <path :d="b.d[1]" class="retrace" />
          <text :x="b.at[0]" :y="b.at[1] + 6" class="box-label">{{ b.label }}</text>
          <text v-if="b.caption" :x="b.at[0]" :y="b.at[1] + BOX_H / 2 + 18" class="caption">{{ b.caption }}</text>
        </g>
      </g>
      <g :class="['check-note', 'pop', { hide: L < CHECK }]">
        <path :d="checkNote.d" />
        <text v-for="(ln, k) in checkNote.lines" :key="k" :x="checkNote.at[0]" :y="checkNote.at[1] + 6.5 + (k - 0.5) * TAG_LINE" :class="k === 0 ? 'check-item' : 'check-result'">{{ ln }}</text>
      </g>
    </template>

    <g
      v-for="(m, i) in marks" v-show="isSystem || i < props.stage" :key="m.num"
      :style="isSystem ? shift(m.at, markAt(i, L)) : undefined"
      :class="['problem', { mover: isSystem, fade: isSystem, hide: isSystem && L >= markGone[i], rule: isSystem && L >= SYS_STAGES }]"
    >
      <path :d="m.ring" class="mark" />
      <text :x="m.at[0]" :y="m.at[1] + 5.5" class="mark-num">{{ m.num }}</text>
    </g>

    <template v-if="isSystem">
      <g v-for="(t, i) in tags" :key="i" :class="['tag', 'fade', { hide: L < SYS_STAGES }]">
        <path :d="t.d" />
        <text v-for="(ln, k) in t.lines" :key="k" :x="t.at[0]" :y="t.at[1] + 6.5 + (k - (t.lines.length - 1) / 2) * TAG_LINE" class="tag-text">{{ ln }}</text>
      </g>
      <g :class="['legend', 'fade', { hide: L < 1 }]">
        <path :d="legend[0]" class="legend-auto" />
        <text x="826" y="430" class="legend-text">システム化済み</text>
        <path :d="legend[1]" class="legend-rule" />
        <text x="826" y="454" class="legend-text">ルールだけ</text>
      </g>
    </template>

    <template v-if="!isSystem">
      <g v-for="(m, i) in marks" v-show="i === props.stage - 1" :key="'b' + m.num" class="bubble">
        <path :d="bubbles[i][0]" class="bubble-bg" />
        <path :d="bubbles[i][1]" class="retrace" />
        <text v-for="(ln, k) in m.lines" :key="k" :x="m.c[0]" :y="m.c[1] + 7 + (k - (m.lines.length - 1) / 2) * LINE" class="bubble-text">{{ ln }}</text>
      </g>
    </template>
  </svg>
</template>

<style scoped>
.contrib-ring {
  width: 100%;
  font-family: inherit;
}

.contrib-ring.grown {
  overflow: visible;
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

.bubble-text {
  font-size: 20px;
  text-anchor: middle;
  fill: currentColor;
  stroke: currentColor;
  stroke-width: 0.65;
}
.system .region {
  transition: x 0.7s ease-in-out, width 0.7s ease-in-out, height 0.7s ease-in-out;
}

.system .mover {
  transition: transform 0.7s ease-in-out;
}

.system .fade {
  transition: opacity 0.4s;
}

.system .mover.fade {
  transition: transform 0.7s ease-in-out, opacity 0.4s;
}

.system .hide {
  opacity: 0;
}

.pop {
  transform-box: fill-box;
  transform-origin: center;
  transition: opacity 0.35s ease 0.6s, transform 0.35s ease 0.6s;
}

.pop.hide {
  transform: scale(0.6);
  transition: opacity 0.2s, transform 0.2s;
}

/* pathLength=1 の線を、隙間(長さ2)の側から描き始める */
.draw path {
  stroke-dasharray: 1 2;
  stroke-dashoffset: 0;
  transition: stroke-dashoffset 0.5s ease-out 0.7s;
}

.draw.hide path {
  stroke-dashoffset: 1.5;
  transition: none;
}

.draw .link-label {
  transition: opacity 0.3s ease 1.1s;
}

.draw.hide .link-label {
  opacity: 0;
  transition: none;
}

.arrow.auto path {
  stroke: var(--yano-accent);
  stroke-width: 2.6;
}

.box path {
  transition: stroke 0.4s, stroke-width 0.4s, fill 0.4s;
}

.box.auto path {
  stroke: var(--yano-accent);
  stroke-width: 3.2;
}

.box.auto .box-bg {
  fill: color-mix(in srgb, var(--yano-accent-soft) 90%, transparent);
}

.caption {
  font-size: 16px;
  text-anchor: middle;
  fill: var(--yano-accent);
  stroke: var(--yano-accent);
  stroke-width: 0.5;
}

.problem.rule .mark {
  stroke: var(--yano-muted);
  stroke-dasharray: 4 3;
}

.problem.rule .mark-num {
  fill: var(--yano-muted);
  stroke: var(--yano-muted);
}

.tag path,
.legend-rule {
  fill: var(--slidev-theme-background, white);
  stroke: var(--yano-muted);
  stroke-width: 2;
  stroke-dasharray: 6 5;
}

.tag-text {
  font-size: 18px;
  text-anchor: middle;
  fill: var(--yano-muted);
  stroke: var(--yano-muted);
  stroke-width: 0.55;
}

.check-note path {
  fill: var(--slidev-theme-background, white);
  stroke: var(--yano-accent);
  stroke-width: 2.6;
}

.check-item,
.check-result {
  font-size: 18px;
  text-anchor: middle;
  stroke-width: 0.55;
}

.check-item {
  fill: currentColor;
  stroke: currentColor;
}

.check-result {
  fill: var(--yano-accent);
  stroke: var(--yano-accent);
}

.legend-auto {
  fill: color-mix(in srgb, var(--yano-accent-soft) 90%, transparent);
  stroke: var(--yano-accent);
  stroke-width: 3;
}

.legend-text {
  font-size: 14px;
  fill: currentColor;
  stroke: currentColor;
  stroke-width: 0.4;
}
</style>
