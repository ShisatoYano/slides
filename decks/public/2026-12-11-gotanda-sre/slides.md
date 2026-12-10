---
theme: default
title: OSSコントリビューションの渋滞を防ぐ交通インフラ整備
# 既定の '%s - Slidev' だとタブ名やSNSのカードのタイトルにツール名が付く
titleTemplate: '%s'
# SNSのクローラは相対パスの画像を解決しないため絶対URLで書く。auto はCIにブラウザがなく撮影できないので使わない
# 説明文は info に書くとSlidevが前後に " を付けて出力するため ogDescription に書く
seoMeta:
  ogDescription: OSSコントリビューションの渋滞を防ぐ交通インフラ整備(gotanda.sre#2)
  ogImage: https://shisatoyano.github.io/slides/2026-12-11-gotanda-sre/og-image.png
  ogUrl: https://shisatoyano.github.io/slides/2026-12-11-gotanda-sre/
  twitterCard: summary_large_image
# 見出しも本文と同じ Yomogi にするため、style.css で --yano-font-heading を上書きしている
# Yomogi には 400 しかないため、700・900 の指定はブラウザが疑似太字にする
fonts:
  sans: Yomogi
  mono: JetBrains Mono
  weights: '400'
# Slidevはデッキのフォルダの「親」を起点に解決するため、../ は2つで ~/slides に届く
addons:
  - ../../addons/slidev-addon-yano
# 先読みはビルドで名前が変わる前の画像パスを使い404になるだけなので止める
preloadImages: false
transition: slide-left
mdc: true
layout: none
---

<div class="relative px-14 pt-12">

  <div class="mt-14">
    <h1 class="!text-4xl !font-black !leading-tight text-[var(--yano-accent)]"><span class="text-[var(--yano-emphasis)]" style="-webkit-text-stroke: 0.03em currentColor">OSSコントリビューションの渋滞</span>を防ぐ<br>交通インフラ整備</h1>
    <div class="mt-4 text-2xl font-bold text-gray-400">gotanda.sre#2 2026.12.11</div>
  </div>

  <div class="absolute left-14 right-14 top-[392px] flex items-center justify-between">
    <div>
      <div class="text-xl font-bold">Shisato Yano</div>
      <div class="text-sm text-gray-400">自動運転エンジニア @ Eight Knot Inc.</div>
    </div>
    <img src="./images/icon.jpeg" class="w-32 h-32 rounded-full border-4 border-sky-100"/>
  </div>
</div>

<!--
5秒。タイトルを読むだけ。
-->

---

## 自己紹介

<div class="mt-8 grid grid-cols-[20rem_minmax(0,1fr)] gap-8 items-start">

<div>
  <div class="flex items-center gap-3">
    <img src="./images/icon.jpeg" class="w-34 h-34 rounded-full border-4 border-sky-100"/>
    <div>
      <div class="text-[1.6rem] font-black whitespace-nowrap">Shisato Yano</div>
      <div class="mt-1 text-base whitespace-nowrap text-gray-500 dark:text-gray-400">自動運転エンジニア<br>@ Eight Knot Inc.</div>
    </div>
  </div>
  <div class="mt-6 flex flex-col gap-2 text-xl">
    <a href="https://x.com/4310sy" target="_blank" class="flex items-center gap-1 !text-gray-700 dark:!text-gray-300 !border-none">
      <carbon-logo-x />@4310sy
    </a>
    <a href="https://github.com/ShisatoYano" target="_blank" class="flex items-center gap-1 !text-gray-700 dark:!text-gray-300 !border-none">
      <carbon-logo-github />ShisatoYano
    </a>
  </div>
  <div class="mt-6 flex items-center gap-3">
    <img src="./images/deck_qr.svg" class="w-28 h-28" />
    <div class="text-sm font-bold text-gray-500 dark:text-gray-400">この資料</div>
  </div>
</div>

<div class="profile">
  <div class="profile-label">WHAT I DO</div>
  <div>船の自律航行システムのソフトウェア開発<br>自動運転の入門書OSSのメンテナ</div>

  <div class="profile-label">CAREER</div>
  <div class="career">
    <span>2011–2023</span><span><img src="./images/flag-jp.svg" alt="日本" class="flag" /></span><span>鉱山トラックの自動運転<ph-truck-fill class="job-icon" /></span>
    <span>2023–2025</span><span><img src="./images/flag-cn.svg" alt="中国" class="flag" /></span><span>ソーラーパネルの自動搬送<ph-solar-panel-fill class="job-icon" /></span>
    <span>2025–現在</span><span><img src="./images/flag-jp.svg" alt="日本" class="flag" /></span><span>船の自律航行<ph-boat-fill class="job-icon" /></span>
  </div>

  <div class="profile-label">ENVIRONMENT</div>
  <div>Ubuntu / WezTerm / Neovim / Claude Code</div>

  <div class="profile-label">SRE</div>
  <div>存在自体を最近知った(恥)</div>
</div>

</div>

<style>
.profile {
  display: grid;
  grid-template-columns: 6.75rem minmax(0, 1fr);
  gap: 3.1rem 1rem;
  font-size: 1.2rem;
  line-height: 1.6;
}

.profile-label {
  /* Yomogi は 400 のみ。太字にすると疑似太字で別の書体に見える */
  font-weight: 400;
  -webkit-text-stroke: 0.03em currentColor;
  color: var(--yano-accent);
}

.career {
  display: grid;
  grid-template-columns: auto auto 1fr;
  align-items: center;
  column-gap: 0.5rem;
  white-space: nowrap;
}

.job-icon {
  width: 1.3em;
  height: 1.3em;
  margin-left: 0.2em;
  vertical-align: -0.25em;
  color: var(--yano-accent);
}

.flag {
  display: block;
  height: 1.1em;
  border: 1px solid color-mix(in srgb, var(--yano-muted) 50%, transparent);
}
</style>

<!--
30秒。普段は船の自律航行のソフトを作っている。その前は鉱山トラック、中国でソーラーパネルの搬送と、ずっと自動運転。趣味で自動運転の入門書OSSのメンテナをしている。SREは最近知ったばかり。資料はQRから。

国旗: flag-icons(https://github.com/lipis/flag-icons、MIT License)
-->

---

## OSSメンテナとしての喜びとつらみ

<div class="mt-1 text-lg thick text-gray-500 dark:text-gray-400">AutonomousVehicleControlBeginnersGuide — 自動運転のアルゴリズムをPythonで学ぶ入門書OSS</div>

<div class="mt-4 flex gap-6">
  <img src="./images/dwa.gif" class="shot" alt="障害物をよけて進むシミュレーション" />
  <img src="./images/webbook.png" class="shot" alt="ウェブブックのトップページ" />
</div>

<div class="mt-4 stats">
  <div><span class="stat-label">スター</span><span class="num">1,980</span></div>
  <div><span class="stat-label">フォーク</span><span class="num">367</span></div>
  <div><span class="stat-label">コントリビューター</span><span class="num">57人</span></div>
  <div class="text-xs text-gray-400">2026年12月10日時点、botを除く</div>
</div>

<div class="mt-3 flex gap-10 text-xl">
  <div class="thick">毎日のようにIssueやPRが届く</div>
  <div v-click="1" class="thick text-[var(--yano-muted)]">捌くのはメンテナの自分1人</div>
</div>

<KeyMessage v-click="2">捌ききれない分が、渋滞になる</KeyMessage>

<style>
.shot {
  height: 14rem;
  padding: 0.25rem;
  background: white;
  border: 1px solid color-mix(in srgb, var(--yano-muted) 40%, transparent);
  border-radius: 0.375rem;
}

.stats {
  display: flex;
  align-items: baseline;
  gap: 2.5rem;
}

.stats .num {
  font-size: 2rem;
  font-weight: 900;
  color: var(--yano-accent);
}

.stat-label {
  margin-right: 0.6rem;
  font-size: 1rem;
  color: var(--yano-muted);
}

/* 2枚目の項目名と同じく、疑似太字を避けて縁取りで太く見せる */
.thick,
.stat-label {
  font-weight: 400;
  -webkit-text-stroke: 0.03em currentColor;
}
</style>

<!--
30秒。メンテナをしている自動運転の入門書OSS。左は障害物をよけながら進むアルゴリズムのシミュレーション、右はウェブブックのトップページ。スターは約2,000、コントリビューターは57人。毎日のようにIssueやPRが届くのは嬉しい
→ (クリック)でも、捌くのはメンテナの自分1人
→ (クリック)捌ききれない分が、渋滞になる
-->

---
clicks: 6
---

## これまでの流れと、詰まる場所

<PrFlow mode="jam" :stage="$clicks" class="mt-10" />

<KeyMessage v-click="6">ルールを書くだけでは、詰まりは減らなかった</KeyMessage>

<!--
75秒。Issueを立てて、PRを出して、CIが回って、レビューして、マージして公開。この流れのあちこちで詰まる
→ (クリック)Issueの段階。1つのIssueに複数のPRが来る。着手の宣言なしにいきなりPRが来る
→ (クリック)1人が何本もPRを抱えて、どれも進まない
→ (クリック)PRが重なると、CIのジョブが上限を超えて打ち切られる。コントリビューターからは自分のPRが落ちたように見える
→ (クリック)レビューでは、テストの程度が分からず確認方法を聞き返す。レビュー後に止まったままのPRも残る
→ (クリック)マージ後、サンプル集への追加が手作業
→ (クリック)ガイドやIssueのコメントでルールを伝えていた。それでも詰まりは減らなかった
-->

---
clicks: 7
---

## システム化した流れ

<PrFlow mode="system" :stage="$clicks" class="mt-12" />

<KeyMessage v-click="7">言いにくいことは、システムがその場で伝える</KeyMessage>

<!--
80秒。同じ流れに仕組みを置いた。実線はシステム化済み、点線はルールだけ
→ (クリック)Issueに /claim とコメントすると自動で担当になる。担当がいれば断る
→ (クリック)PRを開くと PR_Evidence が本文の確認方法や画像を確かめ、落ちた理由と直し方をbotがコメントする
→ (クリック)PRごとのCIジョブは12個から4個に減らした
→ (クリック)レビューは、AI(Claude Codeのレビュー用スキル)が30分ごとにPRを巡回して行い、投稿は自分が承認してから
→ (クリック)マージ後はサンプル集を自動で作り直す
→ (クリック)点線の3つはまだ手作業。CIの量も、負荷に合わせた調整は手で行う
→ (クリック)人が言いにくいことを、システムがその場で伝える
-->

---

## PRの詰まりは、ルールを書くだけでなく<br>システム化すると減らせる

<div class="mt-8 grid grid-cols-2 gap-8" lang="ja">

<div class="summary done">
  <div class="summary-title">システム化できたこと</div>
  <div>着手前の担当決め(/claim)</div>
  <div>事前チェックと、落ちた理由の通知(PR_Evidence)</div>
  <div>AIによるレビューと、マージ後のサンプル集の更新</div>
</div>

<div class="summary todo">
  <div class="summary-title">まだシステム化できていないこと</div>
  <div><span class="num">1人</span>が同時に開けるPRの数の制限</div>
  <div>更新が止まったPRの催促とクローズ</div>
  <div>一度に回すCIジョブの量の調整</div>
</div>

</div>

<KeyMessage>良いアイディアがあれば、懇親会で教えてください</KeyMessage>

<div class="closing-qr">
  <img src="./images/deck_qr.svg" />
  <div>この資料</div>
</div>

<style>
.summary {
  display: grid;
  align-content: start;
  gap: 0.6rem;
  padding: 1rem 1.2rem;
  border-radius: 0.5rem;
  font-size: 1rem;
  line-height: 1.45;
  word-break: auto-phrase;
}

.summary.done {
  border: 2px solid var(--yano-accent);
  background: var(--yano-accent-soft);
}

.summary.todo {
  border: 2px dashed var(--yano-muted);
}

.summary-title {
  font-size: 1.15rem;
  font-weight: 900;
  color: var(--yano-accent);
}

.summary.todo .summary-title {
  color: var(--yano-muted);
}

/* 下中央のKeyMessageと横に並ぶよう、右下の角に置く */
.closing-qr {
  position: absolute;
  right: 3.5rem;
  bottom: 1.5rem;
  display: grid;
  justify-items: center;
  gap: 0.25rem;
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--yano-muted);
}

.closing-qr img {
  width: 6rem;
  height: 6rem;
}
</style>

<!--
45秒。まとめ。ルールを書くだけでは詰まりは減らなかった。PRの前・最中・後の3か所はシステム化できた。PRの本数、止まったPRの扱い、CIの量はまだルールと手作業。良いアイディアがあれば懇親会で教えてください。ありがとうございました。
-->

---

<div class="message">

## PRの詰まりは、<br>ルールを書くだけでなく<br>システム化すると減らせる

</div>

<style>
.message {
  display: grid;
  place-content: center start;
  height: 100%;
}

.message h2 {
  font-size: 3rem;
  line-height: 1.35;
}
</style>

<!--
仮置き: 位置と中身は最後に決める
15秒。今日伝えたいのはこの1文。
-->
