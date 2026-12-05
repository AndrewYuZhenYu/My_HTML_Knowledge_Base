#!/usr/bin/env python3
"""Convert the archived C++ LaTeX handout to Markdown with TeX math."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEX = ROOT / 'sources/programming/_original/cpp-stl-reference.tex'
OUTPUT = ROOT / 'sources/programming/C++ STL 上机考试速查大全.md'
REPORT = ROOT / 'docs/programming-import-report.json'


def convert(tex_path: Path) -> tuple[str, dict[str, int]]:
    source = tex_path.read_text(encoding='utf-8')
    command = ['pandoc', '-f', 'latex', '-t', 'commonmark+tex_math_dollars+pipe_tables',
               '--wrap=none', str(tex_path)]
    markdown = subprocess.run(command, check=True, capture_output=True, text=True).stdout
    ast = json.loads(subprocess.run(['pandoc', '-f', 'latex', '-t', 'json', str(tex_path)],
                                    check=True, capture_output=True, text=True).stdout)

    def count(node: object, kind: str) -> int:
        if isinstance(node, dict):
            return int(node.get('t') == kind) + sum(count(value, kind) for value in node.values())
        if isinstance(node, list):
            return sum(count(value, kind) for value in node)
        return 0

    counts = {kind: count(ast['blocks'], kind) for kind in ('CodeBlock', 'Header', 'Table', 'Math')}
    if counts['CodeBlock'] != len(re.findall(r'^\\begin\{lstlisting\}', source, re.M)):
        raise ValueError('Pandoc did not preserve every LaTeX listing')
    if counts['Table'] != len(re.findall(r'^\\begin\{tabular\}', source, re.M)):
        raise ValueError('Pandoc did not preserve every LaTeX table')
    # The TeX file repeats its title before its outline. Keep one page title.
    title = '# C++ STL 上机考试速查大全\n'
    markdown = re.sub(r'\A' + re.escape(title) + r'\n' + re.escape(title), title,
                      markdown, count=1)
    markdown = markdown.replace('<!-- -->', '').rstrip() + '\n'
    # Pandoc escapes literal C++ brackets as \[...\], which this site's math
    # parser would mistake for display math. The source has no TeX \[ blocks.
    markdown = markdown.replace(r'\[', '[').replace(r'\]', ']')
    # The source uses display-math delimiters inside prose lines. Keep those
    # equations inline so Markdown does not create a block inside a paragraph.
    markdown = re.sub(r'\$\$(.+?)\$\$', r'$\1$', markdown)
    # Two source phrases use literal Markdown emphasis inside LaTeX text.
    markdown = markdown.replace(r'\*\*', '**')
    markdown = '\n'.join(line if line.strip() else '' for line in markdown.splitlines()) + '\n'
    if '\\begin{lstlisting}' in markdown or '\\section{' in markdown:
        raise ValueError('Unconverted LaTeX structures remain')
    return markdown, counts


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('tex', nargs='?', type=Path, default=DEFAULT_TEX)
    args = parser.parse_args()
    markdown, counts = convert(args.tex)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(markdown, encoding='utf-8')
    REPORT.write_text(json.dumps({
        'source': str(args.tex.relative_to(ROOT)) if args.tex.is_relative_to(ROOT) else str(args.tex),
        'markdown': str(OUTPUT.relative_to(ROOT)),
        'source_sha256': hashlib.sha256(args.tex.read_bytes()).hexdigest(),
        'pandoc_blocks': counts,
    }, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'{OUTPUT.relative_to(ROOT)}: {counts["Header"]} headings, '
          f'{counts["CodeBlock"]} code blocks, {counts["Table"]} tables, {counts["Math"]} formulas')


if __name__ == '__main__':
    main()
