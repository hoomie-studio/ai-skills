#!/usr/bin/env python3
"""Quick visual QA: python3 check-study-visuals.py docs/index.html

Checks rule-43 onward for source/evidence and scans every article's workflow figures for reviewed style, including older entries. Mark each figure
data-visual-kind="source", "evidence", "workflow", or "concept" (mockup; not evidence). Mark reference-only
sections data-workflow="none"; for technical notes use "required".
Optional --remote checks published image URLs in addition to local files.
"""
from argparse import ArgumentParser
from html.parser import HTMLParser
from pathlib import Path
from hashlib import sha1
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
    # Editorial review applies to new notes. Workflow art has a separate global gate.
    number = RULE_ID.fullmatch(ident)
    if number and int(number.group(1)) >= 54 and note['attrs'].get('data-editorial-reviewed') != 'yes':
        errors.append('尚未完成 rule-19 內文人工視讀：data-editorial-reviewed="yes"')

    if mode == 'none' and 'workflow' in kinds:
        errors.append('標示 data-workflow="none" 卻包含流程圖')
    return [f'{ident}: {error}' for error in errors]


def check_workflow_styles(note, site_root, remote=False):
    """Check every explicit workflow, including older figures outside the learning-notes menu."""
    ident = note['id']
    errors = []
    for fig in note['figures']:
        # Filename recognition catches accidentally unmarked legacy workflow files.
        if fig['kind'] != 'workflow' and not any(
                compile(r'(?:^|[-/])workflow(?:[-.]|$)', I).search(urlsplit(im.get('src', '')).path)
                for im in fig['imgs']):
            continue
        a = fig['attrs']
        style = a.get('data-visual-style')
        if style not in ('generated-illustration', 'original-source', 'engineering-exception', 'legacy-illustration'):
            errors.append(f'{ident}: 流程圖未按核定圖解母版驗收')
            continue
        if a.get('data-style-reviewed') != 'yes':
            errors.append(f'{ident}: 尚未實際看圖核對母版')
        if style == 'generated-illustration':
            if a.get('data-style-reference') != 'study-21,study-28':
                errors.append(f'{ident}: 生成圖解需以 study-21、study-28 已核定母版為準')
            if len(fig['imgs']) != 1:
                errors.append(f'{ident}: 一個流程圖 figure 僅能包含一張已審閱圖解')
            for im in fig['imgs']:
                if Path(urlsplit(im.get('src', '')).path).suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp'):
                    errors.append(f'{ident}: 生成圖解不得以 SVG 或程式文字框替代')
        elif not a.get('data-style-reason', '').strip():
            errors.append(f'{ident}: 原始引用、工程或歷史圖解例外須說明原因')
        if style == 'legacy-illustration' and not (
           ident == 'rule-13' and len(fig['imgs']) == 1 and
           fig['imgs'][0].get('src') == 'assets/grounding-dino-yolo-workflow.png' and
           a.get('data-style-blob') == '76512a7e9a747ee2d6094be31f98e57c6dc1e695'):
            errors.append(f'{ident}: 早期合格圖解例外僅限已驗收的固定舊圖，不得新增')
        for im in fig['imgs']:
            src = im.get('src', '')
            failure = check_file(src, site_root, remote)
            if failure:
                errors.append(f'{ident}: {failure}: {src}')
            if style in ('generated-illustration', 'legacy-illustration'):
                blob = a.get('data-style-blob', '')
                if not compile(r'^[a-f0-9]{40}$').fullmatch(blob):
                    errors.append(f'{ident}: 缺少已目視驗收影像的固定 Git blob SHA')
                parts = urlsplit(src)
                if not parts.scheme and not parts.netloc and parts.path:
                    path = site_root / unquote(parts.path.lstrip('/'))
                    if path.is_file():
                        data = path.read_bytes()
                        got = sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
                        if got != blob:
                            errors.append(f'{ident}: 圖片內容已變動，需重新開圖驗收，不可沿用舊標記')
                else:
                    errors.append(f'{ident}: 生成圖解應存為可檢核的本地圖片')
    return errors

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
    # Global style scan cannot be skipped just because an old article is outside the current navigation group.
    style_ids = args.section if args.section else list(parser.sections)
    for ident in style_ids:
        note = parser.sections.get(ident)
        if note is not None:
            errors.extend(check_workflow_styles(note, args.html.parent, args.remote))
    if errors:
        print('\n'.join('FAIL ' + error for error in errors))
        print(f'未通過：{len(errors)} 項缺失')
        return 1
    print(f'PASS {len(ids)} 篇：來源／實證圖、流程圖、圖說、alt、圖片、每篇流程圖樣式與已核定圖檔雜湊、新篇內文驗收標記均通過')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
