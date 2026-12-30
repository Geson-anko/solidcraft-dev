---
name: feedback-build-output-on-data-volume
description: cargo のビルド結果は外付けの /Volumes/Data/solidcraft-target に置く。メインディスクに target/ を作らない（2026-12-09、ディスクが満杯になった）
metadata:
  type: feedback
---

cargo のビルド結果（`CARGO_TARGET_DIR`）は `/Volumes/Data/solidcraft-target` に置く。メインディスク（`/System/Volumes/Data`）に `target/` を作らない。worktree をいくつ使っても、この 1 か所を共有する。

**Why:** 2026-12-09、`solidcraft/target/`（112 GB）と確認用の `target-main` があるところに、worktree 2 本の並行ビルドを走らせ、メインディスクが満杯（ENOSPC）になった。Claude Code の一時ファイルも書けなくなり、コマンドを 1 つも起動できなくなった。ユーザーに「メインディスクが死にます」と言われ、target を `/Volumes/Data` に移した。

**How to apply:**
- `.claude/settings.local.json` の `env.CARGO_TARGET_DIR` で設定してある。効いていないシェルやサブエージェントには、`CARGO_TARGET_DIR=/Volumes/Data/solidcraft-target` を明示して渡す
- `/Volumes/Data` は exFAT。ハードリンクが使えず、ビルドが遅くなることがある
- 外付けなので、外れているとビルドが失敗する。そのときはユーザーに確かめる。メインディスクに戻して走らせない
- 確認用に main を別にビルドするときも、同じボリュームの下に置く（例: `/Volumes/Data/solidcraft-target-main`）
- 大きなビルドを並行で走らせる前に、`df -h /System/Volumes/Data` で空きを確かめる
