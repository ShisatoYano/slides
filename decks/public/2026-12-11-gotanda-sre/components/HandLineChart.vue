<script setup lang="ts">
import { computed } from 'vue'
import { mulberry32, type Point, wobbly, wobblyLine } from '../lib/hand'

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

const chart = computed(() => {
  const rand = mulberry32(props.seed)
  const n = props.values.length
  const max = Math.max(...props.values, 1)
  const x = (i: number) => left + ((right - left) * i) / Math.max(n - 1, 1)
  const y = (v: number) => bottom - ((bottom - top) * v) / max
  const pts: Point[] = props.values.map((v, i) => [x(i), y(v)])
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
