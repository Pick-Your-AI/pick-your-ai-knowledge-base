# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools", "brotli"]
# ///
"""Build the PDF, Word and web page downloads for the guides in this repository.

Each guide's README.md is the only file to edit. This script turns it into
Pick-Your-AI-<Name>.html, .pdf and .docx in the same folder, and keeps the
README's "Download:" line pointing at them.

Usage, from the repository root:

    uv run scripts/build_guides.py                  # every guide in GUIDES
    uv run scripts/build_guides.py ces-2027-workflow   # one or more guides

Needs:
- pandoc 3.8 or later
- Node.js with npx (downloads @mermaid-js/mermaid-cli on first use)
- Chromium or Google Chrome (set CHROME=/path/to/chrome if it isn't found)
- a checkout of Pick-Your-AI/pick-your-ai-brand-kit. Pass --kit PATH, set
  PYA_BRAND_KIT, or clone it next to this repository.

Mermaid diagrams become light and dark PNGs. Screenshots written as
<picture> elements with images/<name>.png and images/<name>-dark.png are
embedded as they are.
"""
import argparse
import base64
import html
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = Path(__file__).resolve().parent / 'guides'
BLOB = 'https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/blob/main/'
MERMAID_CLI = '@mermaid-js/mermaid-cli@11'

# Folder -> file name after "Pick-Your-AI-". Best practices is built separately.
GUIDES = {
    'discord-team-access-flow': 'Discord-Team-Access-Flow',
    'discord-reporting-structure': 'Discord-Reporting-Structure',
    'outreach-workflows': 'Outreach-Workflows',
    'ces-2027-workflow': 'CES-2027-Workflow',
}

# Diagram colours, from the brand kit's light and dark tokens.
THEMES = {
    'l': dict(bg='#ffffff', n='#eaf0ef', b='#0e846a', t='#12302e', l='#6c8784'),
    'd': dict(bg='#101927', n='#1a2939', b='#28b899', t='#eaf2f3', l='#627784'),
}

FOOTER = 'Pick Your AI is a volunteer project that is being set up as a non-profit. <a href="https://pickyour.ai">pickyour.ai</a>'


def run(*args, **kw):
    return subprocess.run(args, check=True, **kw)


def data_uri(path, mime):
    return f'data:{mime};base64,' + base64.b64encode(path.read_bytes()).decode()


def png_size(path):
    return struct.unpack('>II', path.read_bytes()[16:24])


def find_chrome():
    for name in (os.environ.get('CHROME'), 'chromium', 'chromium-browser', 'google-chrome', 'google-chrome-stable'):
        if name and shutil.which(name):
            return shutil.which(name)
    sys.exit('Chromium or Google Chrome not found. Set CHROME=/path/to/chrome.')


def find_kit(arg):
    for cand in (arg, os.environ.get('PYA_BRAND_KIT'), ROOT.parent / 'pick-your-ai-brand-kit'):
        if cand and (Path(cand) / 'tokens' / 'tokens.css').is_file():
            return Path(cand)
    sys.exit('Brand kit not found. Pass --kit PATH or set PYA_BRAND_KIT.')


def install_font(kit, xdg):
    """Give Chromium a local DM Sans so Mermaid measures labels with the brand font."""
    fonts = xdg / 'fonts'
    fonts.mkdir(parents=True)
    font = TTFont(kit / 'fonts' / 'dm-sans-var.woff2')
    font.flavor = None
    font.save(fonts / 'DMSans.ttf')
    return font['name'].getDebugName(1)  # "DM Sans 9pt", the variable font's default instance


