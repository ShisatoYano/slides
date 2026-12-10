export type Point = [number, number]

// 毎回同じ揺れにするため、Math.random ではなくシード付きの乱数を使う
export function mulberry32(a: number) {
  return () => {
    a = (a + 0x6D2B79F5) | 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

export function wobbly(points: Point[], amp: number, rand: () => number, close = false) {
  const j = () => (rand() - 0.5) * 2 * amp
  const d = points
    .map(([x, y], i) => `${i ? 'L' : 'M'}${(x + j()).toFixed(1)},${(y + j()).toFixed(1)}`)
    .join(' ')
  return close ? `${d} Z` : d
}

export function segment(x1: number, y1: number, x2: number, y2: number, n = 12): Point[] {
  return Array.from({ length: n + 1 }, (_, i) => [
    x1 + ((x2 - x1) * i) / n,
    y1 + ((y2 - y1) * i) / n,
  ])
}

export function wobblyLine(x1: number, y1: number, x2: number, y2: number, rand: () => number, amp = 0.9) {
  return wobbly(segment(x1, y1, x2, y2), amp, rand)
}
