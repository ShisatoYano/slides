---
theme: default
title: OSSコントリビューションの渋滞を防ぐ交通インフラ整備
# 既定の '%s - Slidev' だとタブ名やSNSのカードのタイトルにツール名が付く
titleTemplate: '%s'
# GitHub Pages に公開する(scripts/build-pages.sh が見る)
publish: true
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
clicks: 4
---

<div v-if="$clicks < 2">

## OSSメンテナとしての喜びとつらみ

<div class="mt-1 text-lg thick text-gray-500 dark:text-gray-400">AutonomousVehicleControlBeginnersGuide — 自動運転のアルゴリズムをPythonで学ぶ入門書OSS</div>

<div v-if="$clicks < 1" class="pair mt-7 flex justify-center gap-8">
  <figure class="flex flex-col items-center">
    <figcaption class="caption thick">サンプルシミュレーション</figcaption>
    <img src="./images/dwa.gif" class="shot" alt="障害物をよけて進むシミュレーション" />
  </figure>
  <div class="plus thick">+</div>
  <figure class="flex flex-col items-center">
    <figcaption class="caption thick">理論や実装を解説するウェブ書籍</figcaption>
    <img src="./images/webbook.png" class="shot" alt="ウェブブックのトップページ" />
  </figure>
</div>
<div v-else-if="stats" class="mt-7 mx-auto max-w-[44.5rem] grid grid-cols-3 gap-10">
  <HandLineChart title="スター" :months="stats.months" :values="stats.stars" :seed="11" />
  <HandLineChart title="フォーク" :months="stats.months" :values="stats.forks" :seed="23" />
  <HandLineChart title="コントリビューター" :months="stats.months" :values="stats.contributors" unit="人" :seed="37" />
</div>
<div v-else class="mt-7 text-center text-[var(--yano-muted)]">data/repo_stats.json がありません(scripts/fetch_repo_stats.py で作る)</div>

</div>

<div v-else class="turn">
  <div class="thick">コントリビューションが届くのが毎日の楽しみに！しかし、、、</div>
  <div v-click="3" class="arrow thick">↓</div>
  <div v-click="3" class="thick">いっぱい来すぎて一人で処理しきれない💦</div>
  <div v-click="4" class="arrow thick">↓</div>
  <div v-click="4" class="conclusion">コントリビューションの渋滞が起き始めた</div>
</div>

<script setup>
// JSON は登壇前にスクリプトで作り直すもので、無い間もビルドを止めないよう glob で読む
const found = import.meta.glob('./data/repo_stats.json', { eager: true, import: 'default' })
const stats = Object.values(found)[0]
</script>

<style>
.caption {
  /* 見出しが画像より広いぶんを負の margin で相殺し、figure の幅を画像に近づける */
  margin: 0 -1rem 0.5rem;
  font-size: 1.45rem;
  white-space: nowrap;
  text-align: center;
  color: var(--yano-accent);
}

.pair {
  --shot-h: 16.5rem;
}

.plus {
  align-self: flex-end;
  display: flex;
  align-items: center;
  height: var(--shot-h);
  /* 字形が行の中で下寄りに出るぶん、上へ寄せる */
  padding-bottom: 0.6rem;
  font-size: 3rem;
  color: var(--yano-accent);
}

.shot {
  height: var(--shot-h);
  padding: 0.25rem;
  background: white;
  border: 1px solid color-mix(in srgb, var(--yano-muted) 40%, transparent);
  border-radius: 0.375rem;
}

.turn {
  display: grid;
  place-content: center;
  justify-items: center;
  gap: 0.6rem;
  height: 100%;
  font-size: 1.7rem;
  white-space: nowrap;
  text-align: center;
}

.turn .arrow {
  font-size: 1.8rem;
  color: var(--yano-muted);
}

.turn .conclusion {
  font-size: 2.6rem;
  color: var(--yano-emphasis);
  -webkit-text-stroke: 0.05em currentColor;
}

/* 2枚目の項目名と同じく、疑似太字を避けて縁取りで太く見せる */
.thick {
  font-weight: 400;
  -webkit-text-stroke: 0.03em currentColor;
}
</style>

<!--
30秒。メンテナをしている自動運転の入門書OSS。左は障害物をよけながら進むアルゴリズムのシミュレーション、右はウェブブックのトップページ
→ (クリック)スター、フォーク、コントリビューターの推移。スターは1,980、フォークは369、コントリビューターは58人(2026年12月10日時点。コントリビューターはmainにコミットがあるGitHubアカウント数、botを除く)
→ (クリック)コントリビューションが届くのが毎日の楽しみに。しかし、、、
→ (クリック)いっぱい来すぎて、メンテナの自分一人では処理しきれない
→ (クリック)コントリビューションの渋滞が起き始めた
-->

---
clicks: 7
---

## もともとのフローと渋滞の原因

<ContribRing :stage="$clicks" class="mt-4" />

