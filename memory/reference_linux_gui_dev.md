---
name: linux-gui-dev
description: Linux 開発機 (SSH 接続) でのビルド出力先と GUI の起動・操作・撮影の手順
metadata:
  type: reference
---

Linux 開発機 (Debian 13、RTX 4060) には SSH で接続して使う。2026-12-30 に確認した状態:

- ビルド出力先は `~/hdd/solidcraft-target`。`~/.cargo/config.toml` と `~/.bashrc` の `CARGO_TARGET_DIR` で指定。`cargo xtask` の一部は環境変数しか見ないので両方要る
- `~/.bashrc` の先頭が、SSH のシェルからログイン中の GNOME (Wayland) セッションに窓を出せるようにする。そのセッションが無ければ窓は出ない
- 起動: `solidcraft/` で `cargo run -p solidcraft -- --sample --control 7878`
- 操作と撮影: `.claude/scripts/sc-control.py 'ui.screenshot {"path":"/abs/shot.png"}'`。撮った PNG は Read で見る
- `ui.screenshot` は窓が完全に隠れるか最小化だと失敗する。モデルだけなら `ui.render`
- OS 全体のマウス操作やデスクトップ撮影の手段は無い。操作できるのはアプリの中だけ
