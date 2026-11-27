---
name: feedback-screenshots-in-dev-repo
description: PR に載せるスクリーンショットは solidcraft-dev の screenshots/ に置く。fork（Geson-anko/solidcraft）には置かない（2026-11-27 のユーザーの指示）
metadata:
  type: feedback
---

2026-11-27、PR #23120 のスクリーンショットを fork の画像専用ブランチに上げたところ、ユーザーが「solidcraft-dev に置いてほしい。fork ではなく。solidcraft-dev は開発の外側の置き場所なので」と指示した。

**Why:** fork は本家へ出すコードの置き場所で、開発の外側のもの（設定、メモ、画像）は solidcraft-dev が持つ、という分け方をユーザーがしている。

**How to apply:** 撮った画像は `screenshots/pr-<PR 番号>/` に置き、パスを指定して stage し、solidcraft-dev の main にコミットして push する（`docs(screenshots): ...`）。PR 本文からは raw URL をコミットの SHA で参照する（`https://raw.githubusercontent.com/Geson-anko/solidcraft-dev/<sha>/screenshots/pr-<N>/<file>.png`）。fork には画像のブランチを作らない。撮影の手順は [[extrude-dialog-reference-picks]] の作業メモ（control channel の使い方、言語の一時切り替え）を参照。
