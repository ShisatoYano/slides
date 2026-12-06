<script setup lang="ts">
const props = defineProps<{
  mode: 'jam' | 'system'
  stage: number
}>()

const steps = ['Issue起票', 'PR', 'CI', 'レビュー', 'マージ', '公開']

// v-html で出すため、ここには外部から来る文字列を入れない
const n = (s: string) => `<span class="num">${s}</span>`

const jams = [
  { at: 1, col: 1, lines: [`① ${n('1つ')}のIssueに複数のPR`, '② 着手の宣言をせずにPRが来る'] },
  { at: 2, col: 2, lines: [`③ ${n('1人')}が何本もPRを抱える`] },
  { at: 3, col: 3, lines: ['④ PRが重なると、ジョブが打ち切られる(コントリビューターには失敗に見える)'] },
  { at: 4, col: 4, lines: ['⑤ テストの程度が分からず、確認方法を聞き返す往復', '⑥ レビュー後に止まったままのPR'] },
  { at: 5, col: 5, wide: true, lines: ['⑦ サンプル集への追加が手作業'] },
]

const systems = [
  { at: 1, col: 1, between: true, solid: true, ref: '①②', title: '着手前の担当決め', code: '/claim' },
  { at: 2, col: 2, between: true, solid: true, ref: '⑤', title: '事前チェック', code: 'PR_Evidence', note: '落ちた理由と直し方をbotがPRにコメント' },
  { at: 3, col: 4, solid: true, title: 'AIレビュー' },
  { at: 4, col: 5, between: true, wide: true, solid: true, ref: '⑦', title: 'サンプル集の自動生成', code: 'Update_Examples_Gallery', note: '全シミュレーションの動作をひと目で見渡せる' },
  { at: 5, col: 2, solid: false, ref: '③', title: `同時に開けるPRは${n('2本')}まで` },
  { at: 5, col: 3, solid: false, ref: '④', title: `PRごとのジョブを${n('12個')}→${n('4個')}に`, note: '量の調整は手作業' },
  { at: 5, col: 4, solid: false, ref: '⑥', title: `止まったPRは${n('14日')}で催促、${n('28日')}でクローズ` },
]

const jammed = (col: number) =>
  props.mode === 'jam' && jams.some(j => props.stage >= j.at && (j.col === col || (j.wide && j.col + 1 === col)))
</script>

<template>
  <div class="pr-flow" :class="mode" lang="ja">
    <div v-if="mode === 'system'" class="legend">
      <span class="sample solid" />システム化済み
      <span class="sample dashed" />ルールのみ(手作業)
    </div>

    <template v-if="mode === 'system'">
      <div
        v-for="(s, i) in systems.filter(s => s.between)"
        :key="'g' + i"
        class="card system between"
        :class="{ shown: stage >= s.at, solid: s.solid, wide: s.wide }"
        :style="{ gridColumn: `${s.col} / ${s.col + 2}` }"
      >
        <div class="title"><span v-if="s.ref" class="ref">{{ s.ref }}</span><span v-html="s.title" /></div>
        <code v-if="s.code">{{ s.code }}</code>
        <div v-if="s.note" class="note">{{ s.note }}</div>
      </div>
    </template>

    <div
      v-for="(name, i) in steps"
      :key="name"
      class="step"
      :class="{ jammed: jammed(i + 1), last: i === steps.length - 1 }"
      :style="{ gridColumn: i + 1 }"
    >{{ name }}</div>

    <template v-if="mode === 'jam'">
      <div
        v-for="(j, i) in jams"
        :key="'j' + i"
        class="below"
        :class="{ shown: stage >= j.at }"
        :style="{ gridColumn: j.wide ? `${j.col} / ${j.col + 2}` : j.col }"
      >
        <div v-for="line in j.lines" :key="line" class="card jam" v-html="line" />
      </div>
    </template>

    <template v-else>
      <div
        v-for="col in [2, 3, 4]"
        :key="'b' + col"
        class="below"
        :style="{ gridColumn: col }"
      >
        <div
          v-for="(s, i) in systems.filter(s => !s.between && s.col === col)"
          :key="i"
          class="card system"
          :class="{ shown: stage >= s.at, solid: s.solid }"
        >
          <div class="title"><span v-if="s.ref" class="ref">{{ s.ref }}</span><span v-html="s.title" /></div>
          <div v-if="s.note" class="note">{{ s.note }}</div>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.pr-flow {
  position: relative;
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  column-gap: 2rem;
  row-gap: 0.9rem;
  align-items: start;
}

.legend {
  position: absolute;
  top: -3.2rem;
  right: 0;
  display: flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--yano-muted);
}

.sample {
  width: 1.6rem;
  height: 0.9rem;
  margin-left: 0.6rem;
  border: 2px solid var(--yano-accent);
  border-radius: 0.2rem;
}

.sample.dashed {
  border: 2px dashed var(--yano-muted);
}

.step {
  position: relative;
  grid-row: 2;
  display: grid;
  place-items: center;
  height: 3rem;
  border: 2px solid var(--yano-accent);
  border-radius: 0.5rem;
  background: var(--yano-accent-soft);
  font-size: 1.05rem;
  font-weight: 700;
  transition: border-color 0.3s, color 0.3s;
}

.step:not(.last)::after {
  content: '→';
  position: absolute;
  right: -1.65rem;
  font-size: 1.2rem;
  color: var(--yano-muted);
}

.step.jammed {
  border-color: var(--yano-emphasis);
  color: var(--yano-emphasis);
}

.below {
  grid-row: 3;
  display: grid;
  gap: 0.5rem;
}

.between {
  grid-row: 1;
  align-self: end;
  justify-self: center;
  /* 隣の .between との中心間隔(1列+column-gap)より狭くし、重ならないようにする */
  width: 9rem;
}

.between.wide {
  width: 13rem;
}

.card {
  padding: 0.4rem 0.5rem;
  border-radius: 0.4rem;
  font-size: 0.78rem;
  font-weight: 700;
  line-height: 1.35;
  word-break: auto-phrase;
  /* auto-phrase は文節の途中で折らないため、列幅より長い語がはみ出す */
  overflow-wrap: anywhere;
}

/* 出す前も場所を取っておき、クリックで図が動かないようにする */
.below:not(.shown) .card.jam,
.card.system:not(.shown) {
  visibility: hidden;
}

.below.shown .card.jam,
.card.system.shown {
  animation: appear 0.3s both;
}

.card.jam {
  border: 2px solid var(--yano-emphasis);
  color: var(--yano-emphasis);
  background: color-mix(in srgb, var(--yano-emphasis) 8%, transparent);
}

.card.system {
  border: 2px dashed var(--yano-muted);
  color: var(--yano-muted);
}

.card.system.solid {
  border: 2px solid var(--yano-accent);
  background: var(--yano-accent-soft);
  color: inherit;
}

.ref {
  margin-right: 0.3rem;
  font-size: 0.75rem;
  color: var(--yano-muted);
}

.title {
  font-size: 0.85rem;
}

.card code {
  display: block;
  font-size: 0.72rem;
  color: var(--yano-accent);
  background: none;
  padding: 0;
}

.note {
  margin-top: 0.15rem;
  font-weight: 400;
}

@keyframes appear {
  from { opacity: 0; transform: translateY(0.4rem); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
