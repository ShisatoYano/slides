<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(defineProps<{
  title: string
  // 'YYYY-MM' の月ごとの累計。months と values は同じ長さ
  months: string[]
  values: number[]
  unit?: string
  seed?: number
}>(), { unit: '', seed: 1 })

const W = 300
const H = 360
const left = 14
const right = 286
const top = 16
const bottom = 328

// 毎回同じ揺れにするため、Math.random ではなくシード付きの乱数を使う
function mulberry32(a: number) {
  return () => {
    a = (a + 0x6D2B79F5) | 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

function wobbly(points: [number, number][], amp: number, rand: () => number) {
  const j = () => (rand() - 0.5) * 2 * amp
  return points
    .map(([x, y], i) => `${i ? 'L' : 'M'}${(x + j()).toFixed(1)},${(y + j()).toFixed(1)}`)
    .join(' ')
}

function wobblyLine(x1: number, y1: number, x2: number, y2: number, rand: () => number) {
  const n = 12
  const pts: [number, number][] = Array.from({ length: n + 1 }, (_, i) => [
    x1 + ((x2 - x1) * i) / n,
    y1 + ((y2 - y1) * i) / n,
  ])
  return wobbly(pts, 0.9, rand)
}

const chart = computed(() => {
  const rand = mulberry32(props.seed)
  const n = props.values.length
  const max = Math.max(...props.values, 1)
  const x = (i: number) => left + ((right - left) * i) / Math.max(n - 1, 1)
  const y = (v: number) => bottom - ((bottom - top) * v) / max
  const pts: [number, number][] = props.values.map((v, i) => [x(i), y(v)])
  const years = props.months
    .map((m, i) => ({ m, i }))
    .filter(({ m }) => m.endsWith('-01'))
    .map(({ m, i }) => ({ x: x(i), label: m.slice(0, 4) }))
  const last = pts[n - 1] ?? [right, bottom]
  return {
    line: wobbly(pts, 0.8, rand),
    xAxis: wobblyLine(left, bottom, right, bottom, rand),
    yAxis: wobblyLine(left, bottom, left, top - 6, rand),
    years,
    end: { x: last[0], y: last[1] },
    final: `${(props.values[n - 1] ?? 0).toLocaleString('en-US')}${props.unit}`,
  }
})
</script>

<template>
  <figure class="hand-chart">
    <figcaption class="title">{{ title }}</figcaption>
    <svg :viewBox="`0 0 ${W} ${H}`" role="img" :aria-label="`${title}の推移、最新は${chart.final}`">
      <path :d="chart.xAxis" class="axis" />
      <path :d="chart.yAxis" class="axis" />
      <g v-for="t in chart.years" :key="t.label">
        <path :d="`M${t.x},${bottom} l0.6,5`" class="axis" />
        <text :x="t.x" :y="bottom + 26" class="year">{{ t.label }}</text>
      </g>
      <path :d="chart.line" pathLength="1" class="line" />
      <circle :cx="chart.end.x" :cy="chart.end.y" r="4" class="dot" />
      <text :x="chart.end.x - 14" :y="chart.end.y + 10" class="final">{{ chart.final }}</text>
    </svg>
  </figure>
</template>

<style scoped>
.hand-chart {
  display: grid;
  justify-items: center;
}

.title {
  margin-bottom: 0.25rem;
  font-size: 1.45rem;
  color: var(--yano-accent);
  -webkit-text-stroke: 0.03em currentColor;
}

svg {
  width: 100%;
  overflow: visible;
  font-family: inherit;
}

.axis {
  fill: none;
  stroke: var(--yano-muted);
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.line {
  fill: none;
  stroke: var(--yano-accent);
  stroke-width: 3.5;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-dasharray: 1;
  animation: draw 1.4s ease-out both;
}

.dot {
  fill: var(--yano-accent);
  animation: appear 0.3s 1.3s both;
}

.year {
  font-size: 17px;
  text-anchor: middle;
  fill: var(--yano-muted);
}

.final {
  font-size: 34px;
  text-anchor: end;
  fill: var(--yano-accent);
  stroke: var(--yano-accent);
  stroke-width: 0.6;
  animation: appear 0.3s 1.3s both;
}

@keyframes draw {
  from { stroke-dashoffset: 1; }
  to { stroke-dashoffset: 0; }
}

@keyframes appear {
  from { opacity: 0; }
  to { opacity: 1; }
}
</style>
