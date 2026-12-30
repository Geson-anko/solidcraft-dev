# #8527 Extrude to2（2 方向の 2 側目 To Object）を構築平面・構築点に

- worktree: solidcraft/.claude/worktrees/extrude-to2-reference
- ブランチ: feature/2026-12-10/extrude-to2-reference（upstream/main f027ee4847 から）
- 重複確認: open PR に to2 の参照対応なし（#29352 は Revolve）

## 判断
- `extent.to2_ref` を追加。`to2` の walk は `pick_if = to2_ref.is_none()`、`named_picks()[2]` も参照なしのときだけ true
- 斜めの平面は 2 側目では拒否（2 側目は level で終わるため。既存の斜め face の拒否と同じ扱い）。メッセージは別文言
- 参照の 2 側目は body を Join 対象に入れない（face がないので）
- schema: `ToObject2` を `object_target!` の 4 引数形で追加（Revolve PR #29352 と同じマクロ拡張。同一 hunk なので merge は衝突しにくい想定）
- script replay の `drop_legacy_reference_point_names` は変更不要（to2_ref を持つ step は今回以降しかなく、名前は既に少ない）
- テストは brief では tests.rs だが、既存の Extrude To 参照テストは extent_tests.rs にあるのでそちらに置いた
- ドキュメント: guide features.md と skills/solidcraft-modeling/reference.md に 1 文ずつ

## 結果（2026-12-10）
- コミット 40b0042fd0（1 つ、未 push）。length_fields.txt を bless で 5 行追加
- red: 新テスト 6 本が `to2 must be a point` で失敗 → 実装後すべて pass
- チェック: xtask の静的チェック全部 OK、clippy workspace OK。doc/engine/io のテストの失敗は upstream/main でも同じく失敗（macOS 由来）を確認済み
- `cargo xtask ci` は worktree では fmt ステップで止まるので個別に実行した
