---
name: solo-dev-cycle
description: solidcraft への 1 つの変更を、サブエージェントに委譲せず自分で 0. 着手確認 → 1. 計画 → 2. 失敗するテスト → 3. 実装 → 4. 自己レビュー → 5. ドキュメントと PR の準備 の段階でロールを切り替えながら逐次進める既定の開発フロー。issue を直す・機能を足すなど、solidcraft/ のコードを変える依頼を受けたときに参照する。
---

# ソロ開発サイクル（solidcraft 版）

サブエージェントを起動せず、**自分自身**が各ロールを順に演じて 1 つの変更を仕上げる。
骨格は mujou の solo-dev-cycle と同じで、規則・検査コマンド・PR の作法は本家 skill
（`solidcraft/.agents/skills/`、`.claude/skills/solidcraft-*` から symlink）に従う。

| 状況                                                    | 使うもの                                         |
| ------------------------------------------------------- | ------------------------------------------------ |
| 規模を問わず、solidcraft のコードを変える（既定）       | **この skill**                                   |
| 「PR が ready になるまで任せる」「full stop で」と依頼 | この skill の後、`solidcraft-full-stop` の Gate |
| 数回の tool 呼び出しで終わる trivial な修正             | どちらも使わない（直に直し、検査だけ通す）       |

## 原則

- **委譲しない。** 調査・実装・レビューを自分で行う。独立した調査（複数領域のコード検索など）だけは並列のサブエージェントに出してよい
- **段階を飛ばさない。** 省略してよいのは「段階の省略基準」に該当する場合だけ
- **切り替わりを宣言する。** 「段階 3（実装）に入る」と 1 行述べてから着手する
- **`solidcraft/` に書くものは英語。** コード・コメント・テスト名・コミット・PR 本文すべて
- **公開される操作（push、PR、コメント）は都度ユーザーの承認を得る**（CLAUDE.md）

## 段階

### 0. 着手確認（重複と claim）

コードを書く前に、同じ作業が既に無いかを確かめる（skill `solidcraft-contributing` の Rules for every PR）。

```bash
gh issue view <N> -R tangency-labs/solidcraft --comments
gh pr list -R tangency-labs/solidcraft --state open --search "#<N>"
gh pr list -R tangency-labs/solidcraft --state all --search "<keywords>"
```

- 誰かが持っていたら止めてユーザーに報告する。競合する PR を出さない
- 依存の追加・バックグラウンド処理・新しい種類の機能は、作る前に issue でメンテナーの同意を取る（断られやすい）
- claim（空コミット + draft PR）は公開操作なので、タイトルと本文を見せて承認を得てから行う
- ブランチは最新の `upstream/main` から切る:

```bash
git -C solidcraft fetch upstream
git -C solidcraft switch -c <種別>/<日付>/<内容> upstream/main
```

### 1. 計画

要件を変更方針に変換する。コードはまだ書かない。

- `solidcraft/AGENTS.md` の skill 表から**領域の skill を選んで読む**（kernel なら `solidcraft-kernel-rules` と `solidcraft-layers`、UI なら `solidcraft-ui`、コマンドなら `solidcraft-commands` など）
- 決めること: 変える層（kernel は `solidcore/`、feature はその API を呼ぶ）／触るファイル／テストの置き場所と期待値の導き方／Hard rules に触れる点（never crash、文言は locales の pending、format 変更は pending ファイル、既定値の変更は `Changes a default:`）
- 解釈で結果が変わる点だけユーザーに確認する。軽微な選択は自分で決めて 1 行理由を添える

### 2. 失敗するテスト

修正より先に、直したい挙動を示すテストを書く（skill `solidcraft-tests`）。

- 既存の領域のテストファイルに足す。バグ名のファイルを新設しない（#3226）
- 期待値は手で導いた値（体積・形状・拒否の文言など）。SolidCraft の出力に合わせて期待値を決めない
- **ゲート:** そのテストだけを走らせ、期待どおりに失敗することを見る（red）。例: `cargo test --profile ci -p <crate> --lib -- <test_name>`

### 3. 実装

段階 2 のテストを green にする最小の変更を入れる。

- テストを通すために期待値を緩めない、`#[ignore]` しない。緩めたくなったら仕様の再解釈なので段階 1 に戻る
- ビルドが通る区切りごとにコミットする（英語、1 コミット 1 関心事）
- **ゲート:** 対象テストが green、`cargo xtask fast` が green

### 4. 自己レビュー

記憶ではなく diff を根拠に読み直す（skill `solidcraft-full-stop` の Review it yourself）。

1. `git -C solidcraft diff upstream/main...HEAD` を通しで読む
2. 観点: AGENTS.md の Hard rules（no unwrap/expect/panic/unsafe outside tests、層の境界、commands、licences、lists）／領域 skill の規則／1 トピック・余計なファイル無し（`plan/`、`target*/`、生成物、画像）／要求からトレースできない行
3. 整理できる箇所はテストを green に保ったまま簡素化する。仕様レベルの欠陥なら段階 3 に戻る
4. **ゲート:** `cargo xtask ci` が green（実行中にブランチを切り替えない）。走らなかった検査は走らなかったと記録する

### 5. ドキュメントと PR の準備

- 変更で古くなった docs・skill（`skills/` の MCP 用 skill を含む）・生成でない一覧を直す。生成物（`docs/features.md`、`THIRD-PARTY-LICENSES.txt`）は手で編集しない
- 見える UI の変更・モデルの見た目の変更なら、自分でアプリを動かしてスクリーンショットを撮る（skill `solidcraft-agent-tools`）。それ以外は画像不要
- PR のタイトル・本文を skill `solidcraft-file-pr` の形式で下書きし、ユーザーに見せて承認を得てから push / PR 作成・更新する
- push 後は skill `solidcraft-babysit-pr` で CI と CodeRabbit を見る

## 段階の省略基準

- **段階 0 の claim を省略可**: issue の無い小さな docs 修正。ただし重複確認は省略しない
- **段階 2 を省略可**: 振る舞いの変わらない純リファクタ、docs のみの変更
- **段階 1・3・4 は省略しない**。段階 5 で同期対象が無ければ「ドキュメントへの影響なし」と 1 行述べる

## 記録

`memory/agents/orchestrator/<task-slug>.md` に 1 ファイルで残し、段階ごとに追記する。
書く内容: issue 番号・ブランチ・PR 番号、計画、計画外の判断と理由、自己レビューの指摘と対応、却下した案、走らせた検査とその結果。
