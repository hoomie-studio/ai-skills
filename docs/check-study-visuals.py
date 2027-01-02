#!/usr/bin/env python3
"""Quick visual QA: python3 check-study-visuals.py docs/index.html

Checks learning-note navigation entries rule-43 onward. Mark each figure
data-visual-kind="source", "evidence", "workflow", or "concept" (mockup; not evidence). Mark reference-only
sections data-workflow="none"; for technical notes use "required".
Optional --remote checks published image URLs in addition to local files.
"""
from argparse import ArgumentParser
from html.parser import HTMLParser
from pathlib import Path
from re import compile, I, S
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen

NAV = compile(r'<strong\b[^>]*>\s*學習心得\s*</strong>\s*<ul\b[^>]*>(.*?)</ul>', I | S)
RULE_ID = compile(r'rule-(\d+)$')
FLOW = compile(r'workflow|工作流|流程|實作步驟|執行步驟|操作步驟', I)
KINDS = {'source', 'evidence', 'workflow', 'concept'}


class Notes(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sections = {}
        self.current = None
        self.section_depth = 0
        self.figure = None
        self.caption = False
        self.heading = None

    def handle_starttag(self, tag, pairs):
        a = dict(pairs)
        if tag == 'section':
            if self.current is not None:
                self.section_depth += 1
            elif a.get('id'):
                key = a['id']
                self.current = {'id': key, 'attrs': a, 'figures': [], 'headings': [], 'loose': []}
                self.sections[key] = self.current
                self.section_depth = 1
        if self.current is None:
            return
        if tag == 'figure':
            self.figure = {'kind': a.get('data-visual-kind', ''), 'imgs': [], 'caption': '', 'attrs': a}
            self.current['figures'].append(self.figure)
        elif tag == 'img':
            if self.figure is not None:
                self.figure['imgs'].append(a)
            else:
                self.current['loose'].append(a)
        elif tag == 'figcaption' and self.figure is not None:
            self.caption = True
        elif tag in ('h2', 'h3', 'h4', 'th'):
            self.heading = ''

    def handle_data(self, data):
        if self.caption and self.figure is not None:
            self.figure['caption'] += data
        if self.heading is not None:
            self.heading += data

    def handle_endtag(self, tag):
        if self.current is None:
            return
        if tag == 'section':
            self.section_depth -= 1
            if self.section_depth == 0:
                self.current = None
                self.figure = None
                self.caption = False
                self.heading = None
        elif tag == 'figure':
            self.figure = None
            self.caption = False
        elif tag == 'figcaption':
            self.caption = False
        elif tag in ('h2', 'h3', 'h4', 'th') and self.heading is not None:
            self.current['headings'].append(self.heading.strip())
            self.heading = None


def check_file(src, site_root, remote):
    """Return None if local/remote resource exists; otherwise failure text."""
    parts = urlsplit(src)
    if not src or not parts.path or src.startswith('#'):
        return '缺少圖片 src'
    if parts.scheme in ('http', 'https') or parts.netloc:
        if not remote:
            return None  # external availability check is explicitly optional
        try:
            req = Request(src if parts.scheme else 'https:' + src,
                          headers={'User-Agent': 'Mozilla/5.0'})
            with urlopen(req, timeout=8) as r:
                if not r.read(1):
                    return '遠端圖片為空'
            return None
        except Exception as e:
            return '遠端圖片無法讀取：' + str(e)
    if parts.scheme:
        return '不支援的圖片來源：' + parts.scheme
    file = site_root / unquote(parts.path.lstrip('/'))
    try:
        if not file.is_file() or file.stat().st_size == 0:
            return '本地圖片不存在或為空'
    except OSError as e:
        return str(e)
    return None


def check_note(note, site_root, remote=False):
    ident = note['id']
    errors = []
    kinds = set()
    if note['loose']:
        errors.append('有圖片未放入具標題的 figure')
    mode = note['attrs'].get('data-workflow', '')
    if mode not in ('', 'none', 'required'):
        errors.append('data-workflow 應為 none 或 required')
    needs_flow = mode == 'required' or (mode != 'none' and any(FLOW.search(h) for h in note['headings']))
    for index, fig in enumerate(note['figures'], 1):
        prefix = f'圖 {index}'
        kind = fig['kind']
        if kind not in KINDS:
            errors.append(f'{prefix} 未標示有效 data-visual-kind')
        if not fig['caption'].strip():
            errors.append(f'{prefix} 缺少 figcaption')
        if not fig['imgs']:
            errors.append(f'{prefix} 缺少 img')
        valid = False
        for img in fig['imgs']:
            if not (img.get('alt') or '').strip():
                errors.append(f'{prefix} 缺少 alt')
            src = (img.get('src') or '').strip()
            failure = check_file(src, site_root, remote)
            if failure:
                errors.append(f'{prefix} {failure}: {src}')
            else:
                valid = True
        if valid and kind in KINDS:
            kinds.add(kind)
    if not kinds.intersection({'source', 'evidence'}):
        errors.append('缺少來源截圖或實際驗證結果（source/evidence）')
    if needs_flow and 'workflow' not in kinds:
        errors.append('缺少技術流程圖（workflow）')
    # Newly published learning notes must use the confirmed style, not merely have an image.
    # This is a lightweight procedural gate; the art/wording review still needs an actual visual read.
    number = RULE_ID.fullmatch(ident)
    if number and int(number.group(1)) >= 54:
        if note['attrs'].get('data-editorial-reviewed') != 'yes':
            errors.append('尚未完成 rule-19 內文人工視讀：data-editorial-reviewed="yes"')
        if needs_flow:
            for fig in (f for f in note['figures'] if f['kind'] == 'workflow'):
                a = fig['attrs']
                style = a.get('data-visual-style')
                if style not in ('generated-illustration', 'original-source', 'engineering-exception'):
                    errors.append('流程圖缺少視覺類型；預設沿用 rule-24 生成圖解')
                if a.get('data-style-reviewed') != 'yes':
                    errors.append('尚未實際查看流程圖及核對母版')
                if style == 'generated-illustration':
                    if a.get('data-style-reference') != 'study-21,study-28':
                        errors.append('生成圖解須使用已核定 study-21、study-28 母版')
                    for im in fig['imgs']:
                        if Path(urlsplit(im.get('src', '')).path).suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp'):
                            errors.append('生成圖解應為實際生圖的點陣圖，禁止以 SVG 文字方框替代')
                elif style in ('original-source', 'engineering-exception'):
                    if not a.get('data-style-reason', '').strip():
                        errors.append('原始技術圖或工程例外需註明原因')

    if mode == 'none' and 'workflow' in kinds:
        errors.append('標示 data-workflow="none" 卻包含流程圖')
    return [f'{ident}: {error}' for error in errors]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('html', type=Path, nargs='?', default=Path('docs/index.html'))
    cli.add_argument('--min-rule', type=int, default=43)
    cli.add_argument('--section', action='append', help='只檢查指定 section id；可重複')
    cli.add_argument('--remote', action='store_true', help='額外檢查外部 HTTP(S) 圖片；預設跳過網路')
    args = cli.parse_args()
    html = args.html.read_text(encoding='utf-8')
    parser = Notes()
    parser.feed(html)
    ids = args.section
    if ids is None:
        nav = NAV.search(html)
        if not nav:
            cli.error('找不到學習心得選單')
        ids = [item for item in dict.fromkeys(compile(r'data-section=["\'](rule-\d+)["\']').findall(nav.group(1)))
               if int(RULE_ID.fullmatch(item).group(1)) >= args.min_rule]
    if not ids:
        cli.error('沒有待檢查的學習心得')
    errors = []
    for ident in ids:
        note = parser.sections.get(ident)
        if note is None:
            errors.append(f'{ident}: 選單對應的 section 不存在')
        else:
            errors.extend(check_note(note, args.html.parent, args.remote))
    if errors:
        print('\n'.join('FAIL ' + error for error in errors))
        print(f'未通過：{len(errors)} 項缺失')
        return 1
    print(f'PASS {len(ids)} 篇：來源／實證圖、流程圖、圖說、alt、圖片與新篇樣式／內文驗收標記均通過')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
