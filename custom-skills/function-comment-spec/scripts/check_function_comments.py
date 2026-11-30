#!/usr/bin/env python3
"""启发式检查函数定义前是否有文档注释。

用途：配合 function-comment-spec 技能做交付前自检，列出「函数定义前没有文档注释」
的位置清单。仅作提示，是否存在有效注释仍需人工复核。

用法：
    python3 check_function_comments.py <文件或目录> [...]
    python3 check_function_comments.py src --strict       # 连单行函数一并报告
    python3 check_function_comments.py --staged           # 只查 git 暂存区文件

返回码：发现问题为 1，全部通过为 0。
"""

from __future__ import annotations

import argparse
import ast
import re
import subprocess
import sys
from pathlib import Path

SUPPORTED = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".py", ".java"}
SKIP_DIRS = {
    "node_modules", ".git", "dist", "build", "out", "coverage",
    "__pycache__", ".venv", "venv", "env", ".next", ".nuxt", "unpackage",
}

FUNC_RE = re.compile(
    r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s*\*?\s*"
    r"([A-Za-z_$][\w$]*)\s*(?:<[^>()]*>)?\s*\("
)
ASSIGN_RE = re.compile(
    r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*"
    r"(?::[^=]+)?=\s*(?:async\s*)?(?:function\s*)?(?:<[^>()]*>)?\s*\("
)
METHOD_RE = re.compile(
    r"^\s{2,}(?:(?:public|private|protected|static|async|readonly|override)\s+)*"
    r"([A-Za-z_$][\w$]*)\s*\([^;]*\)\s*(?::\s*[^{;]+)?\{\s*$"
)
NOT_METHOD = {
    "if", "for", "while", "switch", "catch", "with", "return", "function",
    "do", "else", "try", "typeof", "new", "delete", "void",
}

JAVA_METHOD_RE = re.compile(
    r"^\s*(?:(?:public|private|protected|static|final|abstract|synchronized|native|"
    r"default|strictfp)\s+)*"
    r"(?:<[^>]+>\s+)?"
    r"([\w$<>\[\],.?\s]+?)\s+([A-Za-z_$][\w$]*)\s*\([^;{}]*\)\s*"
    r"(?:throws\s+[\w$.,\s]+)?[{;]\s*$"
)
JAVA_CTOR_RE = re.compile(
    r"^\s*(?:public|private|protected)\s+([A-Z][\w$]*)\s*\([^;{}]*\)\s*"
    r"(?:throws\s+[\w$.,\s]+)?\{\s*$"
)
JAVA_NOT_DEF = {
    "return", "new", "throw", "if", "for", "while", "switch", "catch", "else",
    "do", "try", "assert", "case", "synchronized", "super", "this", "yield",
}


def iter_files(paths: list[str], staged: bool) -> list[Path]:
    if staged:
        try:
            out = subprocess.run(
                ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
                capture_output=True, text=True, check=True,
            ).stdout
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("无法读取 git 暂存区，改用当前目录扫描。", file=sys.stderr)
            out = ""
        files = [Path(p) for p in out.splitlines() if p.strip()]
        return [f for f in files if f.suffix in SUPPORTED and f.is_file()]

    result: list[Path] = []
    for raw in paths or ["."]:
        p = Path(raw)
        if p.is_file():
            if p.suffix in SUPPORTED:
                result.append(p)
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.suffix in SUPPORTED and f.is_file():
                    if not any(part in SKIP_DIRS for part in f.parts):
                        result.append(f)
    return result


def has_doc_comment(lines: list[str], idx: int) -> bool:
    """判断第 idx 行（0 基）之前紧邻的位置是否存在文档注释。"""
    j = idx - 1
    while j >= 0:
        text = lines[j].strip()
        # 空行与注解 / 装饰器（@Override、@GetMapping 等）不打断注释归属
        if not text or text.startswith("@"):
            j -= 1
            continue
        break
    if j < 0:
        return False
    text = lines[j].strip()
    if text.endswith("*/"):
        k = j
        while k >= 0:
            if "/**" in lines[k]:
                return True
            if "/*" in lines[k]:
                return False
            k -= 1
        return False
    return text.startswith("//")


def check_python(path: Path, strict: bool) -> list[tuple[int, str]]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError as exc:
        print(f"{path}:{exc.lineno}: 语法错误，跳过", file=sys.stderr)
        return []
    misses: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if ast.get_docstring(node):
            continue
        if not strict and len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
            continue
        misses.append((node.lineno, node.name))
    return misses


def check_java(path: Path, strict: bool) -> list[tuple[int, str]]:
    """按行扫描 Java 方法 / 构造方法定义，返回缺少 Javadoc 的 (行号, 方法名)。"""
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        print(f"{path}: 读取失败 {exc}", file=sys.stderr)
        return []

    misses: list[tuple[int, str]] = []
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith(("//", "*", "/*", "*/", "@")):
            continue
        first = stripped.split()[0].rstrip("(")
        if first in JAVA_NOT_DEF:
            continue

        name = None
        m = JAVA_METHOD_RE.match(line)
        if m:
            ret = m.group(1).strip()
            if ret and ret.split()[0] in JAVA_NOT_DEF:
                continue
            name = m.group(2)
        else:
            mc = JAVA_CTOR_RE.match(line)
            if mc:
                name = mc.group(1)
        if not name:
            continue
        if not has_doc_comment(lines, i):
            misses.append((i + 1, name))
    return misses


def check_script(path: Path, strict: bool) -> list[tuple[int, str]]:
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        print(f"{path}: 读取失败 {exc}", file=sys.stderr)
        return []

    misses: list[tuple[int, str]] = []
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith(("//", "*", "/*", "*/")):
            continue

        name = None
        ends_open = stripped.endswith("{") or stripped.endswith("=>")
        single_line = (
            "}" in stripped
            and stripped.count("{") <= stripped.count("}")
            and "=>" not in stripped.split("(", 1)[-1]
        )

        m = FUNC_RE.match(line)
        if m:
            name = m.group(1)
            if not ends_open:
                if strict and single_line:
                    misses.append((i + 1, name))
                continue
        else:
            m = ASSIGN_RE.match(line)
            if m and ("=>" in line or "function" in line):
                name = m.group(1)
                if "=>" in line and not ends_open:
                    continue  # 单表达式箭头函数，豁免
                if not ends_open:
                    continue
            else:
                m = METHOD_RE.match(line)
                if not m or m.group(1) in NOT_METHOD:
                    continue
                name = m.group(1)

        if not has_doc_comment(lines, i):
            misses.append((i + 1, name))
    return misses


def main() -> int:
    parser = argparse.ArgumentParser(description="检查函数定义是否有文档注释（启发式）")
    parser.add_argument("paths", nargs="*", help="文件或目录，默认当前目录")
    parser.add_argument("--strict", action="store_true", help="连单行函数一并报告")
    parser.add_argument("--staged", action="store_true", help="只检查 git 暂存区文件")
    args = parser.parse_args()

    files = iter_files(args.paths, args.staged)
    total = 0
    for f in files:
        if f.suffix == ".py":
            misses = check_python(f, args.strict)
        elif f.suffix == ".java":
            misses = check_java(f, args.strict)
        else:
            misses = check_script(f, args.strict)
        for lineno, name in misses:
            print(f"{f}:{lineno}  {name}")
        total += len(misses)

    if total:
        print(f"\n共 {total} 处函数定义缺少文档注释（{len(files)} 个文件被检查）。")
        return 1
    print(f"已检查 {len(files)} 个文件，未发现缺少文档注释的函数定义。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
