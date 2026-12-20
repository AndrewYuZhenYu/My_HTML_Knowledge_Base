#!/usr/bin/env python3
"""Offline, deterministic WOFF2 generation and verification.

pip install -r requirements-fonts.txt
python tools/fetch_font_sources.py       # explicit network step, pinned source lock
python tools/build_fonts.py              # offline; site-optimized CJK core + ASCII-first Mono
python tools/build_fonts.py --from-existing  # offline repack from existing WOFF2 shards
python tools/build_fonts.py --check      # verify output checksums, cmap and metadata

Only Noto Sans SC (HKB Sans) and Maple Mono NL CN (HKB Mono, non-CJK) are self-hosted.
Code comments in CJK fall back to HKB Sans so code blocks never trigger multi-MB CJK mono downloads.
English prose uses the reader's Times New Roman -> Times -> Georgia -> serif system stack.
"""
from io import BytesIO
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / 'assets/fonts'
CACHE = ROOT / '.build-deps/font-sources'
LOCK = ROOT / 'tools/font_sources.json'

# Non-CJK buckets that carry HVAR width variations in Noto Sans SC; kept as tiny on-demand shards.
SANS_HVAR_BUCKETS = {0x000, 0x001, 0x010, 0x011, 0x013}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def format_unicode_range(cmap_points):
    pts = sorted(cmap_points)
    ranges = []
    start = end = pts[0]
    for char in pts[1:]:
        if char == end + 1:
            end = char
        else:
            ranges.append(f'U+{start:X}-{end:X}' if end != start else f'U+{start:X}')
            start = end = char
    ranges.append(f'U+{start:X}-{end:X}' if end != start else f'U+{start:X}')
    return ','.join(ranges)


def collect_site_codepoints():
    """Collect every character used across reader HTML, UI scripts, config, and templates."""
    cps = set(range(0x20, 0x7F))
    # Common CJK punctuation & symbols used in prose/UI even if not yet on a page.
    cps.update(ord(c) for c in '，。、；：？！“”‘’（）【】《》〈〉「」『』—…·～￥％＋－×÷＝≠≤≥±∞√∫∑∏∂∇≈≡∈∉⊂⊃⊆⊇∪∩∅∀∃→←↔⇒⇔°′″℃‰①②③④⑤⑥⑦⑧⑨⑩')
    # Probe strings from browser typography tests.
    cps.update(ord(c) for c in '中文阅读中文注释标题')

    html_files = [ROOT / 'index.html', *sorted((ROOT / 'subjects').rglob('*.html'))]
    for path in html_files:
        if not path.is_file():
            continue
        text = path.read_text(encoding='utf-8', errors='ignore')
        clean = re.sub(r'<(script|style|svg)[^>]*>.*?</\1>', '', text, flags=re.S)
        clean = re.sub(r'<[^>]+>', '', clean)
        cps.update(ord(c) for c in clean)

    extra_files = [
        ROOT / 'config/courses.json',
        ROOT / 'tools/shell.html',
        *sorted((ROOT / 'templates').glob('*.html')),
        *sorted((ROOT / 'assets').glob('*.js')),
    ]
    for path in extra_files:
        if not path.is_file() or path.name == 'search-data.js':
            continue
        text = path.read_text(encoding='utf-8', errors='ignore')
        cps.update(ord(c) for c in text)

    return cps


def verify():
    manifest = json.loads((FONTS / 'manifest.json').read_text(encoding='utf-8'))
    for entry in manifest['files']:
        path = FONTS / entry['path']
        data = path.read_bytes()
        assert len(data) == entry['bytes'] and digest(data) == entry['sha256'], path
        if path.suffix == '.woff2':
            assert data[:4] == b'wOF2', path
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
                assert all(cp in cmap for cp in range(0x20, 0x7F)), path
                assert len({font['hmtx'][cmap[cp]][0] for cp in range(0x20, 0x7F)}) == 1, path
            assert digest(','.join(map(str, sorted(font.getBestCmap()))).encode()) == entry['cmap_sha256'], path
    print(f"PASS: {len(manifest['files'])} font resources, hashes and available font metadata")
    return manifest


def rename(font, family, style):
    names = {
        1: family, 2: style, 3: family + '-' + style, 4: family + ' ' + style,
        6: family.replace(' ', '') + '-' + style.replace(' ', ''), 16: family, 17: style,
    }
    for record in font['name'].names:
        if record.nameID in names:
            record.string = names[record.nameID].encode(record.getEncoding(), errors='replace')


