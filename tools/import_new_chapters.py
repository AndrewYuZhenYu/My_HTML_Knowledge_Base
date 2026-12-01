#!/usr/bin/env python3
"""Import the four December chapter archives through the validated ZIP reader."""
from __future__ import annotations

import json
import argparse
from pathlib import Path

from import_archive_zips import DEFAULT_ARCHIVES, ROOT, prepare
from archive_native import NATIVE


SELECTION = [
    ('面向对象 CPP', 'GPT09C++_模板与类属机制_知识笔记.zip', 'cpp-oop', '09 模板与类属机制.md'),
    ('面向对象 CPP', 'GPT10_C++库与模块开发基础.zip', 'cpp-oop', '10 库与模块开发基础.md'),
    ('面向对象 CPP', 'GPT11_泛型算法与标准容器_完整知识笔记.zip', 'cpp-oop', '11 泛型算法与标准容器.md'),
    ('大学物理', 'GPT17波动光学.zip', 'physics', '17 波动光学.md'),
]

READING_GUIDES = {
    '09 模板与类属机制.md': '> [!tip] 阅读路线\n> 先分清模板、实例与对象，再追踪函数模板的推导和重载选择；类模板部分以链栈、集合与矩阵的资源管理为主线。\n\n',
    '10 库与模块开发基础.md': '> [!tip] 阅读路线\n> 从声明、定义与链接建立多文件工程模型，再看异常传播和 RAII；后半章把这些机制放回面向对象设计流程。\n\n',
    '11 泛型算法与标准容器.md': '> [!tip] 阅读路线\n> 先掌握半开区间与迭代器，再比较容器的访问和失效规则；算法部分留意前置条件、返回迭代器以及 remove–erase 的两步操作。\n\n',
    '17 波动光学.md': '> [!tip] 阅读路线\n> 用光程差连接干涉与衍射：先看双缝、薄膜和等厚干涉，再看单缝包络与光栅主极大。每道题先明确相位突变、几何近似与观察面。\n\n',
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('archive_dir', nargs='?', type=Path, default=DEFAULT_ARCHIVES)
    args = parser.parse_args()
    report = []
    for archive, course, filename, content, target_dir, used, digest in prepare(
        args.archive_dir, SELECTION, prefer_svg=True, caption_from_context=True
    ):
        # Place the reading guide after the first title without altering the source text.
        title, rest = content.split('\n', 1)
        content = title + '\n\n' + READING_GUIDES[filename] + rest.lstrip('\n')
        target_dir.mkdir(parents=True, exist_ok=True)
        for name, data in used.items():
            (target_dir / name).write_bytes(data)
        dest = ROOT / 'sources' / course / filename
        dest.write_text(content, encoding='utf-8')
        report.append({
            'archive': str(archive.relative_to(args.archive_dir)),
            'source': str(dest.relative_to(ROOT)),
            'sha256': digest,
            'referenced_images': len(used),
            'native_diagrams': len(NATIVE[f'{course}/{filename}']),
        })
        print(f'{dest.relative_to(ROOT)}: {len(used)} referenced images')
    (ROOT / 'docs' / 'new-chapters-import-report.json').write_text(
        json.dumps({'selected': report}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
    )


if __name__ == '__main__':
    main()