def reference_docx(tmp):
    """Pandoc's default Word template with the brand's text colours and Arial."""
    ref = run('pandoc', '--print-default-data-file', 'reference.docx', capture_output=True).stdout
    zi = zipfile.ZipFile(io.BytesIO(ref))
    out = tmp / 'reference.docx'
    zo = zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED)
    for item in zi.infolist():
        data = zi.read(item)
        if item.filename == 'word/styles.xml':
            x = data.decode()
            x = re.sub(r'<w:rFonts [^>]*/>', '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial" w:eastAsia="Arial"/>', x)

            def style(m):
                s = m[0]
                if re.search(r'w:styleId="(Title|Subtitle|Heading\d(Char)?|TitleChar)"', s):
                    s = s.replace('</w:rPr>', '<w:b/></w:rPr>') if '</w:rPr>' in s else s
                    s = re.sub(r'<w:color [^>]*/>', '<w:color w:val="12302E"/>', s)
                elif 'w:styleId="Hyperlink"' in s:
                    s = re.sub(r'<w:color [^>]*/>', '<w:color w:val="13775E"/>', s)
                else:
                    s = re.sub(r'<w:color [^>]*/>', '<w:color w:val="12302E"/>', s)
                if 'w:styleId="VerbatimChar"' in s:
                    s = s.replace('w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"', 'w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"')
                if re.search(r'w:styleId="(BodyText|FirstParagraph|Compact)"', s):
                    if '<w:pPr>' in s:
                        s = re.sub(r'<w:pPr>', '<w:pPr><w:keepLines/>', s)
                    else:
                        s = s.replace('<w:qFormat />', '<w:qFormat /><w:pPr><w:keepLines/></w:pPr>').replace('<w:qFormat/>', '<w:qFormat/><w:pPr><w:keepLines/></w:pPr>')
                s = re.sub(r'(<w:rPr>)(.*?)<w:b/></w:rPr>',
                           lambda q: '<w:rPr>' + re.sub(r'(<w:rFonts[^>]*/>)?(.*)', r'\1<w:b/>\2', q[2], flags=re.S) + '</w:rPr>'
                           if '<w:rFonts' in q[2] else '<w:rPr><w:b/>' + q[2] + '</w:rPr>', s, flags=re.S)
                return s

            x = re.sub(r'<w:style .*?</w:style>', style, x, flags=re.S)
            data = x.encode()
        zo.writestr(item, data)
    zo.close()
    return out


def tidy_docx(path):
    """Stretch Word tables to the page width (Pandoc makes them as narrow as their text)."""
    zi = zipfile.ZipFile(io.BytesIO(path.read_bytes()))
    zo = zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED)
    for item in zi.infolist():
        data = zi.read(item)
        if item.filename == 'word/document.xml':
            x = data.decode()
            x = re.sub(r'<w:tblW [^>]*/>', '<w:tblW w:type="pct" w:w="5000"/>', x)

            def grid(m):
                n = m[0].count('<w:gridCol')
                return '<w:tblGrid>' + f'<w:gridCol w:w="{9360 // n}"/>' * n + '</w:tblGrid>'

            x = re.sub(r'<w:tblGrid>.*?</w:tblGrid>', grid, x, flags=re.S)
            x = re.sub(r'<w:tcW [^>]*/>', '', x)
            # Pandoc records each image's source path; keep only the file name.
            x = re.sub(r'(<pic:cNvPr descr=")[^"]*/([^"/]*")', r'\1\2', x)
            data = x.encode()
        zo.writestr(item, data)
    zo.close()


def css_string(s):
    """Escape text for a double-quoted CSS string."""
    return re.sub(r'[\\"\n\r<>]', lambda m: f'\\{ord(m[0]):x} ', s)


def absolute_link(slug, target):
    """Relative links don't work in a downloaded file, so point them at GitHub."""
    if re.match(r'[a-z][a-z0-9+.-]*:|#', target):
        return target
    parts = []
    for p in (slug + '/' + target).split('/'):
        if p == '..':
            if not parts:
                raise ValueError(f'{slug}: link {target!r} points outside the repository')
            parts.pop()
        elif p and p != '.':
            parts.append(p)
    return BLOB + '/'.join(parts)


