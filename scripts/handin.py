#!/usr/bin/env python3
"""把一个文件夹收成能交出去的清单。默认只读，--apply 才移动和改名。"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

INSTALLER = {".exe", ".msi", ".msix"}
DOC = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".md", ".csv", ".zip"}
IMAGE = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}
SHOT_KEYS = ("screenshot", "screen shot", "snip", "捕获", "截图", "屏幕截图", "qq截图", "微信图片", "mmexport", "img_")
COPY_RE = re.compile(r"^(?P<body>.+?)(?:\s*\(\d+\)|\s*-\s*副本|\s*副本)(?P<ext>\.[^.]+)$")
SKIP = {"desktop.ini", "thumbs.db", "打印页.html"}


def is_shot(path: Path) -> bool:
    stem = path.stem.lower()
    return path.suffix.lower() in IMAGE and any(key in stem for key in SHOT_KEYS)


def copy_target(path: Path) -> str | None:
    match = COPY_RE.match(path.name)
    if not match:
        return None
    body = (match.group("body") or "").rstrip()
    ext = match.group("ext") or ""
    if not body:
        return None
    cleaned = body + ext
    return None if cleaned == path.name else cleaned


def human(n: int) -> str:
    size = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{int(size)} B" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{n} B"


def collect(folder: Path) -> dict[str, list[str]]:
    groups = {"交": [], "截图": [], "副本": [], "安装包": [], "看一眼": []}
    for path in sorted(folder.iterdir(), key=lambda item: item.name.lower()):
        if not path.is_file() or path.name.lower() in SKIP:
            continue
        size = human(path.stat().st_size)
        if path.suffix.lower() in INSTALLER:
            groups["安装包"].append(f"- {path.name}（{size}，一般不用交）")
            continue
        if is_shot(path):
            day = datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")
            groups["截图"].append(f"- {path.name}（{day}，{size}）")
            continue
        cleaned = copy_target(path)
        if cleaned:
            note = "已有同名，不要交两份" if (folder / cleaned).exists() else f"可改回 {cleaned}"
            groups["副本"].append(f"- {path.name}（{note}）")
            continue
        if path.suffix.lower() in DOC or path.suffix.lower() in IMAGE:
            groups["交"].append(f"- {path.name}（{size}）")
            continue
        groups["看一眼"].append(f"- {path.name}（{size}）")
    return groups


def render(folder: Path, groups: dict[str, list[str]]) -> str:
    lines = [f"# 待交材料", "", f"文件夹：`{folder}`", ""]
    order = [("可以直接交", "交"), ("截图，建议按日期另放", "截图"), ("副本，不要交两份", "副本"), ("安装包，不用交", "安装包"), ("看一眼再决定", "看一眼")]
    for title, key in order:
        items = groups[key]
        lines.append(f"## {title}")
        lines.append("")
        lines.extend(items or ["- 无"])
        lines.append("")
    lines.append("还没有移动或改名。要收纳的话，明确说一声再加 `--apply`。")
    return "\n".join(lines).rstrip() + "\n"


def unique(dest: Path) -> Path:
    if not dest.exists():
        return dest
    stamp = datetime.now().strftime("%H%M%S")
    return dest.with_name(f"{dest.stem}_{stamp}{dest.suffix}")


def apply(folder: Path) -> list[str]:
    notes = []
    inbox = folder / "截图"
    for path in list(folder.iterdir()):
        if not path.is_file() or path.parent.resolve() != folder.resolve():
            continue
        if is_shot(path):
            inbox.mkdir(exist_ok=True)
            day = datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")
            dest_dir = inbox / day
            dest_dir.mkdir(exist_ok=True)
            shutil.move(str(path), str(unique(dest_dir / path.name)))
            notes.append(f"截图收走：{path.name}")
            continue
        cleaned = copy_target(path)
        if cleaned and not (folder / cleaned).exists():
            path.rename(folder / cleaned)
            notes.append(f"改名：{path.name} -> {cleaned}")
        elif cleaned:
            notes.append(f"跳过：{path.name}，已有 {cleaned}")
    return notes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="把一个文件夹收成能交的清单。")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--apply", action="store_true", help="收截图并去掉不冲突的副本尾巴。不删除。")
    args = parser.parse_args(argv)
    folder = args.folder.expanduser().resolve()
    if not folder.is_dir():
        print(f"目录不存在：{folder}", file=sys.stderr)
        return 2
    if args.apply:
        notes = apply(folder)
        print("\n".join(notes) if notes else "没有需要收的截图，也没有能改的副本名。")
        print()
    groups = collect(folder)
    sys.stdout.reconfigure(encoding="utf-8")
    print(render(folder, groups), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