def is_cjk_codepoint(cp):
    return (
        0x3400 <= cp <= 0x4DBF
        or 0x4E00 <= cp <= 0x9FFF
        or 0xF900 <= cp <= 0xFAFF
        or 0x20000 <= cp <= 0x323AF
    )


def subset_ttf(source_path, chars, family, weight, style):
    from fontTools import subset
    from fontTools.ttLib import TTFont

    font = TTFont(source_path, recalcTimestamp=False)
    opts = subset.Options()
    opts.recalc_timestamp = False
    opts.canonical_order = True
    opts.drop_tables += ['meta']
    opts.name_IDs = ['*']
    opts.name_legacy = True
    opts.name_languages = ['*']
    sub = subset.Subsetter(options=opts)
    sub.populate(unicodes=sorted(chars))
    sub.subset(font)
    style_name = ('Medium' if family == 'HKB Mono' else 'Regular' if weight in ('400', '100 900') else 'Bold') + ('Italic' if style == 'italic' else '')
    rename(font, family, style_name)
    font.flavor = 'woff2'
    output = BytesIO()
    font.save(output)
    return output.getvalue(), sorted(font.getBestCmap())


def build_sans_core_from_existing(noto_shards, site_cps):
    """Merge site-used glyphs from HVAR-empty Noto Sans SC variable shards into one WOFF2."""
    from fontTools.ttLib import TTFont
    from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

    base = None
    glyph_order = ['.notdef']
    glyf_map = {}
    hmtx_map = {}
    vmtx_map = {}
    gvar_map = {}
    cmap_map = {}
    used_names = {'.notdef'}

    for shard in noto_shards:
        font = TTFont(shard)
        regs = len(font['HVAR'].table.VarStore.VarRegionList.Region) if 'HVAR' in font else 0
        if regs > 0:
            continue
        cmap = font.getBestCmap()
        hit = sorted(cp for cp in site_cps if cp in cmap)
        if not hit:
            continue
        if base is None:
            base = TTFont(shard)
            glyf_map['.notdef'] = base['glyf']['.notdef']
            hmtx_map['.notdef'] = base['hmtx']['.notdef']
            if 'vmtx' in base:
                vmtx_map['.notdef'] = base['vmtx']['.notdef']
            if '.notdef' in base['gvar'].variations:
                gvar_map['.notdef'] = base['gvar'].variations['.notdef']
        for cp in hit:
            old_g = cmap[cp]
            new_g = f'uni{cp:04X}' if cp <= 0xFFFF else f'u{cp:X}'
            if new_g in used_names:
                continue
            used_names.add(new_g)
            glyph_order.append(new_g)
            glyf_map[new_g] = font['glyf'][old_g]
            hmtx_map[new_g] = font['hmtx'][old_g]
            if 'vmtx' in font and old_g in font['vmtx'].metrics:
                vmtx_map[new_g] = font['vmtx'][old_g]
            if old_g in font['gvar'].variations:
                gvar_map[new_g] = font['gvar'].variations[old_g]
            cmap_map[cp] = new_g

    assert base is not None, 'No existing Noto Sans SC CJK shards found'
    for tbl in ['GSUB', 'GPOS', 'GDEF', 'BASE', 'HVAR']:
        if tbl in base:
            del base[tbl]
    base.setGlyphOrder(glyph_order)
    base['glyf'].glyphs = glyf_map
    base['glyf'].glyphOrder = glyph_order
    base['hmtx'].metrics = hmtx_map
    if 'vmtx' in base:
        base['vmtx'].metrics = vmtx_map
    base['gvar'].variations = gvar_map
    sub4 = CmapSubtable.newSubtable(4)
    sub4.platformID, sub4.platEncID, sub4.language = 3, 1, 0
    sub4.cmap = {cp: g for cp, g in cmap_map.items() if cp <= 0xFFFF}
    sub12 = CmapSubtable.newSubtable(12)
    sub12.platformID, sub12.platEncID, sub12.language = 3, 10, 0
    sub12.cmap = dict(cmap_map)
    base['cmap'].tables = [sub4, sub12]
    base['maxp'].numGlyphs = len(glyph_order)
    rename(base, 'HKB Sans', 'Regular')
    base.flavor = 'woff2'
    output = BytesIO()
    base.save(output)
    return output.getvalue(), sorted(cmap_map)