class Builder:
    def __init__(self, kit, tmp):
        self.kit, self.tmp = kit, tmp
        self.chrome = find_chrome()
        self.xdg = tmp / 'xdg'
        self.font = install_font(kit, self.xdg)
        self.tokens = (kit / 'tokens' / 'tokens.css').read_text()
        self.fonts = re.sub(r'url\("([^"]+)"\)', lambda m: f'url("{data_uri(kit / "fonts" / m[1], "font/woff2")}")',
                            (kit / 'fonts' / 'fonts.css').read_text())
        self.base = (ASSETS / 'base.css').read_text()
        self.js = (ASSETS / 'page.js').read_text()
        self.favicon = data_uri(kit / 'logo' / 'favicon.svg', 'image/svg+xml')
        self.lockup_dark = data_uri(kit / 'logo' / 'lockup-horizontal-on-dark.svg', 'image/svg+xml')
        (tmp / 'pp.json').write_text(json.dumps({'executablePath': self.chrome, 'args': ['--no-sandbox']}))
        self.refdoc = reference_docx(tmp)
        # The Word logo is a PNG of the light lockup.
        light = data_uri(kit / 'logo' / 'lockup-horizontal-on-light.svg', 'image/svg+xml')
        (tmp / 'logo.html').write_text(f'<body style="margin:0;background:#fff"><img src="{light}" style="width:652px;height:144px;display:block">')
        self.logo = tmp / 'logo.png'
        self.shot('--hide-scrollbars', '--window-size=690,160', f'--screenshot={self.logo}', (tmp / 'logo.html').as_uri())

    def shot(self, *args):
        run(self.chrome, '--headless', '--disable-gpu', '--no-sandbox', *args, stderr=subprocess.DEVNULL)

    def mermaid(self, src, out, theme):
        c = THEMES[theme]
        cfg = out.with_suffix('.json')
        cfg.write_text(json.dumps({'theme': 'base', 'flowchart': {'nodeSpacing': 30, 'rankSpacing': 38, 'padding': 12},
                                   'themeVariables': {'fontFamily': f'"{self.font}", sans-serif', 'fontSize': '16px',
                                                      'background': c['bg'], 'primaryColor': c['n'], 'primaryTextColor': c['t'],
                                                      'primaryBorderColor': c['b'], 'lineColor': c['l'], 'textColor': c['t'],
                                                      'edgeLabelBackground': c['bg']}}))
        mmd = out.with_suffix('.mmd')
        mmd.write_text(src)
        run('npx', '-y', '-p', MERMAID_CLI, 'mmdc', '-i', str(mmd), '-o', str(out), '-c', str(cfg), '-b', c['bg'],
            '-s', '2', '-p', str(self.tmp / 'pp.json'), '-q', env={**os.environ, 'XDG_DATA_HOME': str(self.xdg)})

    def build(self, slug, name):
        N = 'Pick-Your-AI-' + name
        O = ROOT / slug
        T = self.tmp / slug
        T.mkdir()
        raw = (O / 'README.md').read_bytes()
        nl = '\r\n' if b'\r\n' in raw else '\n'
        md = raw.decode().replace('\r\n', '\n')
        md = re.sub(r'\n\nDownload: .*', '', md, count=1)
        title = re.match(r'# Pick Your AI — (.*)', md)[1]
        title_html = html.escape(title)
        download = f'Download: [PDF]({N}.pdf) · [Word]({N}.docx) · [web page]({N}.html) (download and open in a browser)'
        (O / 'README.md').write_bytes(md.replace('\n', f'\n\n{download}\n', 1).replace('\n', nl).encode())

        body = md.split('\n', 1)[1].strip()
        lead, body = body.split('\n\n', 1)
        body = re.sub(r'\]\(([^)\s]+)\)', lambda m: f']({absolute_link(slug, m[1])})', body)

        figs = {}

        def mer(m):
            key = f'diagram-{len(figs) + 1}'
            alt = re.search(r'%% alt: (.*)', m[1])
            figs[key] = alt[1] if alt else 'Diagram'
            for t in THEMES:
                self.mermaid(m[1], T / f'{key}-{t}.png', t)
            return f'\nFIG_{key}_END\n'

        body = re.sub(r'```mermaid\n(.*?)```', mer, body, flags=re.S)
        pics = {}

        def pic(m):
            pics[m[1]] = m[2]
            return f'SHOT_{m[1]}_END'

        body = re.sub(r'<picture>.*?<img src="images/([^"]+)\.png" alt="([^"]*)"></picture>', pic, body)
        (T / 'b.md').write_text(body)
        h = run('pandoc', '-f', 'gfm', '-t', 'html', '--wrap=none', '--syntax-highlighting=none', str(T / 'b.md'),
                capture_output=True, text=True).stdout
        h = re.sub(r'<colgroup>.*?</colgroup>', '', h, flags=re.S)
        if '](' in lead:
            lead_html = run('pandoc', '-f', 'gfm', '-t', 'html', input=lead, capture_output=True, text=True).stdout.strip()[3:-4]
        else:
            lead_html = html.escape(lead)

        def image(key, light):
            if key in figs:
                l, d, alt, scale = T / f'{key}-l.png', T / f'{key}-d.png', figs[key], 2
            else:
                l, d, alt, scale = O / f'images/{key}.png', O / f'images/{key}-dark.png', pics[key], 1
            w, ht = png_size(l)
            w //= scale
            ht //= scale
            cls = 'shot fig' if key in figs else 'shot'
            alt = html.escape(alt, True)
            out = f'<div class="{cls}" style="max-width:{w}px"><img class="l" src="{data_uri(l, "image/png")}" width="{w}" height="{ht}" alt="{alt}">'
            if not light:
                out += f'<img class="d" src="{data_uri(d, "image/png")}" width="{w}" height="{ht}" alt="{alt}">'
            return out + '</div>'

        parts = re.split(r'(?=<h2)', h)
        sections = ''.join(re.sub(r'<h2 id="([^"]+)">', r'<section id="\1"><h2>', p, count=1) + '</section>'
                           if p.startswith('<h2') else p for p in parts)
        css = self.base + ('\nmain a{overflow-wrap:anywhere}.fig{border:0;margin:18px 0 22px}.shot{margin:10px 0}'
                           'blockquote+p{margin-top:18px}table code{white-space:nowrap}.tbl{overflow-x:auto}'
                           'main>p:first-child,main>blockquote:first-child{margin-top:0}main>blockquote{margin:0 0 40px}pre code{background:none}')
        if slug.startswith('ces'):
            css += '\n@media(min-width:901px){#calendar table{font-size:14px}#calendar td:first-child{white-space:nowrap}}'

        def page(light):
            x = re.sub(r'<p>(?:FIG|SHOT)_([\w-]+?)_END</p>', lambda m: image(m[1], light), sections)
            x = x.replace('<table>', '<div class="tbl"><table>').replace('</table>', '</table></div>')
            button = '' if light else '<button id="theme" type="button">Dark mode</button>'
            nav = '' if light else '<nav aria-label="Sections"><ul></ul></nav>'
            js = '' if light else f'<script>{self.js}</script>'
            printed = ''
            if light:
                printed = ('<style>@page{size:Letter;margin:16mm 16mm 18mm;'
                           '@bottom-right{content:counter(page);font:10px sans-serif;color:#52716e}'
                           f'@bottom-left{{content:"Pick Your AI — {css_string(title)}";font:10px sans-serif;color:#52716e}}}}'
                           '*{print-color-adjust:exact;-webkit-print-color-adjust:exact}body{background:#ffffff;font-size:13px}'
                           '.wrap{padding:0;max-width:none}header{padding:26px 28px 30px;border-radius:12px}header .wrap{padding:0}'
                           'header h1{margin-top:28px;font-size:38px}.lead{font-size:16px}.cols{display:block;padding:24px 0}main{max-width:none}'
                           'h2{font-size:24px}h3{font-size:17px}h2,h3,thead,h2+p{break-after:avoid}section+section{margin-top:30px}'
                           'tr,blockquote,pre,.shot,li{break-inside:avoid}.fig img{max-height:120mm;width:auto;max-width:100%;margin:auto}'
                           '.shot:not(.fig){width:62%}p,.tbl{break-inside:avoid}section>p:has(+.fig),li>p:has(+.shot){break-after:avoid}'
                           'ol>li:has(+li>.shot){break-after:avoid}h3+blockquote{break-before:avoid}'
                           '.fig{max-width:none!important}table{font-size:12px}.tbl{overflow:visible}footer{break-inside:avoid}</style>')
            theme = ' data-theme="light"' if light else ''
            return f'''<!DOCTYPE html>
<html lang="en"{theme}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pick Your AI — {title_html}</title>
<link rel="icon" href="{self.favicon}" type="image/svg+xml">
<style>{self.tokens}</style><style>{self.fonts}</style><style>{css}</style>{printed}</head><body>
<header data-theme="dark"><div class="wrap"><div class="bar"><img src="{self.lockup_dark}" alt="Pick Your AI" width="163" height="36">{button}</div>
<h1>{title_html}</h1><p class="lead">{lead_html}</p></div></header>
<div class="wrap cols">{nav}<main>{x}</main></div>
<footer><div class="wrap">{FOOTER}</div></footer>
{js}</body></html>
'''

        (O / f'{N}.html').write_text(page(False))
        (T / 'p.html').write_text(page(True))
        self.shot('--no-pdf-header-footer', '--virtual-time-budget=8000', f'--print-to-pdf={O / N}.pdf', (T / 'p.html').as_uri())

        def word_image(m):
            key = m[1]
            p, alt = (T / f'{key}-l.png', figs[key]) if key in figs else (O / f'images/{key}.png', pics[key])
            w, ht = png_size(p)
            inches = min((4.6, 6.0)[key not in figs], w / (192 if key in figs else 130), 6.0 * w / ht)
            return f'<p><img src="{p}" alt="{html.escape(alt, True)}" width="{inches:.2f}in"></p>'

        dx = re.sub(r'<p>(?:FIG|SHOT)_([\w-]+?)_END</p>', word_image, h)
        (T / 'd.html').write_text(f'<html><head></head><body><p><img src="{self.logo}" alt="Pick Your AI" width="2in"></p>'
                                  f'<h1>{title_html}</h1><p>{lead_html}</p>{dx}<p>{FOOTER}</p></body></html>')
        run('pandoc', '-f', 'html', '-t', 'docx', '--syntax-highlighting=none', f'--reference-doc={self.refdoc}',
            '--metadata', f'pagetitle=Pick Your AI — {title}', '-o', f'{O / N}.docx', str(T / 'd.html'))
        tidy_docx(O / f'{N}.docx')
        print(f'{slug}: {N}.html, .pdf, .docx ({len(figs)} diagrams, {len(pics)} screenshots)')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('guides', nargs='*', help='guide folders to build (default: all)')
    ap.add_argument('--kit', help='path to a pick-your-ai-brand-kit checkout')
    a = ap.parse_args()
    unknown = [g for g in a.guides if g not in GUIDES]
    if unknown:
        sys.exit(f'Unknown guide: {", ".join(unknown)}. Known: {", ".join(GUIDES)}')
    for tool in ('pandoc', 'npx'):
        if not shutil.which(tool):
            sys.exit(f'{tool} not found.')
    kit = find_kit(a.kit)
    with tempfile.TemporaryDirectory() as tmp:
        b = Builder(kit, Path(tmp))
        for slug in a.guides or GUIDES:
            b.build(slug, GUIDES[slug])


if __name__ == '__main__':
    main()
