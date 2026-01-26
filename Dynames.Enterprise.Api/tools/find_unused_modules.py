#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/find_unused_modules.py
──────────────────────────────────────────────────────────────
简单扫描项目中“疑似未使用”的 Python 模块和文件。

规则很保守，只做两件事：
1. 列出没有被任何其它文件 import 的 .py 文件（排除入口文件、测试目录等常见特殊情况）
2. 列出没有被其它模块引用的顶层包 / 目录

注意：这只是“候选列表”，不能 100% 保证一定没用，下线前请人工确认。

用法：
    python tools/find_unused_modules.py
"""

from __future__ import annotations

import os
import ast
from pathlib import Path
from collections import defaultdict

PROJECT_ROOT = Path(__file__).resolve().parents[1]

IGNORE_DIRS = {
    ".git",
    ".idea",
    ".vscode",
    "__pycache__",
    "dist",
    "venv",
    ".venv",
    "test",
    "tests",
    "tools",
}

ENTRY_FILES = {
    "app_main.py",
    "main.py",
    "sync_ck_tags_to_pg.py",
}


def iter_py_files(root: Path):
    for path in root.rglob("*.py"):
        rel = path.relative_to(root)
        # 跳过忽略目录
        if any(part in IGNORE_DIRS for part in rel.parts):
            continue
        yield rel


def build_import_graph():
    """
    粗略构建 “谁 import 了谁” 的关系。
    只看顶层包名和相对导入，不做复杂解析。
    """
    imports_by_file: dict[Path, set[str]] = {}
    all_modules: set[str] = set()

    for rel_path in iter_py_files(PROJECT_ROOT):
        full_path = PROJECT_ROOT / rel_path
        module_name = ".".join(rel_path.with_suffix("").parts)
        all_modules.add(module_name)

        try:
            src = full_path.read_text(encoding="utf-8")
        except Exception:
            continue

        try:
            tree = ast.parse(src, filename=str(rel_path))
        except SyntaxError:
            continue

        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    imported.add(top)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    top = node.module.split(".")[0]
                    imported.add(top)

        imports_by_file[rel_path] = imported

    # 反向索引：某个 top-level 包 / 模块被哪些文件 import
    referenced_top: dict[str, set[Path]] = defaultdict(set)
    for rel, imported in imports_by_file.items():
        for name in imported:
            referenced_top[name].add(rel)

    return imports_by_file, referenced_top, all_modules


def main():
    imports_by_file, referenced_top, all_modules = build_import_graph()

    # 1) 统计每个顶层目录是否被引用
    top_dirs = set()
    for rel in iter_py_files(PROJECT_ROOT):
        if len(rel.parts) > 1:
            top_dirs.add(rel.parts[0])

    print("====== 可能未被引用的顶层包 / 目录（按名称）======")
    for d in sorted(top_dirs):
        if d in IGNORE_DIRS:
            continue
        # 如果没有任何文件 import 这个名字，就标记出来
        if d not in referenced_top:
            print(f"  - {d}/ （未发现被其它模块 import）")

    print("\n====== 可能未被其它模块依赖的 .py 文件（候选）======")
    for rel in sorted(iter_py_files(PROJECT_ROOT)):
        if rel.name in ENTRY_FILES:
            continue

        module_top = rel.parts[0]
        # 如果这个顶层包名从未被人 import，整个包都可能是孤立的
        if module_top not in referenced_top:
            print(f"  - {rel}")

    print(
        "\n⚠️ 以上结果只是“疑似未使用”的候选列表，"
        "删除前请结合实际部署 / 定时任务 / 手工脚本等使用场景做人工确认。"
    )


if __name__ == "__main__":
    main()


