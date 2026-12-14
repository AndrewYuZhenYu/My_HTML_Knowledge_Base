#!/usr/bin/env python3
"""Offline, deterministic WOFF2 generation and verification.

pip install -r requirements-fonts.txt
python tools/fetch_font_sources.py       # explicit network step, pinned source lock
python tools/build_fonts.py              # offline; full official Unicode coverage
python tools/build_fonts.py --check      # verify output checksums, cmap and metadata

Only Noto Sans SC and Maple Mono NL CN are self-hosted. English prose uses
the reader's Times New Roman -> Times -> Georgia -> serif system stack.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / 'assets/fonts'
CACHE = ROOT / '.build-deps/font-sources'
LOCK = ROOT / 'tools/font_sources.json'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify():
    manifest = json.loads((FONTS / 'manifest.json').read_text(encoding='utf-8'))
    for entry in manifest['files']:
        path = FONTS / entry['path']; data = path.read_bytes()
        assert len(data) == entry['bytes'] and digest(data) == entry['sha256'], path
        if path.suffix == '.woff2':
            assert data[:4] == b'wOF2', path
            # Deep verification when optional tooling is installed.
            try:
                from fontTools.ttLib import TTFont
            except ImportError:
                continue
            font = TTFont(path)
            assert font.flavor == 'woff2' and font.getBestCmap(), path
            assert font['OS/2'].usWeightClass == entry['weight'] or 'fvar' in font, path
            if entry['family'] == 'HKB Sans':
                axis = next(a for a in font['fvar'].axes if a.axisTag == 'wght')
                assert (axis.minValue, axis.maxValue) == (100, 900), path
            if entry['family'] == 'HKB Mono' and 0x41 in font.getBestCmap():
                cmap = font.getBestCmap()
                assert all(cp in cmap for cp in range(0x20, 0x7f)), path
                assert len({font['hmtx'][cmap[cp]][0] for cp in range(0x20, 0x7f)}) == 1, path
            assert digest(','.join(map(str, sorted(font.getBestCmap()))).encode()) == entry['cmap_sha256'], path
    print(f"PASS: {len(manifest['files'])} font resources, hashes and available font metadata")
    return manifest


def rename(font, family, style):
    # Respect reserved font names on modified/subset fonts; keep all copyright/license names.
    names = {1: family, 2: style, 3: family + '-' + style, 4: family + ' ' + style,
             6: family.replace(' ', '') + '-' + style.replace(' ', ''), 16: family, 17: style}
    for record in font['name'].names:
        if record.nameID in names:
            record.string = names[record.nameID].encode(record.getEncoding(), errors='replace')


def generate():
    from fontTools import subset, __version__
    from fontTools.ttLib import TTFont
    lock = json.loads(LOCK.read_text(encoding='utf-8'))
    previous_files = json.loads((FONTS / 'manifest.json').read_text(encoding='utf-8'))['files'] if (FONTS / 'manifest.json').is_file() else []
    for item in lock['sources']:
        path = CACHE / item['file']
        if not path.is_file() or digest(path.read_bytes()) != item['sha256']:
            sys.exit('Missing or mismatched pinned source: ' + str(path) + '; run tools/fetch_font_sources.py')
    FONTS.mkdir(parents=True, exist_ok=True)
    files = []; css = ['/* Generated offline by tools/build_fonts.py; do not edit. */']
    for family, filename, weight, style in [
        ('HKB Sans', 'noto.ttf', '100 900', 'normal'),
        ('HKB Mono', 'maple.ttf', '500', 'normal'),
    ]:
        original = TTFont(CACHE / filename, recalcTimestamp=False)
        points = sorted(original.getBestCmap())
        # Full Unicode coverage in fixed buckets, not a fragile current-document subset.
        groups = {}
        for point in points:
            groups.setdefault(point // 512, []).append(point)
        for bucket, chars in groups.items():
            font = TTFont(CACHE / filename, recalcTimestamp=False)
            opts = subset.Options(); opts.recalc_timestamp = False; opts.canonical_order = True
            opts.drop_tables += ['meta']
            opts.name_IDs = ['*']; opts.name_legacy = True; opts.name_languages = ['*']
            sub = subset.Subsetter(options=opts); sub.populate(unicodes=chars); sub.subset(font)
            rename(font, family, ('Medium' if family == 'HKB Mono' else 'Regular' if weight in ('400', '100 900') else 'Bold') + ('Italic' if style == 'italic' else ''))
            font.flavor = 'woff2'
            from io import BytesIO
            output = BytesIO(); font.save(output); data = output.getvalue(); sha = digest(data)
            folder = {'HKB Sans': 'noto-sans-sc', 'HKB Mono': 'maple-mono-cn'}[family]
            path = f'{folder}/{weight.replace(" ", "-")}-{style}-{bucket:03x}-{sha[:12]}.woff2'
            dest = FONTS / path; dest.parent.mkdir(parents=True, exist_ok=True); dest.write_bytes(data)
            cmap = sorted(font.getBestCmap())
            ranges = []; start = end = cmap[0]
            for char in cmap[1:]:
                if char == end + 1:
                    end = char
                else:
                    ranges.append(f'U+{start:X}-{end:X}' if end != start else f'U+{start:X}'); start = end = char
            ranges.append(f'U+{start:X}-{end:X}' if end != start else f'U+{start:X}')
            css.append(f'@font-face {{font-family:"{family}";src:url("./{path}") format("woff2");font-weight:{weight};font-style:{style};font-display:swap;unicode-range:{",".join(ranges)};}}')
            files.append({'path': path, 'bytes': len(data), 'sha256': sha, 'family': family,
                          'weight': int(weight.split()[0]), 'style': style, 'glyph_characters': len(cmap),
                          'cmap_sha256': digest(','.join(map(str, cmap)).encode())})
        print(f'{family} {weight} {style}: {len(points)} characters, {len(groups)} shards', flush=True)
    css.extend([':root:not([data-font-mode="system"]):not([data-font-mode="legacy"]) {',
                '  --font-body: "HKB Sans", var(--font-system-ui);',
                '  --font-ui: "HKB Sans", var(--font-system-ui);',
                '  --font-code: "HKB Mono", var(--font-system-code);', '}'])
    (FONTS / 'fonts.css').write_text('\n'.join(css) + '\n', encoding='utf-8', newline='\n')
    for item in lock['sources']:
        if item.get('license'):
            path = 'licenses/' + item['file']; dest = FONTS / path; dest.parent.mkdir(exist_ok=True)
            data = (CACHE / item['file']).read_bytes(); dest.write_bytes(data)
            files.append({'path': path, 'bytes': len(data), 'sha256': digest(data)})
    data = (FONTS / 'fonts.css').read_bytes()
    files.append({'path': 'fonts.css', 'bytes': len(data), 'sha256': digest(data)})
    manifest = {'schema': 1, 'fonttools': __version__, 'strategy': 'Full source cmap; fixed 512-codepoint buckets, content-addressed WOFF2, reserved names replaced with HKB aliases',
                'english': {'family': 'Times New Roman', 'source': 'system', 'fallbacks': ['Times', 'Georgia', 'serif'], 'self_hosted': False},
                'sources': lock['sources'], 'files': files,
                'woff2_bytes': sum(f['bytes'] for f in files if f['path'].endswith('.woff2'))}
    (FONTS / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    # Remove only obsolete generated WOFF2 inside the verified font directory.
    keep = {f['path'] for f in files}
    for old in FONTS.rglob('*.woff2'):
        assert old.resolve().is_relative_to(FONTS.resolve())
        if old.relative_to(FONTS).as_posix() not in keep:
            old.unlink()
    # Retire licenses for removed generated families as well as their WOFF2.
    for previous in previous_files:
        old = FONTS / previous['path']
        assert old.resolve().is_relative_to(FONTS.resolve())
        if previous['path'] not in keep and old.suffix == '.txt':
            old.unlink(missing_ok=True)
    verify()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    verify() if args.check else generate()
