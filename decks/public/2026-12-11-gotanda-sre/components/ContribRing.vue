<script setup lang="ts">
const W = 1000
const H = 420
const BOX_W = 122
const BOX_H = 40

const nodes = {
  open: { x: 830, y: 60, label: 'Issueを立てる' },
  issue: { x: 500, y: 60, label: 'Issue' },
  claim: { x: 170, y: 130, label: '担当を名乗る' },
  send: { x: 170, y: 300, label: 'PRを出す' },
  pr: { x: 420, y: 365, label: 'PR' },
  ci: { x: 580, y: 365, label: 'CI' },
  review: { x: 830, y: 330, label: 'レビュー' },
  merge: { x: 830, y: 195, label: 'マージ' },
  release: { x: 580, y: 160, label: '公開' },
}
type Id = keyof typeof nodes

function clip(from: { x: number, y: number }, to: { x: number, y: number }, gap = 4) {
  const dx = to.x - from.x
  const dy = to.y - from.y
  const t = Math.min(
    dx ? (BOX_W / 2 + gap) / Math.abs(dx) : Infinity,
    dy ? (BOX_H / 2 + gap) / Math.abs(dy) : Infinity,
  )
  return { x: from.x + dx * t, y: from.y + dy * t }
}

function edge(a: Id, b: Id) {
  const s = clip(nodes[a], nodes[b])
  const e = clip(nodes[b], nodes[a])
  return `M${s.x},${s.y} L${e.x},${e.y}`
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
const rv = nodes.review
const ci = nodes.ci
const reworkPath = `M${rv.x - 40},${rv.y - BOX_H / 2 - 4} Q${(rv.x + ci.x) / 2},${ci.y - 150} ${ci.x + 10},${ci.y - BOX_H / 2 - 4}`
</script>

<template>
  <svg class="contrib-ring" :viewBox="`0 0 ${W} ${H}`" role="img" aria-label="GitHubを中心に、Issueから公開までが一周する流れ。左がコントリビューター、右がメンテナの段階">
    <defs>
      <marker id="cr-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0 L10,5 L0,10 z" class="head" />
      </marker>
      <marker id="cr-arrow-rework" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0 L10,5 L0,10 z" class="head-rework" />
      </marker>
    </defs>

    <rect x="340" y="18" width="320" height="394" rx="40" class="hub" />
    <text x="500" y="250" class="hub-name">GitHub</text>
    <text x="20" y="30" class="side-name">コントリビューター</text>
    <text :x="W - 20" y="30" class="side-name end">メンテナ</text>

    <path v-for="[a, b] in forward" :key="a + b" :d="edge(a, b)" class="arrow" marker-end="url(#cr-arrow)" />
    <path :d="edge('release', 'open')" class="arrow next" marker-end="url(#cr-arrow)" />
    <text x="690" y="150" class="next-label">次のIssueへ</text>
    <path :d="reworkPath" class="rework" marker-end="url(#cr-arrow-rework)" />
    <text x="668" y="262" class="rework-label">修正して再びCIへ</text>

    <g v-for="(n, id) in nodes" :key="id">
      <rect :x="n.x - BOX_W / 2" :y="n.y - BOX_H / 2" :width="BOX_W" :height="BOX_H" rx="7" class="box" />
      <text :x="n.x" :y="n.y + 6" class="box-label">{{ n.label }}</text>
    </g>
  </svg>
</template>

<style scoped>
.contrib-ring {
  width: 100%;
  font-family: inherit;
}

.hub {
  fill: color-mix(in srgb, var(--yano-muted) 8%, transparent);
  stroke: color-mix(in srgb, var(--yano-muted) 40%, transparent);
  stroke-dasharray: 6 5;
}

.hub-name {
  font-size: 22px;
  text-anchor: middle;
  fill: var(--yano-muted);
  stroke: var(--yano-muted);
  stroke-width: 0.6;
}

.side-name {
  font-size: 18px;
  fill: var(--yano-muted);
  stroke: var(--yano-muted);
  stroke-width: 0.5;
}

.side-name.end {
  text-anchor: end;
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

.arrow.next {
  stroke-dasharray: 3 4;
}

.next-label {
  font-size: 14px;
  fill: var(--yano-muted);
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
