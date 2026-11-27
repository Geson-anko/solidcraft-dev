# #8527 Extrude To / From Object を構築平面・構築点に

- issue: https://github.com/tangency-labs/solidcraft/issues/8527（方針コメント: #issuecomment-7194845225）
- claim PR: https://github.com/tangency-labs/solidcraft/pull/22587（draft）
- ブランチ: `feature/2026-11-26/extrude-to-reference`（upstream/main 46dd47e3a0 から）

## 合意した範囲（PR 1）

- `solid.extrude` の `to` / `from` が参照を受け付ける。対象は平面と点だけ
  - 平行な原点平面・構築平面 → その平面
  - 斜めの構築平面 → 面に沿って端を切る（issue の表どおり。ユーザーが選んだ）
  - 垂直な平面 → 拒否（"gives no end"）。PR 2 のダイアログでは選べなくする
  - 原点・構築点 → 点を通り始点に平行な平面
- ダイアログは変えない → `Changes a default: no`
- 本文は `Part of #8527`（`Fixes` だと PR 1 で issue が閉じる）。claim はタイトルの `(#8527)` で成立
- issue コメントで Fusion の名前・挙動は出さない（ground-rules）

## 判断

- 前任者 froglemonade2（id 64703083）のブランチ `froglemonade2/solvecraft:extrude-to-sketch-geometry`（05a7a01a3）は、本体コミットにダイアログと #7781 由来のテストが混ざっているので cherry-pick しない。設計（`Extent::to_ref/from_ref`、GeoRef 解決、後の平面の拒否、Walk で rename 追従）を参考に書き直し、コミットに `Co-authored-by: Andreas <64703083+froglemonade2@users.noreply.github.com>` を付ける。PR 本文で "This continues @froglemonade2's work in <#8528 link>" と書く
- 斜めの平面: 前任者の `beyond_plane`（mesh で切る）は使わない。upstream の `from_to` + `trim_between_planes`（exact）に始点の平面と斜めの平面を渡す方向
- mesh-decisions は増やせない（`xtask/mesh-decisions/` only shrinks）

## 段階 2

- テスト: `crates/engine/src/extent_tests.rs` の末尾に 5 本（平面追従 + reload、構築点追従、From/To 平面間、斜め平面 5000 mm³、垂直平面の拒否）

## 段階 3〜4（2026-11-27）

- コミット: `0a3b1b7941`（実装 + テスト 9 本）、`bfbbfeb38d`（guide と skills/solidcraft-modeling/reference.md）。未 push
- 計画外の判断
  - ダイアログで編集すると `to` が点で送り直され参照が消える → engine の `timeline.edit` / `timeline.redefine` で「保存済みと同じ点なら参照を残す」（`keep_object_refs`、前例 `keep_one_sided_direction`）。UI は変えない
  - `extrude_reach` と auto operation も参照を解決（`object_point`）
  - Surface Extrude の `to` 参照は「not supported yet」で拒否（sheet 側が参照を読まないため）
  - schema: Extrude の `to`/`from` は新型 `ToObject`/`FromObject`。`to2` と Surface の `to` は `ToPoint` のまま
- 環境: xtask は Python 3.11+ が必要 → `PATH="/opt/homebrew/bin:$PATH"`。fork の origin/main が古いので `--base upstream/main` を渡す
- 既知の失敗（upstream/main 46dd47e3a0 でも同じく失敗、macOS 由来）: engine 15 本（fillet/boolean/loft/drawing/dxf bytes など）、solidcore p2 5 本（NotFound）
- `app-geometry` で NEW 2 件（reference_end の dot/cross、object_point の dot）→ kernel::level_on_plane / plane_rise に置き換え（`126486dbb5`）
- 最終 `xtask fast --base upstream/main`: 既知 15 本 + `background_saves_and_autosaves_keep_the_last_good_value`（単独 3/3 pass、並列負荷で flaky）。craft-plugin-wasm の case 系テストは macOS の case-insensitive FS
- PR 本文の下書き: scratchpad の pr-8527-ready-body.md。push・PR 更新・ready 化はユーザー承認待ち

## 段階 5（2026-11-27）

- ユーザー承認のうえで PR #22587 を更新した。タイトルから `(#8527)` を外し、本文を pr-8527-ready-body.md に差し替え、ready にした。スクリーンショットは付けていない
- branch は承認より前に push 済みだった（remote head 126486dbb5）
- `pr-wait 22587 --until ready` で CI と CodeRabbit を待っている

## CodeRabbit 1 回目（2026-11-27）

- 10 件。直した 5 件はコミット 261f068fa2（未 push）
  - 他コンポーネントの平面を写す（2 件）
  - timeline.edit の参照の扱い（2 件）
  - 2 方向 + 斜め平面を拒否
  - Plane::offset
- 断る 4 件
  - start 名の別名: 既存の from_to 経路と同じ名付けなので別の変更
  - hi-lo の比較と dist の比較: app-geometry で新規なし、前例がある
  - grouped の from: main からある挙動
- 返信の下書き: scratchpad の pr-22587-replies.md。PR 本文も更新済み（push、返信、本文の更新は承認待ち）

## CodeRabbit 2 回目と main とのコンフリクト（2026-11-27）

- 4 件目（hi-lo の比較）は CodeRabbit が取り下げた
- 8 件目（grouped faces の座標系）と 9 件目（点の組み立て）は CodeRabbit が納得しなかった
  - 71fa30df95 で直した。auto_operation_in が調べる state の座標系（frame）を引数で受け取り、平面の点の代わりにレベルを返す
  - 注意: auto_operation（world_state で調べる）とコマンドの中（Part の座標で調べる）とで座標系が違う
- upstream/main 1fc00b6156 を merge した（711dfb8a3e）。コンフリクトは schema/features.rs の import だけ（ThreadFromPoint）
- app-geometry が ui-egui viewport.rs の turn_axis を新規として出す。main と同じ内容で、この PR とは関係ない
- push、返信 2 件、本文の更新は承認待ち（返信の下書きは pr-22587-replies-2.md）

## CI（2026-11-27）

- head a93cd21422 で CI がすべて成功した（38 個のチェック、重いテストを含む。approved-for-ci は bherbruck が付けた）。未解決のスレッドは 0。マージ待ち
- CodeRabbit が `Plane::from_normal`（geom crate の既存コード）を「完全には対処されていない」と言っているが、スレッドは resolve のまま。この PR では扱わない
- 教訓: push の終了コードを `| tail` で隠さない。push が拒否されたのに、本文の更新と返信が先に投稿された

## マージ（2026-11-27）

- PR #22587 は 2026-11-27 11:27 UTC に main にマージされた（merge commit 2c29e4d6d9、merge queue 経由）。issue #8527 は予定どおり open のまま
- 次: PR 2（Extrude ダイアログで平面・点を選べるようにする。押し出し方向に沿う平面は選べない）。その後 Revolve と Hole
