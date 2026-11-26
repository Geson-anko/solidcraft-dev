---
name: sync-fork
description: fork（Geson-anko/solidcraft）の main を本家 tangency-labs/solidcraft の main に追従させ、必要なら solidcraft-dev の submodule ポインタを更新する手順。「fork を最新に」「upstream に追従」「submodule を更新」と言われたとき、または新しい作業を始める前に参照する。
---

# fork の main を本家に追従させる

作業ブランチは常に `upstream/main` から切るので、日々の作業に fork の `main` の更新は必須ではない。
fork の `main` と submodule のポインタを揃えたいときにこの手順を使う。

## 前提チェック

```bash
git -C solidcraft status --short          # 空であること
git -C solidcraft branch --show-current   # 作業ブランチなら、先に commit してから main に移る
```

## 手順

### 1. 本家の main を fast-forward で取り込む

```bash
git -C solidcraft fetch upstream
git -C solidcraft switch main
git -C solidcraft merge --ff-only upstream/main
```

- `--ff-only` が失敗したら fork の main が本家と分岐している。reset で捨てず、`git -C solidcraft log upstream/main..main --oneline` で分岐した commit を示してユーザーに相談する

### 2. fork に push する（公開操作）

ユーザーに「fork の main を `<sha>` に更新する」と伝えて承認を得てから:

```bash
git -C solidcraft push origin main
```

### 3. submodule のポインタを更新する（solidcraft-dev 側）

ユーザーが更新を望むときだけ行う。

```bash
git submodule status            # 先頭が + ならポインタと checkout がずれている
git add solidcraft
git commit -m "chore(submodule): bump solidcraft to <short-sha>"
```

- 作業ブランチを checkout したままポインタを stage しない（fork の main にある commit だけを指す）

## やってはいけないこと

- `upstream` への push（hook がブロックする）
- `git reset --hard upstream/main` で fork の main を合わせる（分岐した commit が消える）
- 作業ブランチの都合でポインタをコミットする
