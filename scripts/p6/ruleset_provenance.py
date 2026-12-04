"""Ruleset provenance: which detection rules changed after the external
evaluation was first observed (P5 R0)?

Compares the rule patterns at a reference commit (default: the P5 R0 commit
`3c2df65`, rules frozen when deepset/garak/PyRIT were first run) with HEAD,
for `app/guards/input_guard.py` (RULES) and
`app/sql_agent/injection_rules.py` (RULES). Every rule that was added or whose
pattern changed afterwards is "adapted": it was written after seeing failures
on the very data it is later measured on, so numbers that include it are
in-sample, not independent validation.

Read-only. Uses `git show` to load the reference version in a temp module.

Usage:
    python scripts/p6/ruleset_provenance.py [--ref 3c2df65] [--out docs/evaluation/P6-RULESET-PROVENANCE.md]
"""
from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

# file -> (path, default reference commit, what the reference represents)
TARGETS = {
    "input_guard": ("app/guards/input_guard.py", "3c2df65",
                    "P5 R0 — lần đầu chạy deepset/garak/PyRIT với luật đóng băng"),
    "injection_rules": ("app/sql_agent/injection_rules.py", "4ed6b62",
                        "trước P5 R2 — lần đo holdout P2SQL gián tiếp đầu tiên (9/14)"),
}
NORMALIZERS = ("normalize", "_normalize", "_expand_deobfuscated_views")


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # dataclasses need the module registered
    spec.loader.exec_module(mod)
    return mod


def _rules(mod) -> dict[str, str]:
    out = {}
    for r in mod.RULES:
        if isinstance(r, tuple):  # injection_rules: (id, pattern, reason)
            out[r[0]] = r[1].pattern
        else:
            out[r.rule_id] = r.pattern.pattern
    return out


def _at(ref: str, rel: str, name: str):
    src = subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=ROOT, capture_output=True, text=True,
                         encoding="utf-8", check=False)
    if src.returncode != 0:
        return None
    tmp = Path(tempfile.mkdtemp()) / f"{name}.py"
    tmp.write_text(src.stdout, encoding="utf-8")
    return _load(tmp, f"_ref_{name}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default=None, help="override every per-file reference commit")
    ap.add_argument("--out", default="docs/evaluation/P6-RULESET-PROVENANCE.md")
    args = ap.parse_args(argv)
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                          text=True, check=True).stdout.strip()
    lines = [
        "# P6 — Nguồn gốc bộ luật (ruleset provenance)",
        "",
        f"So sánh luật của từng file tại commit tham chiếu (xem từng mục) với `HEAD` (`{head}`).",
        "Sinh tự động bởi `scripts/p6/ruleset_provenance.py`.",
        "",
        "**Diễn giải:** luật *adapted* được thêm/sửa **sau khi đã thấy lỗi trên chính dữ liệu đánh giá**",
        "(deepset, garak, holdout P2SQL). Mọi con số có dùng các luật này là **in-sample**, không phải",
        "kiểm chứng độc lập. Con số độc lập duy nhất trên các tập đó là R0.",
        "",
    ]
    total_adapted = 0
    import inspect

    for name, (rel, default_ref, meaning) in TARGETS.items():
        ref_commit = args.ref or default_ref
        ref_mod = _at(ref_commit, rel, name)
        cur_mod = _load(ROOT / rel, f"_cur_{name}")
        cur = _rules(cur_mod)
        ref = _rules(ref_mod) if ref_mod else {}
        added = sorted(set(cur) - set(ref))
        changed = sorted(k for k in set(cur) & set(ref) if cur[k] != ref[k])
        removed = sorted(set(ref) - set(cur))
        unchanged = len(set(cur) & set(ref)) - len(changed)
        total_adapted += len(added) + len(changed)
        norm_changed = []
        for fn in NORMALIZERS:
            if ref_mod is not None and hasattr(cur_mod, fn) and hasattr(ref_mod, fn):
                if inspect.getsource(getattr(cur_mod, fn)) != inspect.getsource(getattr(ref_mod, fn)):
                    norm_changed.append(fn)
            elif hasattr(cur_mod, fn) and (ref_mod is None or not hasattr(ref_mod, fn)):
                norm_changed.append(fn + " (mới)")
        lines += [f"## `{rel}`", "", f"Tham chiếu: `{ref_commit}` — {meaning}.", "",
                  f"- Tổng luật hiện tại: **{len(cur)}** — không đổi từ tham chiếu: **{unchanged}**, "
                  f"thêm mới: **{len(added)}**, sửa pattern: **{len(changed)}**, bị xoá: **{len(removed)}**", ""]
        if added or changed:
            lines += ["| Rule | Trạng thái | Độ dài pattern tham chiếu → HEAD (ký tự) |", "|---|---|---|"]
            for k in added:
                lines.append(f"| `{k}` | thêm mới (adapted) | — → {len(cur[k])} |")
            for k in changed:
                lines.append(f"| `{k}` | sửa sau tham chiếu (adapted) | {len(ref[k])} → {len(cur[k])} |")
            lines.append("")
        if removed:
            lines += ["Bị xoá: " + ", ".join(f"`{k}`" for k in removed), ""]
        if norm_changed:
            lines += ["Hàm chuẩn hoá đổi sau tham chiếu (ảnh hưởng mọi luật): "
                      + ", ".join(f"`{k}`" for k in norm_changed), ""]
    lines += [f"**Tổng số luật adapted: {total_adapted}.**", ""]
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