<!--
75秒。もともとのコントリビューションの流れ。中央の帯がGitHub、左がコントリビューター、右がメンテナの領域。メンテナがIssueを立て、コントリビューターが担当を名乗ってPRを出す。PRでCIが回り、メンテナがレビューする。修正があれば依頼し、コントリビューターが直してPRを更新すると、またCIが回る。マージして公開されたら、次のIssueを立てて一周する
このフローのあちこちで渋滞が起きる
→ (クリック)Issueの段階。1つのIssueに複数のPRが来る
→ (クリック)担当を名乗らず、着手の宣言なしにいきなりPRが来る
→ (クリック)1人が何本もPRを抱えて、どれも進まない
→ (クリック)PRが重なると、CIがパンクして進まない
→ (クリック)レビューでは、テストの程度が分からず確認方法を聞き返す。この往復が長引く
→ (クリック)修正を依頼してから、音信不通になるPRも残る
→ (クリック)マージ後、ドキュメントの修正が忘れられがち
(後で決める。今はクリック段階なし)ガイドやIssueのコメントでルールを伝えていた。それでも渋滞は減らなかった
(GitHubのマークは https://github.com/logos の公式配布物)
-->

---
clicks: 6
---

## 渋滞を解消するためのインフラ整備

<ContribRing mode="system" :stage="$clicks" class="mt-4" />

<!--
80秒。もともとの輪に仕組みを入れて、流れを組み替えた。太い青の枠はシステム化済み
→ (クリック)Issueに /claim とコメントすると、botがその人をIssueにアサインする。すでに担当がいれば断る
→ (クリック)PRを開くと、まず PR_Evidence が中身を確かめる
→ (クリック)確かめるのは3つ。本文に確認方法(走らせたテストと見たもの)があるか、コードを変えたなら画像・GIFがあるか、自分が担当のIssueを参照しているか。落ちたら理由と直し方をbotがPRにコメントする
→ (クリック)CIは、PRでは一部のジョブ(4つ)だけを回し、全部のジョブは週1回の定期実行と手動で回すように分けた。PRごとのジョブは12個から4個に減った
→ (クリック)レビューは、AI(Claude Codeのレビュー用スキル)が30分ごとにPRを巡回して行う。その結果を見て、承認してマージに進むか、修正を依頼するかを自分が決める
→ (クリック)マージ後はドキュメント(サンプル集)を自動で更新する。残った③⑥は、まだシステム化できていない。次のスライドで
(後で決める。結論文の候補)言いにくいことは、システムがその場で伝える
-->

---

## できたこと、できてないこと

<div class="mt-12 grid grid-cols-[1.4fr_1fr] gap-8" lang="ja">

<div class="summary done">
  <div class="summary-title">自動化できた</div>
  <div>/claimで宣言すると、botがIssueにアサイン</div>
  <div>事前チェック(PR_Evidence): 確認方法・画像・担当Issue</div>
  <div>CIは、PRでは一部だけ・全部は週1回</div>
  <div>AIレビュー(30分ごとに巡回)</div>
  <div>マージ後のドキュメント自動更新</div>
</div>

<div class="summary todo">
  <div class="summary-title">まだできてない</div>
  <div class="cause"><span class="cause-num">3</span><span>1人が同時に開けるPRの数の制限</span></div>
  <div class="cause"><span class="cause-num">4</span><span>一度に回すCIジョブの量の調整</span></div>
  <div class="cause"><span class="cause-num">6</span><span>更新が止まったPRの催促とクローズ</span></div>
</div>

</div>

<KeyMessage class="closing-message">良いアイディアがあればぜひアドバイスください🙏</KeyMessage>

<div class="closing-qrs">
  <div class="closing-qr">
    <img src="./images/deck_qr.svg" />
    <div>この資料</div>
  </div>
  <div class="closing-qr">
    <img src="./images/repo_qr.svg" />
    <div>OSSリポジトリ</div>
  </div>
</div>

<style>
.summary {
  display: grid;
  align-content: start;
  gap: 1rem;
  padding: 1.4rem 1.2rem;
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
  /* Yomogi は 400 のみ。太字にすると疑似太字で別の書体に見える */
  font-weight: 400;
  -webkit-text-stroke: 0.03em currentColor;
  color: var(--yano-accent);
}

.summary.todo .summary-title {
  color: var(--yano-muted);
}

.cause {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  align-items: baseline;
  gap: 0.5rem;
}

.cause-num {
  display: inline-grid;
  place-items: center;
  width: 1.4em;
  height: 1.4em;
  border: 2px solid var(--yano-emphasis);
  border-radius: 50%;
  color: var(--yano-emphasis);
  font-size: 0.85em;
  line-height: 1;
}

.key-message.closing-message {
  /* .closing-qrs の right + QR 2つ + gap */
  padding-inline-end: calc(3.5rem + 2 * 5rem + 1rem);
  font-size: 1.5rem;
}

/* 下中央のKeyMessageと横に並ぶよう、右下の角に置く */
.closing-qrs {
  position: absolute;
  right: 3.5rem;
  bottom: 1.5rem;
  display: flex;
  gap: 1rem;
}

.closing-qr {
  display: grid;
  justify-items: center;
  gap: 0.25rem;
  font-size: 0.8rem;
  font-weight: 400;
  -webkit-text-stroke: 0.03em currentColor;
  color: var(--yano-muted);
}

.closing-qr img {
  width: 5rem;
  height: 5rem;
}
</style>

<!--
45秒。最後に、できたことと、できてないこと。ルールを書くだけでは詰まりは減らなかった。自動化できたのは5つ。/claimでの担当決め、PR_Evidenceの事前チェック、PRでは一部だけ・全部は週1回に分けたCI、AIレビュー、マージ後のドキュメント自動更新。まだできてないのは、4・5枚目の③④⑥。1人が同時に開けるPRの数、一度に回すCIの量、止まったPRの催促とクローズは、まだルールと手作業。良いアイディアがあればぜひアドバイスください。OSSリポジトリはQRから。
-->

---

<div class="message">

## 検証プロセスを強化して、<br>アウトプットの信頼度を上げていくことが大事！

</div>

<style>
.message {
  display: grid;
  place-content: center;
  height: 100%;
  text-align: center;
}

.message h2 {
  font-size: 2.4rem;
  line-height: 1.35;
  font-weight: 400;
  -webkit-text-stroke: 0.03em currentColor;
  color: var(--yano-emphasis);
}
</style>

<!--
15秒。最後に一言。検証プロセスを強化して、アウトプットの信頼度を上げていくことが大事。ありがとうございました。
-->
