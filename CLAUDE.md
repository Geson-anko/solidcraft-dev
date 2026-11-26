# CLAUDE.md

このファイルは Claude Code が solidcraft-dev を扱う際のガイダンス。常時ロードされるので、手続きの詳細は skill に置き、ここには判断の拠り所だけを書く。

## このリポジトリの役割

- `solidcraft-dev` は [SolidCraft](https://github.com/tangency-labs/solidcraft) へコントリビュートするための個人用の作業リポジトリ。本家に置かない Claude の設定（`.claude/`）・`memory/`・この `CLAUDE.md` をコミットする
- `solidcraft/` は submodule で、ユーザーの fork を指す
    - `origin` = `https://github.com/Geson-anko/solidcraft.git`（fork。push 先はここだけ）
    - `upstream` = `https://github.com/tangency-labs/solidcraft.git`（本家。**push しない**）
- コードの変更は `solidcraft/` の中で行い、PR は fork のブランチから `tangency-labs/solidcraft` の `main` へ出す
- 本家のルールが正典。下に import する `solidcraft/AGENTS.md` の Hard rules と skill の表に従う。**AGENTS.md と本家 skill 内のパス（`.agents/skills/...`、`CONTRIBUTING.md`、`docs/...`）は `solidcraft/` からの相対パス**
- 本家の `.agents/skills/solidcraft-*` は `.claude/skills/` に symlink してあるので、skill として呼べる

@solidcraft/AGENTS.md

## 応答言語

ユーザーへの応答は日本語で行う。

- 散文・説明・要約・確認・質問・計画は日本語で書く。コード・コマンド・パス・識別子・ログの引用は原語のまま
- **`solidcraft/` に書くものはすべて英語**（コード、コメント、doc comment、テスト名、コミットメッセージ、ブランチ名、PR・issue・レビューの文）。本家の規則で、他の言語は defect として扱われる（skill `solidcraft-contributing` の Working as an agent）
- PR の本文は plain, literal English（1 文 1 アイデア、能動態、1 つの物に 1 つの語）。形式は skill `solidcraft-file-pr`
- solidcraft-dev 側の `CLAUDE.md`・skill・`memory/` は日本語で書く

## 開発原則

慎重さを速度に優先する。trivial なタスクでは判断で簡略化してよい。

1. **実装前に考える。** 仮定を明示し、解釈で成果物が変わる点だけ確認する。より単純な解があれば提示する
2. **シンプルさを優先。** 要求されていない機能・柔軟性・抽象化・起こり得ないシナリオ向けのガードを足さない（[memory/feedback_good_taste.md](memory/feedback_good_taste.md)、[memory/feedback_guards_within_scenarios.md](memory/feedback_guards_within_scenarios.md)）
3. **必要な範囲だけ変更。** 1 PR 1 トピック。周辺をついでに整形・リファクタしない。diff の各行を要求へトレースできる状態にする
4. **原因を直す。** 正しい修正が下の層（solidcore、共有ヘルパー）にあるなら、呼び出し側で回避せず issue でそう言う
5. **ゴール駆動。** 検証可能な成功条件（失敗するテスト → 通るテスト、測った値）を先に置き、満たすまで繰り返す

## 公開される操作は先に確認する

次は**必ず内容と宛先を示してユーザーの承認を得てから**行う（本家 skill `solidcraft-contributing` の 1 章と同じ方針）。

- fork への push、PR の作成・更新・ready 化、issue / PR へのコメント・`/claim`、レビューへの返信、画像の添付
- 承認は 1 回の操作に対してだけ有効。次の push では改めて確認する

次は**ユーザーの承認があってもしない**。

- `upstream`（tangency-labs）への push、`gh pr merge`・merge queue への投入、`ready to merge` / `approved-for-ci` ラベルの付与
- `main` への force push、他人が作業するブランチへの force push

## 開発フロー

既定は skill `solo-dev-cycle`（ソロで 計画 → テスト → 実装 → 自己レビュー → ドキュメント）。PR 周りは本家 skill に従う。

| 場面                                         | skill                                               |
| -------------------------------------------- | --------------------------------------------------- |
| issue 選び・重複確認・claim（draft PR）      | `solidcraft-contributing`                           |
| 変更の進め方（既定）                         | `solo-dev-cycle`（領域ごとの規則は AGENTS.md の表） |
| 依頼が「PR が ready になるまで任せる」       | `solidcraft-full-stop`                              |
| PR のタイトル・本文・スクリーンショット      | `solidcraft-file-pr`                                |
| push 後の CI・CodeRabbit 対応                | `solidcraft-babysit-pr`                             |
| fork の main を本家に追従・submodule の更新 | `sync-fork`                                         |
| 別タスク進行中に並行で進める                 | `do-on-worktree`                                    |

### solidcraft（submodule）の Git

- 作業ブランチは最新の `upstream/main` から切る。名前は `<種別>/<日付>/<内容>`（英語。例: `fix/2026-11-26/fillet-chain-refusal`）。種別は `feature` `fix` `refactor` `docs` `chore`
- コミットは英語で、ビルドが通る区切りごとに 1 つ。PR タイトルは `Area: what the user now gets`（`feat:` などの prefix・issue 番号・絵文字は付けない）
- push 前に `cargo xtask ci`（変更に必要な検査だけ走る）。反復中は `cargo xtask fast` や対象を絞った `cargo test -p <crate>`。**検査の実行中にブランチを切り替えない**（作業ツリーを読むため）
- main への追従は merge を使う（本家も merge を安いとしている。rebase は `--force-with-lease` が必要になり deny 設定とぶつかる）。**main に追いつくためだけの push はしない**（CI が全部やり直しになる）
- `--no-verify`、`git reset --hard`、`git clean -f`、未確認の破壊的操作をしない
- ビルドは重い。worktree を増やすときは `sccache` を検討する（skill `solidcraft-contributing` の Faster local builds）

### solidcraft-dev（このリポジトリ）の Git

- `.claude/`・`memory/`・`CLAUDE.md` の変更は、ユーザーに言われたときに main へ直接コミットしてよい（CI の無い設定リポジトリのため）。形式は `<種別>(<スコープ>): <内容>`（例: `chore(claude): add sync-fork skill`）
- **submodule のポインタ（`solidcraft`）は意図して更新するときだけ stage する。** 作業ブランチを checkout しているとポインタが動いて見えるが、それをコミットしない。更新するのは fork の main を本家に追従させたときだけ（skill `sync-fork`）
- `git add -A` / `git add .` を使わず、パスを指定して stage する

## エージェント運用

- **既定はシングルエージェント**（skill `solo-dev-cycle`）。本家 AGENTS 規約の「独立な部分は並列のサブエージェントで」は、調査や独立したチェックの並列化には使ってよいが、同じファイルを書く作業は並列にしない
- ユーザーへの質問は推奨案で進めたうえで報告の最後にまとめる（[memory/feedback_questions_at_end.md](memory/feedback_questions_at_end.md)）。ただし「公開される操作」は先に確認する
- 独立な tool 呼び出しは 1 メッセージで並列に出す（skill `maximize-parallels`）
- 中間メモは `memory/agents/<agent-name>/<task-slug>.md`

## Hooks・statusLine（`.claude/settings.json`）

| hook                               | 役割                                                                                          |
| ---------------------------------- | --------------------------------------------------------------------------------------------- |
| `pretooluse-guard-bash.py`         | `--no-verify`、`upstream`（tangency-labs）への push、`gh pr merge`、保護ラベルの付与をブロック |
| `compaction-recovery.sh` ほか 2 本 | compact 前後の状態退避と復旧                                                                  |

- hook は `python3`（macOS 標準の 3.9 でも動く書き方）と `bash` だけに依存し、fail-open
- statusLine（`.claude/scripts/statusline.sh`）は model・solidcraft-dev と solidcraft のブランチ・context 使用率を表示し、60% を超えると次のプロンプトで `/compact-prep` を促す
- `/compact-prep` は `/compact` 直前に判断構造を `${TMPDIR:-/tmp}/claude-compact-state/<session_id>.md` へ退避し、圧縮後は hook が読み戻すよう指示する。圧縮サマリーの next step は仮説として扱う

## メモリ参照

プロジェクト固有の規約・知見・ユーザーの好み・未決定事項は repo ルートの [memory/](memory/) に保存する（git 管理対象）。harness が自動ロードする `~/.claude/projects/.../memory/` は使わない。

セッション開始時、または規約が関係しそうなタスクに着手する前に [memory/MEMORY.md](memory/MEMORY.md) を確認する。新しい規約・フィードバック・決定が判明したら 1 メモリ 1 ファイルで足し、`MEMORY.md` から 1 行リンクを張る。本家の規則（AGENTS.md・CONTRIBUTING.md・skill）に書いてあることは memory に写さない。

## 索引（solidcraft-dev 側の skill）

- 開発フロー: `/solo-dev-cycle` / `/do-on-worktree` / `/sync-fork` / `/maximize-parallels`
- `.claude/` 編集: `/edit-dot-claude` / context 管理: `/compact-prep` / 言語切替: `/japanese`
- 本家の skill（`solidcraft-*`）は上の AGENTS.md の表を参照
