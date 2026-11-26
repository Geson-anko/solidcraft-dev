---
name: do-on-worktree
description: solidcraft（submodule）で進行中の別タスクを止めずに、upstream/main から分岐した git worktree で新しいタスクを並行して進める手順。現在のブランチで別作業が進行中なのに独立した変更を依頼されたとき、「worktree で」「裏で進めて」と言われたときに参照する。
---

# solidcraft の worktree で並行作業する

`solidcraft/` は submodule なので、`EnterWorktree` ツール（solidcraft-dev 自体の worktree を作る）は使わない。
`git -C solidcraft worktree add` で submodule の worktree を作る。置き場所は本家の `.gitignore` が無視する
`solidcraft/.claude/worktrees/<name>/`（`settings.json` の `additionalDirectories` に登録済み）。

## いつ使うか

- `solidcraft/` の現在のブランチで別タスクが進行中（未コミット変更、検査の実行中、レビュー待ち）
- それとは独立した変更を依頼された。関連する変更なら同じブランチで続ける。迷ったら独立性をユーザーに確認する
- **検査（`cargo xtask ci` / `fast`）の実行中にブランチを切り替えたいとき**も worktree を使う（検査が作業ツリーを読むため）

## 手順

### 1. worktree を作る

```bash
git -C solidcraft fetch upstream
git -C solidcraft worktree add .claude/worktrees/<name> -b <種別>/<日付>/<内容> upstream/main
```

`<name>` は内容が分かる短い名前（例: `fillet-refusal`）。

### 2. 作業する

- コマンドは絶対パスか `git -C solidcraft/.claude/worktrees/<name>` で対象を明示する。他の worktree のブランチを切り替えない
- 開発の進め方は skill `solo-dev-cycle`

### 3. ビルドと検査

- worktree ごとに `target/` ができ、初回ビルドは重い。`sccache` を使うと 2 本目以降が速い（skill `solidcraft-contributing` の Faster local builds。リポジトリの `.cargo/config.toml` には書かない）
- 大きなビルドを複数の worktree で同時に走らせない
- `cargo xtask ci` は worktree のディレクトリで実行する

### 4. PR を出す

skill `solidcraft-file-pr` の形式で、ユーザーの承認を得てから fork に push し PR を作る。

### 5. 後始末

worktree は残しておく。消すのはユーザーが指示したときだけで、未 push の commit が無いことを確かめてから:

```bash
git -C solidcraft worktree remove .claude/worktrees/<name>
```

## 注意点

- 進行中タスクのブランチに commit しない
- `--force` で worktree を消さない（未コミットの作業が消える）
