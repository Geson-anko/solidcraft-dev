#!/usr/bin/env python3
"""PreToolUse hook (matcher: Bash): block commands that break the contribution rules.

- ``git commit --no-verify`` / ``-n``: commit hooks を飛ばさない。``git -c k=v commit -n``
  のようにグローバルオプションを挟んだ形も含む
- 本家（``upstream`` / tangency-labs）への ``git push``: push 先は fork（``origin``）だけ
- ``gh pr merge``: merge はメンテナーと merge queue の仕事
- ``gh pr edit --add-label`` で ``ready to merge`` / ``approved-for-ci`` を付ける:
  メンテナーがレビュー後に付けるラベル

ブロック時は exit 2 + stderr で理由を Claude に返す。解析に失敗したら fail-open
（exit 0）。依存は標準ライブラリのみ。macOS 標準の python3（3.9）で動くように書く。
"""

from __future__ import annotations

import json
import re
import shlex
import sys

# Command separators after which a new simple command starts.
_SEPARATORS = {"&&", "||", ";", "|", "&"}
_UPSTREAM_REMOTES = {"upstream"}
_UPSTREAM_URL = re.compile(r"tangency-labs/solidcraft", re.IGNORECASE)
_PROTECTED_LABELS = {"ready to merge", "approved-for-ci"}

_NO_VERIFY_HINT = "`git commit --no-verify` は禁止。hook を通してからコミットする。"
_UPSTREAM_PUSH_HINT = (
    "本家（upstream / tangency-labs/solidcraft）への push は禁止。"
    "push 先は fork の `origin` だけ（CLAUDE.md「公開される操作は先に確認する」）。"
)
_MERGE_HINT = (
    "`gh pr merge` は禁止。merge はメンテナーが `ready to merge` を付け、"
    "merge queue が行う（skill `solidcraft-full-stop`）。"
)
_LABEL_HINT = (
    "`ready to merge` / `approved-for-ci` はメンテナーがレビュー後に付けるラベル。"
    "自分の PR に付けない（skill `solidcraft-full-stop`）。"
)


def _split_commands(command: str) -> list[list[str]]:
    """Split a shell line into simple commands (token lists)."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|")
    lexer.whitespace_split = True
    commands: list[list[str]] = [[]]
    for token in lexer:
        if token in _SEPARATORS:
            commands.append([])
        else:
            commands[-1].append(token)
    return [c for c in commands if c]


def _strip_env_prefix(tokens: list[str]) -> list[str]:
    """Drop leading ``VAR=value`` assignments."""
    index = 0
    while index < len(tokens) and re.fullmatch(
        r"[A-Za-z_][A-Za-z0-9_]*=.*", tokens[index]
    ):
        index += 1
    return tokens[index:]


def _git_subcommand(tokens: list[str]) -> list[str]:
    """Return ``[subcommand, *args]`` of a git call, dropping global options."""
    if not tokens or tokens[0] != "git":
        return []
    index = 1
    while index < len(tokens) and tokens[index].startswith("-"):
        # These take their value as the next token.
        index += 2 if tokens[index] in ("-c", "-C") else 1
    return tokens[index:]


def _is_commit_no_verify(args: list[str]) -> bool:
    if not args or args[0] != "commit":
        return False
    for token in args[1:]:
        if token == "--no-verify":
            return True
        # Short option cluster such as -n or -an (but not --long options).
        if re.fullmatch(r"-[a-zA-Z]+", token) and "n" in token[1:]:
            return True
    return False


def _is_upstream_push(args: list[str]) -> bool:
    if not args or args[0] != "push":
        return False
    positional = [t for t in args[1:] if not t.startswith("-")]
    if not positional:
        return False
    remote = positional[0]
    return remote in _UPSTREAM_REMOTES or bool(_UPSTREAM_URL.search(remote))


def _gh_pr_args(tokens: list[str]) -> list[str]:
    if len(tokens) >= 3 and tokens[0] == "gh" and tokens[1] == "pr":
        return tokens[2:]
    return []


def _adds_protected_label(args: list[str]) -> bool:
    if not args or args[0] != "edit":
        return False
    labels: list[str] = []
    for index, token in enumerate(args):
        if token == "--add-label" and index + 1 < len(args):
            labels.append(args[index + 1])
        elif token.startswith("--add-label="):
            labels.append(token.split("=", 1)[1])
    for value in labels:
        for label in value.split(","):
            if label.strip().lower() in _PROTECTED_LABELS:
                return True
    return False


def _check(tokens: list[str]) -> str | None:
    git_args = _git_subcommand(tokens)
    if _is_commit_no_verify(git_args):
        return _NO_VERIFY_HINT
    if _is_upstream_push(git_args):
        return _UPSTREAM_PUSH_HINT
    pr_args = _gh_pr_args(tokens)
    if pr_args[:1] == ["merge"]:
        return _MERGE_HINT
    if _adds_protected_label(pr_args):
        return _LABEL_HINT
    return None


def main() -> int:
    try:
        data = json.load(sys.stdin)
        command = data["tool_input"]["command"]
        commands = _split_commands(command)
    except Exception:
        return 0

    for raw in commands:
        reason = _check(_strip_env_prefix(raw))
        if reason:
            print(reason, file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
