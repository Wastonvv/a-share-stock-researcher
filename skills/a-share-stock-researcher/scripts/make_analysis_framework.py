#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, List, Tuple


def _skill_dir() -> Path:
    return Path(__file__).resolve().parent.parent


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _split_modules(doc: str) -> List[Tuple[str, str]]:
    """
    Split a markdown document into sections starting with '## '.
    Returns list of (title, body_including_header).
    """
    lines = doc.splitlines(keepends=True)
    sections: List[List[str]] = []
    current: List[str] = []
    for line in lines:
        if line.startswith("## "):
            if current:
                sections.append(current)
            current = [line]
        else:
            if not current:
                current = [line]
            else:
                current.append(line)
    if current:
        sections.append(current)

    out: List[Tuple[str, str]] = []
    for sec in sections:
        header = sec[0].strip()
        title = header[3:].strip() if header.startswith("## ") else header
        out.append((title, "".join(sec).lstrip("\n")))
    return out


def _parse_key(title: str) -> str | None:
    # Expect titles like: "[bank] 银行"
    t = title.strip()
    if t.startswith("[") and "]" in t:
        key = t[1 : t.index("]")]
        key = key.strip().lower()
        if key:
            return key
    return None


def _load_industry_modules(path: Path) -> Dict[str, Tuple[str, str]]:
    doc = _read_text(path)
    sections = _split_modules(doc)
    modules: Dict[str, Tuple[str, str]] = {}
    for title, body in sections:
        key = _parse_key(title)
        if not key:
            continue
        modules[key] = (title, body)
    return modules


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create a per-company analysis framework by combining base framework + selected industry modules."
    )
    parser.add_argument("--output", help="Output markdown path.")
    parser.add_argument(
        "--modules",
        default="",
        help="Comma-separated module keys, e.g. consumer,bank. Use --list-modules to see keys.",
    )
    parser.add_argument("--list-modules", action="store_true", help="List available module keys and exit.")
    args = parser.parse_args()

    skill_dir = _skill_dir()
    base_path = skill_dir / "references" / "financial-analysis-framework.md"
    modules_path = skill_dir / "references" / "industry-analysis-modules.md"

    industry_modules = _load_industry_modules(modules_path)

    if args.list_modules:
        for key in sorted(industry_modules.keys()):
            title, _ = industry_modules[key]
            print(f"{key}\t{title}")
        return 0

    if not args.output:
        raise SystemExit("--output is required unless --list-modules is set.")

    selected_keys = [k.strip().lower() for k in (args.modules or "").split(",") if k.strip()]

    pieces: List[str] = []
    pieces.append(_read_text(base_path).rstrip() + "\n")

    if selected_keys:
        pieces.append("\n---\n\n# Industry Modules（行业模块）\n\n")
        for key in selected_keys:
            if key not in industry_modules:
                raise SystemExit(f"Unknown module key: {key}. Use --list-modules to see available keys.")
            _, body = industry_modules[key]
            pieces.append(body.rstrip() + "\n\n")

    out_path = Path(args.output).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("".join(pieces), encoding="utf-8")
    print(str(out_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

