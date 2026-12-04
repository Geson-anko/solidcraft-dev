---
name: project-design-docs-are-maintainer-owned
description: 本家の docs/design/ はメンテナが判断する設計資料。機能の PR で書き換えず、ずれは PR 本文で触れる（2026-11-28、PR #23120 が status:decision で保留になった）
metadata:
  type: project
---

2026-11-28、PR #23120 で Preferences のツールチップの文言を変えた。そのついでに `docs/design/preferences/pages/tools.md` の引用も書き換えたところ、bherbruck が「設計資料の変更は自分で判断する」と `status:decision` を付けて保留にした。

**Why:** `docs/design/preferences/` は非公開のデザインボードの写しで、文言とホバーテキストを verbatim で記録している。正はボードとこの資料の側で、コードとのずれは「mismatches with the code」として書く作りになっている。直すなら docs だけの別 PR にする（同フォルダの README）。過去には機能の PR で書き換えた例もあるが、判断はメンテナがする。

**How to apply:** コードの文言や挙動を変えて `docs/design/` の記述とずれても、資料は書き換えない。PR 本文に「`docs/design/...` の記述と違う文言・挙動になった」と 1 行書いて、メンテナに任せる。`grep` で古い記述が見つかっても、その資料の README を読んでから扱いを決める。経緯は [[extrude-dialog-reference-picks]] の作業メモ。
