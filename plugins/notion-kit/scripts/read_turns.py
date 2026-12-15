#!/usr/bin/env python3
"""Đọc các "lượt" hội thoại (dev nhắn -> Claude trả lời) của một session Claude Code
từ file transcript JSONL, để sub agent notion-saver biết đúng phần cần lưu lên Notion.

Một lượt = một tin nhắn thật của dev + mọi thứ Claude làm/trả lời cho tới tin nhắn thật kế tiếp.
Tool result, system-reminder, tin nhắn meta, sidechain (sub agent) không tính là lượt.

Mặc định BỎ lượt cuối cùng, vì đó chính là yêu cầu "lưu lên Notion" đang chạy.

Ví dụ:
  read_turns.py --list                 # mục lục các lượt (số thứ tự + câu mở đầu)
  read_turns.py --last 2               # 2 lượt gần nhất (không tính yêu cầu hiện tại)
  read_turns.py --range 3-5            # lượt 3 đến 5 (số theo --list)
  read_turns.py --last 1 --detail full # kèm tool call và tool result đầy đủ hơn
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

PROJECTS = Path.home() / ".claude" / "projects"

# Block text do harness chèn vào, không phải lời dev.
NOISE_PREFIXES = (
    "<system-reminder>",
    "<local-command-stdout>",
    "<local-command-stderr>",
    "<local-command-caveat>",
    "<task-notification>",
    "<ide_opened_file>",
    "<ide_selection>",
    "[Request interrupted",
)

LIMITS = {
    # detail: (độ dài tối đa của input tool call, của tool result)
    "brief": (200, 300),
    "full": (2000, 4000),
}


def find_transcript(session_id):
    if session_id:
        hits = sorted(PROJECTS.glob("*/%s.jsonl" % session_id), key=lambda p: p.stat().st_mtime)
        if hits:
            return hits[-1]
        sys.exit("Không thấy transcript cho session %s trong %s" % (session_id, PROJECTS))
    # Fallback: transcript mới ghi nhất của project ứng với cwd.
    key = re.sub(r"[^A-Za-z0-9]", "-", os.getcwd())
    cands = sorted((PROJECTS / key).glob("*.jsonl"), key=lambda p: p.stat().st_mtime) if (PROJECTS / key).is_dir() else []
    if not cands:
        sys.exit("Không xác định được session. Truyền --session <id> hoặc đặt CLAUDE_CODE_SESSION_ID.")
    return cands[-1]


def clean_prompt(content):
    """Trả về text lời dev, hoặc None nếu không phải tin nhắn thật."""
    if isinstance(content, str):
        blocks = [content]
    else:
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return None
        blocks = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
    blocks = [b for b in blocks if b.strip() and not b.lstrip().startswith(NOISE_PREFIXES)]
    text = "\n".join(blocks).strip()
    if not text:
        return None
    # Slash command được ghi dạng <command-name>/x</command-name><command-args>...</command-args>
    name = re.search(r"<command-name>(.*?)</command-name>", text, re.S)
    if name:
        args = re.search(r"<command-args>(.*?)</command-args>", text, re.S)
        text = (name.group(1).strip() + " " + (args.group(1).strip() if args else "")).strip()
    return text


def is_human(d):
    if d.get("type") != "user" or d.get("isSidechain") or d.get("isMeta") or d.get("isCompactSummary"):
        return False
    return (d.get("origin") or {}).get("kind") in (None, "human")


def trunc(s, n):
    s = s if isinstance(s, str) else json.dumps(s, ensure_ascii=False)
    s = s.strip()
    return s if len(s) <= n else s[:n] + " …[cắt, gốc %d ký tự]" % len(s)


def result_text(content):
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")


def load_turns(path):
    turns = []
    cur = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("isSidechain"):
                continue
            t = d.get("type")
            if t == "user":
                msg = d.get("message") or {}
                content = msg.get("content", "")
                if is_human(d):
                    text = clean_prompt(content)
                    if text is not None:
                        cur = {"idx": len(turns) + 1, "ts": d.get("timestamp", ""), "prompt": text, "items": []}
                        turns.append(cur)
                        continue
                if cur is not None and isinstance(content, list):
                    for b in content:
                        if isinstance(b, dict) and b.get("type") == "tool_result":
                            cur["items"].append(("result", result_text(b.get("content", "")), bool(b.get("is_error"))))
            elif t == "assistant" and cur is not None:
                for b in (d.get("message") or {}).get("content", []):
                    if not isinstance(b, dict):
                        continue
                    if b.get("type") == "text" and b.get("text", "").strip():
                        cur["items"].append(("claude", b["text"].strip()))
                    elif b.get("type") == "tool_use":
                        cur["items"].append(("tool", b.get("name", "?"), b.get("input", {})))
    return turns


def render(turn, detail, total):
    out = ["### Lượt %d/%d — %s" % (turn["idx"], total, turn["ts"][:16].replace("T", " ")), "", "**Dev:**", turn["prompt"], ""]
    for it in turn["items"]:
        kind = it[0]
        if kind == "claude":
            out += ["**Claude:**", it[1], ""]
        elif detail == "text":
            continue
        elif kind == "tool":
            out.append("- [tool] %s %s" % (it[1], trunc(it[2], LIMITS[detail][0])))
        elif kind == "result":
            out.append("  [kết quả%s] %s" % (" LỖI" if it[2] else "", trunc(it[1], LIMITS[detail][1])))
    return "\n".join(out).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--session", default=os.environ.get("CLAUDE_CODE_SESSION_ID"), help="session id (mặc định: $CLAUDE_CODE_SESSION_ID)")
    ap.add_argument("--last", type=int, help="đọc N lượt gần nhất")
    ap.add_argument("--range", dest="rng", help="đọc lượt A-B (số thứ tự theo --list)")
    ap.add_argument("--list", action="store_true", help="chỉ in mục lục các lượt")
    ap.add_argument("--include-current", action="store_true", help="không bỏ lượt cuối (yêu cầu lưu hiện tại)")
    ap.add_argument("--detail", choices=["text", "brief", "full"], default="brief",
                    help="text: chỉ lời dev + Claude; brief: thêm tool call/result rút gọn (mặc định); full: dài hơn")
    a = ap.parse_args()

    path = find_transcript(a.session)
    turns = load_turns(path)
    total = len(turns)
    pool = turns if a.include_current else turns[:-1]
    note = "" if a.include_current else " (đã bỏ lượt cuối là yêu cầu hiện tại)"

    print("# Transcript: %s" % path)
    print("# Tổng số lượt: %d%s" % (total, note))

    if a.list:
        for t in pool:
            first = " ".join(t["prompt"].split())
            print("%3d | %s | %s" % (t["idx"], t["ts"][:16].replace("T", " "), first[:100]))
        return

    if a.rng:
        m = re.fullmatch(r"(\d+)-(\d+)", a.rng.strip())
        if not m:
            sys.exit("--range phải có dạng A-B, ví dụ 3-5")
        lo, hi = int(m.group(1)), int(m.group(2))
        sel = [t for t in pool if lo <= t["idx"] <= hi]
    else:
        n = a.last if a.last is not None else 1
        sel = pool[-n:] if n > 0 else []

    if not sel:
        sys.exit("Không có lượt nào khớp (số lượt đọc được: %d)." % len(pool))
    print("# Đang đọc lượt %d–%d\n" % (sel[0]["idx"], sel[-1]["idx"]))
    for t in sel:
        print(render(t, a.detail, total))


if __name__ == "__main__":
    main()