def emit_artifact(files, css, family, folder, label, weight, style, data, cmap, extra_families=()):
    sha = digest(data)
    path = f'{folder}/{weight.replace(" ", "-")}-{style}-{label}-{sha[:12]}.woff2'
    dest = FONTS / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    ur = format_unicode_range(cmap)
    for fam in (family, *extra_families):
        css.append(
            f'@font-face {{font-family:"{fam}";src:url("./{path}") format("woff2");'
            f'font-weight:{weight};font-style:{style};font-display:swap;'
            f'unicode-range:{ur};}}'
        )
    files.append({
        'path': path,
        'bytes': len(data),
        'sha256': sha,
        'family': family,
        'weight': int(weight.split()[0]),
        'style': style,
        'glyph_characters': len(cmap),
        'cmap_sha256': digest(','.join(map(str, cmap)).encode()),
    })


def generate(from_existing=False):
    from fontTools import __version__, merge
    from fontTools.ttLib import TTFont

    lock = json.loads(LOCK.read_text(encoding='utf-8'))
    previous_files = (
        json.loads((FONTS / 'manifest.json').read_text(encoding='utf-8'))['files']
        if (FONTS / 'manifest.json').is_file()
        else []
    )

    has_sources = all(
        (CACHE / item['file']).is_file() and digest((CACHE / item['file']).read_bytes()) == item['sha256']
        for item in lock['sources']
    )
    if not from_existing and not has_sources:
        sys.exit('Missing or mismatched pinned source in .build-deps/font-sources; run tools/fetch_font_sources.py or pass --from-existing')

    site_cps = collect_site_codepoints()
    FONTS.mkdir(parents=True, exist_ok=True)
    files = []
    css = ['/* Generated offline by tools/build_fonts.py; do not edit. */']

    if has_sources and not from_existing:
        # 1. HKB Sans from pinned NotoSansSC[wght].ttf
        noto_path = CACHE / 'noto.ttf'
        noto_orig = TTFont(noto_path, recalcTimestamp=False)
        noto_points = set(noto_orig.getBestCmap())
        hvar_groups = {}
        core_points = []
        for cp in sorted(noto_points):
            bucket = cp // 512
            if bucket in SANS_HVAR_BUCKETS:
                hvar_groups.setdefault(bucket, []).append(cp)
            elif cp in site_cps:
                core_points.append(cp)
        for bucket, chars in sorted(hvar_groups.items()):
            data, cmap = subset_ttf(noto_path, chars, 'HKB Sans', '100 900', 'normal')
            emit_artifact(files, css, 'HKB Sans', 'noto-sans-sc', f'{bucket:03x}', '100 900', 'normal', data, cmap)
        data, cmap = subset_ttf(noto_path, core_points, 'HKB Sans', '100 900', 'normal')
        emit_artifact(files, css, 'HKB Sans', 'noto-sans-sc', 'core', '100 900', 'normal', data, cmap, extra_families=('HKB Sans CJK',))
        print(f'HKB Sans 100 900 normal: {len(core_points)} core chars + {len(hvar_groups)} tiny Latin/symbol shards', flush=True)

        # 2. HKB Mono from pinned MapleMonoNL-CN-Medium.ttf (non-CJK only: ASCII + symbols)
        maple_path = CACHE / 'maple.ttf'
        maple_orig = TTFont(maple_path, recalcTimestamp=False)
        maple_points = sorted(cp for cp in maple_orig.getBestCmap() if not is_cjk_codepoint(cp))
        ascii_chars = [cp for cp in maple_points if cp // 512 == 0]
        symbol_chars = [cp for cp in maple_points if cp // 512 != 0]
        data, cmap = subset_ttf(maple_path, ascii_chars, 'HKB Mono', '500', 'normal')
        emit_artifact(files, css, 'HKB Mono', 'maple-mono-cn', 'ascii', '500', 'normal', data, cmap)
        data, cmap = subset_ttf(maple_path, symbol_chars, 'HKB Mono', '500', 'normal')
        emit_artifact(files, css, 'HKB Mono', 'maple-mono-cn', 'symbols', '500', 'normal', data, cmap)
        print(f'HKB Mono 500 normal: {len(ascii_chars)} ASCII/Latin + {len(symbol_chars)} symbol chars (2 shards)', flush=True)
    else:
        # Offline repack from existing verified WOFF2 shards
        noto_shards = sorted((FONTS / 'noto-sans-sc').glob('*.woff2'))
        maple_shards = sorted((FONTS / 'maple-mono-cn').glob('*.woff2'))
        assert noto_shards and maple_shards, 'No existing WOFF2 shards found to repack'

        # 1. HKB Sans: keep tiny HVAR non-CJK shards + merge all site-used CJK/symbol glyphs into 1 core shard
        kept_hvar = 0
        for shard in noto_shards:
            font = TTFont(shard)
            regs = len(font['HVAR'].table.VarStore.VarRegionList.Region) if 'HVAR' in font else 0
            if regs > 0:
                cmap = sorted(font.getBestCmap())
                bucket = cmap[0] // 512
                emit_artifact(files, css, 'HKB Sans', 'noto-sans-sc', f'{bucket:03x}', '100 900', 'normal', shard.read_bytes(), cmap)
                kept_hvar += 1
        core_data, core_cmap = build_sans_core_from_existing(noto_shards, site_cps)
        emit_artifact(files, css, 'HKB Sans', 'noto-sans-sc', 'core', '100 900', 'normal', core_data, core_cmap, extra_families=('HKB Sans CJK',))
        print(f'HKB Sans (repack): {len(core_cmap)} core chars + {kept_hvar} tiny Latin/symbol shards', flush=True)

        # 2. HKB Mono: keep ASCII shard + merge all other non-CJK shards into 1 symbols shard
        ascii_shard = None
        symbol_shards = []
        for shard in maple_shards:
            font = TTFont(shard)
            cmap = sorted(font.getBestCmap())
            if all(is_cjk_codepoint(cp) for cp in cmap):
                continue
            if 0x41 in cmap:
                ascii_shard = (shard, cmap)
            else:
                symbol_shards.append(str(shard))
        assert ascii_shard is not None, 'Missing Maple Mono ASCII shard'
        emit_artifact(files, css, 'HKB Mono', 'maple-mono-cn', 'ascii', '500', 'normal', ascii_shard[0].read_bytes(), ascii_shard[1])
        if symbol_shards:
            merged_sym = merge.Merger().merge(symbol_shards)
            rename(merged_sym, 'HKB Mono', 'Medium')
            merged_sym.flavor = 'woff2'
            buf = BytesIO()
            merged_sym.save(buf)
            emit_artifact(files, css, 'HKB Mono', 'maple-mono-cn', 'symbols', '500', 'normal', buf.getvalue(), sorted(merged_sym.getBestCmap()))
        print(f'HKB Mono (repack): ASCII ({len(ascii_shard[1])} chars) + {len(symbol_shards)} symbol shards merged', flush=True)

    css.extend([
        ':root:not([data-font-mode="system"]):not([data-font-mode="legacy"]) {',
        '  --font-body: "HKB Sans", var(--font-system-ui);',
        '  --font-ui: "HKB Sans", var(--font-system-ui);',
        '  --font-code: "HKB Mono", "HKB Sans CJK", var(--font-system-code);',
        '}',
    ])
    (FONTS / 'fonts.css').write_text('\n'.join(css) + '\n', encoding='utf-8', newline='\n')

    for item in lock['sources']:
        if item.get('license'):
            path = 'licenses/' + item['file']
            dest = FONTS / path
            dest.parent.mkdir(exist_ok=True)
            if has_sources and not from_existing:
                data = (CACHE / item['file']).read_bytes()
                dest.write_bytes(data)
            else:
                data = dest.read_bytes()
            files.append({'path': path, 'bytes': len(data), 'sha256': digest(data)})

    data = (FONTS / 'fonts.css').read_bytes()
    files.append({'path': 'fonts.css', 'bytes': len(data), 'sha256': digest(data)})
    manifest = {
        'schema': 1,
        'fonttools': __version__,
        'strategy': 'Site-optimized single CJK core WOFF2 + tiny Latin/symbol shards for HKB Sans; ASCII + non-CJK symbols for HKB Mono (CJK code comments fall back to HKB Sans)',
        'english': {'family': 'Times New Roman', 'source': 'system', 'fallbacks': ['Times', 'Georgia', 'serif'], 'self_hosted': False},
        'sources': lock['sources'],
        'files': files,
        'woff2_bytes': sum(f['bytes'] for f in files if f['path'].endswith('.woff2')),
    }
    (FONTS / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

    # Remove obsolete generated WOFF2 inside the verified font directory.
    keep = {f['path'] for f in files}
    for old in FONTS.rglob('*.woff2'):
        assert old.resolve().is_relative_to(FONTS.resolve())
        if old.relative_to(FONTS).as_posix() not in keep:
            old.unlink()
    for previous in previous_files:
        old = FONTS / previous['path']
        assert old.resolve().is_relative_to(FONTS.resolve())
        if previous['path'] not in keep and old.suffix == '.txt':
            old.unlink(missing_ok=True)
    verify()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--from-existing', action='store_true', help='Repack offline from existing verified WOFF2 shards')
    args = parser.parse_args()
    verify() if args.check else generate(from_existing=args.from_existing)
