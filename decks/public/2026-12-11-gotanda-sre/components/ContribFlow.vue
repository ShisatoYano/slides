<script setup lang="ts">
const W = 1000
const H = 420
const LANE_H = 140
const BOX_W = 122
const BOX_H = 40

const lanes = ['コントリビューター', 'GitHub', 'メンテナ']
const cy = (lane: number) => LANE_H * lane + LANE_H / 2

const nodes = {
  open: { x: 219, lane: 2, label: 'Issueを立てる' },
  issue: { x: 305, lane: 1, label: 'Issue' },
  claim: { x: 391, lane: 0, label: '担当を名乗る' },
  send: { x: 541, lane: 0, label: 'PRを出す' },
  pr: { x: 541, lane: 1, label: 'PR' },
  ci: { x: 691, lane: 1, label: 'CI' },
  review: { x: 691, lane: 2, label: 'レビュー' },
  fix: { x: 691, lane: 0, label: '修正' },
  merge: { x: 841, lane: 2, label: 'マージ' },
  release: { x: 927, lane: 1, label: '公開' },
}
type Id = keyof typeof nodes

function edge(from: Id, to: Id) {
  const a = nodes[from]
  const b = nodes[to]
  const ay = cy(a.lane)
  const by = cy(b.lane)
  const dx = Math.sign(b.x - a.x)
  const dy = Math.sign(by - ay)
  const start = dx && !dy
    ? [a.x + dx * BOX_W / 2, ay]
    : [a.x, ay + dy * BOX_H / 2]
  const end = dx ? [b.x - dx * BOX_W / 2, by] : [b.x, by - dy * BOX_H / 2]
  return `M${start[0]},${start[1]} L${end[0]},${end[1]}`
}

const forward: [Id, Id][] = [
  ['open', 'issue'],
  ['issue', 'claim'],
  ['claim', 'send'],
  ['send', 'pr'],
  ['pr', 'ci'],
  ['ci', 'review'],
  ['review', 'merge'],
  ['merge', 'release'],
]

const r = nodes.review
const f = nodes.fix
const BULGE_X = 105
const BULGE_Y = 40
const reviewToFix = `M${r.x + BOX_W / 2},${cy(r.lane) - 8} C${r.x + BULGE_X},${cy(r.lane) - BULGE_Y} ${f.x + BULGE_X},${cy(f.lane) + BULGE_Y} ${f.x + BOX_W / 2},${cy(f.lane) + 8}`
</script>

<template>
  <svg class="contrib-flow" :viewBox="`0 0 ${W} ${H}`" role="img" aria-label="コントリビューター、GitHub、メンテナの3レーンで、Issueから公開までの流れ">
    <defs>
      <marker id="cf-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0 L10,5 L0,10 z" class="head" />
      </marker>
      <marker id="cf-arrow-rework" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0 L10,5 L0,10 z" class="head-rework" />
      </marker>
    </defs>

    <rect :x="0" :y="LANE_H" :width="W" :height="LANE_H" class="lane-bg" />
    <line v-for="i in 2" :key="i" :x1="0" :x2="W" :y1="LANE_H * i" :y2="LANE_H * i" class="lane-line" />
    <text v-for="(name, i) in lanes" :key="name" :x="8" :y="cy(i) + 6" class="lane-name">{{ name }}</text>

    <path v-for="[a, b] in forward" :key="a + b" :d="edge(a, b)" class="arrow" marker-end="url(#cf-arrow)" />
    <path :d="reviewToFix" class="rework" marker-end="url(#cf-arrow-rework)" />
    <path :d="edge('fix', 'ci')" class="rework" marker-end="url(#cf-arrow-rework)" />
    <text :x="f.x + BOX_W / 2 + 10" :y="cy(0) - 18" class="rework-label">修正を依頼</text>

    <g v-for="(n, id) in nodes" :key="id">
      <rect :x="n.x - BOX_W / 2" :y="cy(n.lane) - BOX_H / 2" :width="BOX_W" :height="BOX_H" rx="7" class="box" />
      <text :x="n.x" :y="cy(n.lane) + 6" class="box-label">{{ n.label }}</text>
    </g>
  </svg>
</template>

<style scoped>
.contrib-flow {
  width: 100%;
  font-family: inherit;
}

.lane-bg {
  fill: color-mix(in srgb, var(--yano-muted) 8%, transparent);
}

.lane-line {
  stroke: color-mix(in srgb, var(--yano-muted) 40%, transparent);
  stroke-dasharray: 6 5;
}

.lane-name {
  font-size: 16px;
  fill: var(--yano-muted);
  stroke: var(--yano-muted);
  stroke-width: 0.5;
}

.box {
  fill: var(--yano-accent-soft);
  stroke: var(--yano-accent);
  stroke-width: 2;
}

.box-label {
  font-size: 16px;
  text-anchor: middle;
  fill: currentColor;
}

.arrow {
  fill: none;
  stroke: var(--yano-muted);
  stroke-width: 2;
}

.head {
  fill: var(--yano-muted);
}

.rework {
  fill: none;
  stroke: var(--yano-accent);
  stroke-width: 2;
  stroke-dasharray: 6 4;
}

.head-rework {
  fill: var(--yano-accent);
}

.rework-label {
  font-size: 15px;
  fill: var(--yano-accent);
}
</style>
