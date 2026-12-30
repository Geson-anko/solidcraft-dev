# #8527 PR 3: Hole To Object を構築平面・構築点に（engine）

- issue: #8527（PR 1 = #22587 マージ済み、PR 2 = #23120 は status:decision で保留中）
- ブランチ: `feature/2026-12-04/hole-to-reference`（upstream/main 07a44068c9 から）
- 重複: Revolve / Hole の To Object を扱う open PR なし（2026-12-04 確認）

## 方針（2026-12-04）

- ユーザーの指示は「全部の作業を終えておく」。#8527 の残り（Revolve と Hole）と解釈し、質問は最後にまとめる
- Hole から。Revolve は平面の扱い（軸を含む平面のどちらの半平面か、軸を含まない平面）の判断待ち。推奨は「軸を含む平面だけ、回転方向に最初に当たる半平面、ほかは拒否」
- engine だけ。ダイアログは PR 2（#23120）が `object_point` などを変えていて、ぶつかるので、PR 2 のマージ後に回す
- claim の draft PR は未作成（公開の操作なので承認待ち）

## 実装

- `FeatureKind::Hole::to_ref: Option<ObjectRef>`、format pending の `hole-to-reference.rs`
- eval: `hole_to_at`（参照か保存された点を `ObjectAt` で返す）、`hole_depth_to` が `Option<&ObjectAt>` を取る。平面は `level_on` で軸との交わりの深さ、軸に沿う平面は「gives no end」で拒否。パターンのコピーは `moved_object`（carried → m の順に点と平面を動かす）。図面の穴の注記（`drawing/hole_callout.rs`）も同じ深さを使う
- engine: `solid.hole` の `to` を `object_param` で読む（Extrude と共通）。`keep_object_refs` を Hole に広げた（edit の `to_ref` パスと redefine）
- ui-egui: Hole の編集ダイアログの読み込みのパターンに `to_ref: _` を足しただけ
- テスト（engine tests.rs、既存の `hole_to_object_and_at_sketch_points` の後ろ）: 平面の追従と reload、スケッチの 2 点（48π → 24π、2 × 48π）、構築点（28π）、斜めの平面（40π）、軸に沿う YZ の拒否、redefine で参照が残る、パターン 3 個（3 × 48π → 3 × 24π）
- 名前 `Top` は原点平面の別名として予約されている（構築平面に使えない）

## 検査

- red: 4 本が「`to` must be a point」で落ちることを確認
- 通ったもの: workspace check、fmt、app-geometry（新規なし）、mesh-decisions、lists、skills、format pending、clippy（doc、engine、ui-egui）
- `cargo xtask layers` は、基準なしで走らせると fork の古い main と比べて違反を 2 件出す。`--base upstream/main` を付けると OK
- コミット: d8570eb3ad（実装とテスト）、787cb15ab1（docs: guide、MCP skill の reference.md）
- 段階 4: レビューはエージェントに回した（ユーザーの指示）

## 段階 4: レビューエージェント（2026-12-04）

- 1 順番の拒否の文言が Extrude 専用（"before the extrude"）: 直した。"`{name}` must come before the feature that uses it in the timeline"
- 2 参照があるのに、保存された点（平面の原点）に面の名前が付き、あとで面が変わると reselect で止まる: Hole の `to` に `#[walk(pick_if = to_ref.is_none())]` を付けた。derive の PickIf は `Each<Vec3>` を要るので、walk.rs の `point!` マクロに `Option<$t>` の実装を足した。Extrude にも同じ問題がある（PR 1 のコード）→ follow-up
- 3 参照の解決に component の座標の状態を使っていない（Extrude は state_in_frame）: 別コンポーネントの面から作った平面だけの話で、可能性は低い。直さない
- 4 パターンのコピーは「動いた平面」まで掘る: 点と同じ扱いで正しい。ガイドの書き方を直した
- 5 エラーの言い換え、6 二重の解決: 直さない（手で壊したファイルだけ、見た目だけ）
- 7 テスト: 名前の変更とタイムラインの順番のテストを足した（`a_hole_reference_follows_a_rename_and_must_come_first`）。構築点をパラメータで動かすテストはない（construct.point.vertex に式を渡せないため）
- コミット 3e65615ce0
- 落ちたテスト: `a_hole_wider_than_the_part_...` と `a_new_hole_never_takes_...` は KNOWN_FAILING_TESTS にある。残りの 3 本（extent_tests 2 本、countersunk 1 本）を、worktree `../solidcraft-main-check` と `target-main` を使って upstream/main で確認中

## #8527 の残りの順番（2026-12-08、ユーザー了承）

- #28817（Hole）を draft で出した。Extrude の面の名前の修正と Revolve は worktree で並行して進める
- #23120 のマージ後に、Hole と Revolve のダイアログで平面・点を選べるようにする
- Extrude の 2 つ目の側（`to2`）で平面・点を受け付ける作業は、ダイアログの作業が終わってから始める
