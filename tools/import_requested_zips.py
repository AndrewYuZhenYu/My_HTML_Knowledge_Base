#!/usr/bin/env python3
"""Import the nine user-selected archives into their course folders.

Only Markdown and images referenced by those notes are admitted. ZIP contents
are data, never build instructions. Re-running produces the same paths.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path, PurePosixPath

from import_archive_zips import DEFAULT_ARCHIVES, ROOT, prepare


SELECTION = [
    ('.', '微积分最新友好知识体系.zip', 'calculus', '高等数学_微积分总笔记.md'),
    ('.', '线性代数知识体系（友好）.zip', 'linear-algebra', '线性代数与高等代数总笔记.md'),
    ('.', '概率论知识体系.zip', 'probability', '概率论与数理统计总笔记.md'),
    ('数据结构', 'GPT10数据结构.zip', 'data-structures', '10 内部排序与外部排序.md'),
    ('离散数学', 'GPT12离散数学.zip', 'discrete-math', '12 序偶与笛卡尔积、二元关系.md'),
    ('离散数学', 'GPT13离散数学.zip', 'discrete-math', '13 二元关系的运算与性质.md'),
    ('离散数学', 'GPT14离散数学.zip', 'discrete-math', '14 关系的运算.md'),
    ('大学物理', 'GPT18偏振.zip', 'physics', '18 光的偏振.md'),
]
HANDBOOK_ARCHIVE = '计算机命令与快捷键手册.zip'


def selected_source_keys() -> set[str]:
    return {f'{course}/{filename}' for _, _, course, filename in SELECTION} | {
        f'computer-handbook/{filename}' for filename in (
            '01 Git与GitHub操作手册.md',
            '02 Windows CMD与系统命令手册.md',
            '03 macOS终端与zsh命令手册.md',
            '04 macOS系统与应用快捷键手册.md',
            '05 iPadOS外接键盘与效率手册.md',
            '06 Microsoft365跨平台快捷键手册.md',
            '07 编程命名规范与项目命名手册.md',
        )
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('archive_dir', nargs='?', type=Path, default=DEFAULT_ARCHIVES)
    args = parser.parse_args()
    prepared = prepare(args.archive_dir, SELECTION, prefer_svg=True, caption_from_context=True)
    with zipfile.ZipFile(args.archive_dir / HANDBOOK_ARCHIVE) as bundle:
        entries = [i for i in bundle.infolist() if not i.is_dir()]
        if any(PurePosixPath(i.filename).is_absolute() or '..' in PurePosixPath(i.filename).parts
               or ((i.external_attr >> 16) & 0o170000) == 0o120000 for i in entries):
            raise ValueError('Unsafe handbook ZIP member')
        if sum(i.file_size for i in entries) > 120_000_000:
            raise ValueError('Oversized handbook archive')
        if any(not i.filename.endswith('.md') or '/' in i.filename for i in entries):
            raise ValueError('Unexpected handbook ZIP content')
        if {i.filename for i in entries} != {key.split('/', 1)[1] for key in selected_source_keys() if key.startswith('computer-handbook/')}:
            raise ValueError('Handbook chapter list changed')
        handbooks = [(i.filename, bundle.read(i)) for i in entries]
    report = []
    for archive, course, filename, content, target_dir, used, digest in prepared:
        target_dir.mkdir(parents=True, exist_ok=True)
        for name, data in used.items():
            (target_dir / name).write_bytes(data)
        dest = ROOT / 'sources' / course / filename
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding='utf-8')
        report.append({'archive': str(archive.relative_to(args.archive_dir)), 'source': str(dest.relative_to(ROOT)),
                       'sha256': digest, 'referenced_images': len(used)})
        print(f'{dest.relative_to(ROOT)}: {len(used)} images')
    for filename, data in handbooks:
        dest = ROOT / 'sources' / 'computer-handbook' / filename
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        report.append({'archive': HANDBOOK_ARCHIVE, 'source': str(dest.relative_to(ROOT)),
                       'sha256': hashlib.sha256(data).hexdigest(), 'referenced_images': 0})
        print(f'{dest.relative_to(ROOT)}: handbook chapter')
    (ROOT / 'docs' / 'requested-import-report.json').write_text(
        json.dumps({'selected': report}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
