#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
영문판(/en/) · 검색엔진 태그 빌드 스크립트
- 한국어 사이트 폴더(index.html, about.html, guides/*.html)와 calc-guides/en/*.md 를 읽어
  1) en/index.html · en/about.html · en/guides/*.html 을 만들고
  2) 한·영 페이지에 canonical · hreflang · og 태그와 AdSense · 방문 분석 스크립트를 넣고
  3) 한·영 privacy.html · contact.html 을 만들고(본문은 site_pages.py)
  4) sitemap.xml · robots.txt · 404.html · 파비콘을 다시 쓴다.
- CSS는 한국어 페이지의 <style>을 그대로 가져와 서식·폰트가 항상 같다.
- 여러 번 실행해도 결과가 같다(이미 넣은 태그는 바꿔 넣는다).

실행: python3 poc-site/_build/build_en.py            → poc-site/ 에 반영
      python3 poc-site/_build/build_en.py --site .   → 저장소 루트(배포본)에 바로 반영
"""
import argparse
import html
import json
import os
import re
import shutil

import site_pages
from site_config import SITE_BASE, SITE_UPDATED, ADSENSE_SCRIPT, STATS_SCRIPT, PRIVACY_EMAIL

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC_KO = os.path.join(ROOT, 'calc-guides')
SRC_EN = os.path.join(ROOT, 'calc-guides', 'en')

# 국제적으로 통용되는 주제만 영문으로 낸다. 화면 번호는 이 순서대로 1부터 매긴다.
EN_GUIDES = [
    '01-pallet-loading-guide', '02-container-cbm-reefer', '03-air-cw-vs-sea-lcl',
    '04-incoterms-2020-cost', '09-wood-pallet-ispm15', '11-lcl-vs-fcl-switch',
    '15-ucp600-letter-of-credit', '16-incoterms-cisg-rules',
    '17-marine-insurance-general-average', '18-carriage-conventions-liability',
]
EN_NO = {g[:2]: f'{i:02d}' for i, g in enumerate(EN_GUIDES, 1)}
EN_CAT = {
    '01': 'loading', '02': 'loading', '09': 'loading', '11': 'loading', '03': 'freight',
    '04': 'cost', '15': 'law', '16': 'law', '17': 'law', '18': 'law',
}
CAT_LABEL = {'all': 'All', 'loading': 'Loading', 'freight': 'Freight', 'cost': 'Cost', 'law': 'Trade rules'}
EN_RELATED = {
    '01': ['02', '11', '09'], '02': ['01', '11', '03'], '03': ['11', '02', '04'],
    '04': ['16', '03', '17'], '09': ['01', '02', '11'], '11': ['02', '03', '01'],
    '15': ['16', '17', '04'], '16': ['04', '15', '17'], '17': ['16', '18', '15'],
    '18': ['17', '03', '15'],
}
EN_TAB_GUIDES = {
    'pallet': ['01', '02', '09'], 'container': ['01', '02', '11'], 'lcl': ['02', '03', '11', '17', '18'],
    'vgm': ['02', '11'], 'freight': ['09'], 'surcharge': ['04', '11'], 'fta': ['04', '16'], 'customs': ['04', '16'], 'truck': ['01', '02'],
    'cost': ['04', '16', '17'], 'export': ['04', '15', '16', '17'],
}
# 영문판은 안전운임 탭이 없어 번호가 건너뛰므로 탭 이름만 쓴다
TAB_LABEL = {
    'pallet': 'Pallet', 'container': 'Container', 'lcl': 'AIR vs LCL', 'vgm': 'VGM',
    'surcharge': 'D&D', 'fta': 'Origin', 'customs': 'Korea Check', 'truck': 'Truck', 'cost': 'Import Cost', 'export': 'Export Price',
}

SITE_NAME = 'Logistics & Customs Calculator'
CALC_TITLE = 'Landed Cost & CBM Calculator: Container Loading, Air vs LCL'
CALC_DESC = ('Free calculator for pallet and container loading (CBM), air vs sea LCL freight, VGM, Incoterms export '
             'price and Korea import landed cost with duty and VAT.')
HUB_TITLE = 'Freight, Incoterms and Container Loading Guides'
HUB_DESC = ('Short practical guides on container CBM, pallet loading, chargeable weight, LCL vs FCL, Incoterms 2020, '
            'ISPM 15, UCP 600, cargo insurance and carrier liability.')
ABOUT_TITLE = f'About the {SITE_NAME}'
# 구글 검색에 보이는 한국어 첫 화면의 제목·설명·사이트 이름(상광 요청 2026-12-30, 2027-01-02). 화면 제목(app.title)과 따로 관리한다
KO_SITE_NAME = 'YEONILOGI'
KO_CALC_TITLE = '물류, 관세 실무 계산기'
KO_CALC_DESC = ('팔렛트(파렛트)와 컨테이너 CBM 계산, 수입원가(관세/부가세), 수출원가, 안전운임을 회원가입 없이 무료로 계산하는 '
                '물류, 관세 실무 계산기입니다. HS코드 FTA 세율, 세관장확인, 화물차 적재, VGM, D&D, 항공/LCL 운임 비교와 '
                'PDF/엑셀 저장까지 한 화면에서 가능합니다.')
# 본문 없이 안내만 있는 페이지에는 광고 스크립트를 넣지 않는다.
NO_AD_PAGES = ('privacy.html', 'contact.html')
ABOUT_DESC = 'What the free logistics and customs calculator does, which data it uses, and its disclaimer and privacy policy.'

GUIDES = {}


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def sub_once(text, old, new):
    """원본 화면 구조가 바뀌면 조용히 넘어가지 않고 바로 멈춘다."""
    assert text.count(old) == 1, f'{text.count(old)}곳 일치(1곳이어야 함): {old[:80]}'
    return text.replace(old, new)


# ---------------------------------------------------------------- 주소 · 검색엔진 태그
def page_url(rel):
    return f'{SITE_BASE}/' + (rel[:-len('index.html')] if rel in ('index.html', 'en/index.html') else rel)


def counterpart(rel):
    """짝이 되는 반대 언어 페이지. 없으면 None."""
    other = rel[3:] if rel.startswith('en/') else 'en/' + rel
    slug = os.path.basename(rel)[:-5]
    if '/' in rel.replace('en/', '', 1) and slug != 'index' and slug not in EN_GUIDES:
        return None
    return other


def head_block(rel, title=None, desc=None, og_type='website'):
    out = [f'<link rel="canonical" href="{page_url(rel)}">']
    other = counterpart(rel)
    if other:
        ko, en = (other, rel) if rel.startswith('en/') else (rel, other)
        out += [f'<link rel="alternate" hreflang="ko" href="{page_url(ko)}">',
                f'<link rel="alternate" hreflang="en" href="{page_url(en)}">',
                f'<link rel="alternate" hreflang="x-default" href="{page_url(en)}">']
    if rel.startswith('en/'):
        t, d = html.escape(title, quote=True), html.escape(desc, quote=True)
        out += [f'<meta name="description" content="{d}">',
                f'<meta property="og:type" content="{og_type}">',
                f'<meta property="og:site_name" content="{html.escape(SITE_NAME)}">',
                '<meta property="og:locale" content="en_US">',
                f'<meta property="og:title" content="{t}">',
                f'<meta property="og:description" content="{d}">',
                f'<meta property="og:url" content="{page_url(rel)}">',
                f'<meta property="og:image" content="{SITE_BASE}/en/og-cover.jpg">',
                '<meta property="og:image:width" content="1200">',
                '<meta property="og:image:height" content="630">',
                '<meta name="twitter:card" content="summary_large_image">']
    else:
        if rel == 'index.html':
            t, d = html.escape(KO_CALC_TITLE, quote=True), html.escape(KO_CALC_DESC, quote=True)
            out += [f'<meta name="description" content="{d}">',
                    f'<meta property="og:site_name" content="{KO_SITE_NAME}">',
                    f'<meta property="og:title" content="{t}">',
                    f'<meta property="og:description" content="{d}">',
                    website_jsonld()]
        out.append(f'<meta property="og:image" content="{SITE_BASE}/og-cover.svg">')
    return '<!-- seo:start -->\n' + '\n'.join(out) + '\n<!-- seo:end -->\n'


def website_jsonld():
    """구글 검색의 사이트 이름. 구글은 도메인 첫 화면(/)의 WebSite 데이터만 읽으므로 한국어 첫 화면에만 넣는다."""
    data = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': KO_SITE_NAME,
            'alternateName': KO_CALC_TITLE, 'url': f'{SITE_BASE}/'}
    return '<script type="application/ld+json">\n' + json.dumps(data, ensure_ascii=False, indent=2) + '\n</script>'


FAVICON_PNG_SIZES = (48, 96)
FAVICON_FILES = ('favicon.svg', 'favicon.ico') + tuple(f'favicon-{n}x{n}.png' for n in FAVICON_PNG_SIZES)


def favicon_links(prefix):
    return (f'<link rel="icon" href="{prefix}favicon.ico" sizes="32x32">\n'
            f'<link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">\n')


ADSENSE_RE = re.compile(
    r'<script async src="https://pagead2\.googlesyndication\.com/pagead/js/adsbygoogle\.js\?client=ca-pub-\d+"\n'
    r'\s+crossorigin="anonymous"></script>\n?')


STATS_RE = re.compile(r'<script async src="https://gc\.zgo\.at/count\.js"[^>]*></script>\n')


def set_head(page, rel, **kw):
    head, rest = page.split('</head>', 1)
    head = re.sub(r'<!-- seo:start -->.*?<!-- seo:end -->\n', '', head, flags=re.S)
    head = re.sub(r'<link rel="canonical"[^>]*>\n|<meta property="og:image"[^>]*>\n', '', head)
    # AdSense 스크립트는 이미 있으면 지우고 <head> 끝에 한 번만 다시 넣는다
    head = STATS_RE.sub('', ADSENSE_RE.sub('', head))
    head = re.sub(r'<link rel="icon"[^>]*>\n', '', head)
    icon = favicon_links('../' * rel.count('/'))
    if rel == 'index.html':  # 구글은 첫 화면의 파비콘을 쓴다(SVG는 지원 형식이 아니어서 PNG를 함께 둔다)
        icon += ''.join(f'<link rel="icon" type="image/png" sizes="{n}x{n}" href="/favicon-{n}x{n}.png">\n' for n in FAVICON_PNG_SIZES)
    ads = '' if os.path.basename(rel) in NO_AD_PAGES else ADSENSE_SCRIPT + '\n'
    return head + icon + head_block(rel, **kw) + ads + STATS_SCRIPT + '\n</head>' + rest


# ---------------------------------------------------------------- 계산기 언어별 주소
def lang_scripts(page_lang):
    """주소가 언어를 정한다: / 는 한국어, /en/ 는 영어. 언어 버튼과 예전 ?lang= 주소는 짝 페이지로 옮긴다."""
    other = 'en' if page_lang == 'ko' else 'ko'
    target = './en/index.html' if page_lang == 'ko' else '../index.html'
    first = f'''<script id="lang_route">
/* 주소가 언어를 정한다. 예전 ?lang= 주소는 짝 페이지로 보낸다 */
(function () {{
  var q = new URLSearchParams(location.search);
  if (q.get('lang') === '{other}') {{
    q.delete('lang');
    var s = q.toString();
    location.replace('{target}' + (s ? '?' + s : ''));
  }}
  try {{ sessionStorage.setItem('lc_lang_v1', '{page_lang}'); }} catch (e) {{}}
}})();
</script>
'''
    # 계산기가 실행되면서 화면 제목(app.title)으로 덮어쓰지 않게 검색용 제목을 지킨다
    title_js = f'''
  var pageTitle = {html_js(CALC_TITLE if page_lang == 'en' else KO_CALC_TITLE)};
  var applyLang = applyLanguage;
  applyLanguage = function (recalc) {{ applyLang(recalc); document.title = pageTitle; }};
  document.title = pageTitle;'''
    last = f'''<script id="lang_switch">
/* 언어 버튼: 입력값을 저장하고 보던 탭 그대로 짝 페이지로 이동한다 */
(function () {{{title_js}
  if (currentLang !== '{page_lang}') {{
    currentLang = '{page_lang}';
    syncUnitInputs(isImp());
    applyLanguage(true);
  }}
  setLang = function (lang) {{
    if (lang !== '{other}') return;
    saveInputs();
    location.href = '{target}?tab=' + encodeURIComponent(getActiveTabName());
  }};
}})();
</script>
'''
    return first, last + tab_stats_script(page_lang)


def tab_stats_script(page_lang):
    """다른 탭을 누를 때마다 방문 분석 도구에 탭 이름만 보낸다. 계산기 입력값은 보내지 않는다."""
    label = '탭' if page_lang == 'ko' else 'EN tab'
    return f'''<script id="tab_stats">
/* 탭 사용 기록: 누른 탭의 이름만 보낸다(입력값은 보내지 않는다). 이미 열린 탭은 세지 않는다 */
document.addEventListener('click', function (e) {{
  var b = e.target.closest('.tab-btn');
  if (!b || b.classList.contains('active') || !window.goatcounter || !goatcounter.count) return;
  goatcounter.count({{ path: 'tab-{page_lang}-' + b.dataset.tab, title: '{label}: ' + b.textContent.trim(), event: true, no_session: true }});
}}, true);
</script>
'''


def html_js(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('</', '<\\/') + '"'


def add_lang_scripts(page, page_lang):
    page = re.sub(r'<script id="(?:lang_route|lang_switch|tab_stats)">.*?</script>\n', '', page, flags=re.S)
    first, last = lang_scripts(page_lang)
    page = sub_once(page, '<meta charset="UTF-8">\n', '<meta charset="UTF-8">\n' + first)
    i = page.rindex('</body>')
    return page[:i] + last + page[i:]


# ---------------------------------------------------------------- 계산기 영문 정적 화면
def js_unescape(s):
    return re.sub(r'\\(.)', lambda m: {'n': '\n', 't': '\t'}.get(m.group(1), m.group(1)), s)


def load_i18n(src):
    """계산기 안의 I18N.ko / I18N.en 사전을 읽는다(한 줄에 키 하나)."""
    start = src.index('  ko: {', src.index('I18N = {'))
    mid = src.index('\n  en: {', start)
    end = src.index('\n};', mid)
    pat = re.compile(r'''^\s*(['"])([\w.]+)\1:\s*(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"),?\s*$''', re.M)

    def parse(block):
        return {m.group(2): js_unescape(m.group(3) if m.group(3) is not None else m.group(4))
                for m in pat.finditer(block)}
    return parse(src[start:mid]), parse(src[mid:end])


def translate_static(body, ko, en):
    """스크립트 실행 전에도 영문이 보이도록 정적 화면을 미리 번역한다(실행 중 번역과 같은 규칙)."""
    for k, v in ko.items():
        if '<' in v and en.get(k):
            body = re.sub(r'(data-i18n-html="' + re.escape(k) + r'"[^>]*>)' + re.escape(v),
                          lambda m, k=k: m.group(1) + en[k], body)
    text = {}
    for k, v in ko.items():
        if v and '{' not in v and '<' not in v and en.get(k):
            text.setdefault(v.strip(), en[k])

    def esc(s):
        return html.escape(s, quote=False)

    def keyed(m):
        return m.group(1) + (esc(en[m.group(2)]) if m.group(2) in en else m.group(3)) + '</'
    body = re.sub(r'(<[^>]*\bdata-i18n="([\w.]+)"[^>]*>)([^<]*)</', keyed, body)

    def attr(name, body):
        def one(m):
            tag = m.group(0)
            key = re.search(r'data-i18n-' + name[1] + r'="([\w.]+)"', tag)
            if not key or key.group(1) not in en:
                return tag
            val = html.escape(en[key.group(1)], quote=True)
            return re.sub(r'(\s' + name[0] + r'=")[^"]*"', lambda a: a.group(1) + val + '"', tag, count=1)
        return re.sub(r'<[a-z][^>]*data-i18n-' + name[1] + r'="[^>]*>', one, body)
    for name in (('placeholder', 'placeholder'), ('aria-label', 'aria'), ('title', 'title')):
        body = attr(name, body)

    def node(m):
        raw = m.group(1)
        hit = text.get(html.unescape(raw).strip())
        if not hit:
            return m.group(0)
        lead, trail = re.match(r'\s*', raw).group(0), re.search(r'\s*$', raw).group(0)
        return '>' + lead + esc(hit) + trail + '<'
    return re.sub(r'>([^<>]+)<', node, body)


def drop_korean_spans(page):
    page = re.sub(r'<span class="k">[^<]*</span>', '', page)
    # 상단 사이트 이름은 휴대폰 화면에서 숨기는 CSS가 걸려 있어 그대로 둔다
    page = re.sub(r'(?<!▦</span>)<span class="e">([^<]*)</span>', r'\1', page)
    return page.replace('aria-label="닫기"', 'aria-label="Close"')


CALC_INTRO = '''<section class="related-guides" id="calc_intro">
  <h2 class="rg-tit" style="margin-top:0">What this calculator does</h2>
  <p class="rg-sub" style="font-size:13px;color:var(--ink-2)">Plan pallet and container loading (CBM, weight, 3D view), compare air freight with sea LCL, check VGM and demurrage, and build an import landed cost or an export price from EXW to DDP. Switch between in/lb and cm/kg at the top.</p>
  <p class="rg-sub" style="font-size:13px;color:var(--ink-2);margin-bottom:0">Loading, freight and Incoterms tools work for any route. Exchange rates, duty presets and VAT follow Korea customs data, and local charges are in KRW. For other countries, enter your own rates.</p>
</section>

'''


def build_calc(ko_page):
    src = ko_page
    ko, en = load_i18n(src)
    assert len(ko) > 500 and set(ko) == set(en), 'I18N 한·영 키가 맞지 않습니다'
    i = src.index('<body>')
    j = src.index('<script>', i)
    body = drop_korean_spans(translate_static(src[i:j], ko, en))
    body = body.replace('<body>', '<body class="lang-en">', 1)
    body = re.sub(r'Guides \(\d+\)', f'Guides ({len(EN_GUIDES)})', body)
    body = sub_once(body, '<section class="related-guides" id="related_guides"',
                    CALC_INTRO + '<section class="related-guides" id="related_guides"')
    # 영문판에 없는 안전운임 탭은 스크립트 실행 전부터 보이지 않게 한다
    body = sub_once(body, 'data-tab="freight" role="tab">', 'data-tab="freight" role="tab" style="display:none">')
    body, n = re.subn(r'\n *<option value="freight" data-i18n="tab\.freight">[^<]*</option>', '', body)
    assert n == 1, "의견개진 '관련 탭'에서 안전운임 항목을 찾지 못했습니다"
    body = re.sub(r'(class="lang-btn) active(" data-lang="ko")', r'\1\2', body)
    body = re.sub(r'(class="lang-btn)(" data-lang="en")', r'\1 active\2', body)
    page = src[:i] + body + src[j:]
    page = sub_once(page, '<html lang="ko"', '<html lang="en"')
    page = re.sub(r'<title>.*?</title>', f'<title>{html.escape(CALC_TITLE)}</title>', page, count=1)

    # 탭 아래 관련 가이드 카드는 영문으로 있는 글만 보여 준다
    cards = ',\n'.join(f'"{g[:2]}":{{t:{html_js(GUIDES[g[:2]]["meta"]["short"])}, e:{html_js(GUIDES[g[:2]]["meta"]["short"])}}}'
                       for g in EN_GUIDES)
    tabs = ',\n'.join(f"    {t}: {v}" for t, v in EN_TAB_GUIDES.items())
    page, n1 = re.subn(r'var LC_GUIDES = \{.*?\n  \};', lambda m: 'var LC_GUIDES = {\n' + cards + '\n  };', page, flags=re.S)
    page, n2 = re.subn(r'var LC_TAB_GUIDES = \{.*?\n  \};', lambda m: 'var LC_TAB_GUIDES = {\n' + tabs + '\n  };\n  var LC_NO = ' + str(EN_NO) + ';', page, flags=re.S)
    assert n1 == n2 == 1
    page = sub_once(page, "'<span class=\"rg-no\">' + no + '</span>'", "'<span class=\"rg-no\">' + LC_NO[no] + '</span>'")
    page = add_lang_scripts(page, 'en')
    page = add_footer_link(page, '../index.html', 'ko')
    return set_head(page, 'en/index.html', title=CALC_TITLE, desc=CALC_DESC)


def add_footer_link(page, href, lang):
    page = re.sub(r' /\n  <a class="lang-link"[^\n]*</a>\n</footer>', '\n</footer>', page)
    label = {'ko': '한국어', 'en': 'English'}[lang]
    return sub_once(page, '\n</footer>', f' /\n  <a class="lang-link" href="{href}" hreflang="{lang}" lang="{lang}">{label}</a>\n</footer>')


# ---------------------------------------------------------------- 마크다운 (build_poc.py와 같은 출력)
def parse_front_matter(text):
    m = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    meta = {}
    for line in m.group(1).split('\n'):
        k, v = line.split(':', 1)
        v = v.strip()
        if v.startswith('['):
            meta[k] = re.findall(r'"([^"]*)"', v)
        else:
            meta[k] = v.strip('"')
    return meta, text[m.end():]


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*([^*]+)\*(?![\w*])', r'<em>\1</em>', s)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', s)


def render_table(rows):
    def cells(r, tag):
        return '<tr>' + ''.join(f'<{tag}>{inline(c.strip())}</{tag}>' for c in r.strip().strip('|').split('|')) + '</tr>'
    return ('<div class="tbl-wrap"><table><thead>' + cells(rows[0], 'th') + '</thead><tbody>'
            + ''.join(cells(r, 'td') for r in rows[2:]) + '</tbody></table></div>')


def md_to_html(lines):
    out, i, n = [], 0, len(lines)
    kinds = [(r'\s*\|', 'table'), (r'\s*>', 'quote'), (r'\s*[-*]\s+', 'ul'), (r'\s*\d+[.)]\s+', 'ol')]

    def kind(s):
        return next((k for p, k in kinds if re.match(p, s)), None)
    while i < n:
        if not lines[i].strip():
            i += 1
            continue
        if lines[i].startswith('```'):
            j = next(k for k in range(i + 1, n) if lines[k].startswith('```'))
            out.append('<pre><code>' + html.escape('\n'.join(lines[i + 1:j]), quote=False) + '</code></pre>')
            i = j + 1
            continue
        k, j = kind(lines[i]), i
        while j < n and lines[j].strip() and kind(lines[j]) == k and not lines[j].startswith('```'):
            j += 1
        block, i = lines[i:j], j
        if k == 'table':
            out.append(render_table(block))
        elif k == 'quote':
            out.append('<div class="callout">' + inline(' '.join(b.lstrip()[1:].strip() for b in block)) + '</div>')
        elif k in ('ul', 'ol'):
            items = [re.sub(r'^\s*(?:[-*]|\d+[.)])\s+', '', b).strip() for b in block]
            out.append(f'<{k}>' + ''.join(f'<li>{inline(x)}</li>' for x in items) + f'</{k}>')
        else:
            out.append('<p>' + inline(' '.join(b.strip() for b in block)) + '</p>')
    return '\n'.join(out)


def faq_to_html(lines):
    out = []
    for m in re.finditer(r'\*\*(Q\..*?)\*\*\n(.+?)(?=\n\n|\Z)', '\n'.join(lines).strip(), re.S):
        out.append(f'<details class="faq"><summary>{inline(m.group(1))}</summary>'
                   f'<div class="faq-a">{inline(" ".join(m.group(2).split()))}</div></details>')
    return '\n'.join(out)


def load_guides():
    for g in EN_GUIDES:
        meta, body = parse_front_matter(read(os.path.join(SRC_EN, g + '.md')))
        GUIDES[g[:2]] = {'slug': g, 'meta': meta, 'body': body}


# ---------------------------------------------------------------- 공통 화면
def shell(rel, title, desc, css, inner, tail='', og_type='website'):
    pre = '../' if rel.startswith('en/guides/') else './'
    act = 'guides' if pre == '../' else {'en/about.html': 'about'}.get(rel, '')

    def link(key, href, label):
        return f'<a href="{pre}{href}" class="sn-{key}{" active" if key == act else ""}">{label}</a>'
    ko_href = '../' * rel.count('/') + counterpart(rel)
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{html.escape(title, quote=False)}</title>
{css}
</head>
<body>
<nav class="site-nav">
  <div class="site-nav-in">
    <a class="sn-brand" href="{pre}index.html" aria-label="{html.escape(SITE_NAME)}"><span class="sn-logo">▦</span><span class="k">{html.escape(SITE_NAME)}</span></a>
    <div class="sn-links">
      {link('calc', 'index.html', 'Calculator')}
      {link('guides', 'guides/index.html', f'Guides ({len(EN_GUIDES)})')}
      {link('about', 'about.html', 'About')}
      <a class="sn-lang" href="{ko_href}" hreflang="ko" lang="ko">한국어</a>
    </div>
  </div>
</nav>
<div class="page-wrap">
{inner}
</div>
<footer class="site-footer">
  <div class="sf-in">
    <a href="{pre}index.html">Calculator</a> /
    <a href="{pre}guides/index.html">Guides</a> /
    <a href="{pre}about.html">About</a> /
    <a href="{pre}about.html#disclaimer">Disclaimer</a> /
    <a href="{pre}privacy.html">Privacy</a> /
    <a href="{pre}contact.html">Contact</a>
    <div class="sf-copy">{site_pages.NOT_BROKER[1]}</div>
    <div class="sf-copy">© Made by Yeoni</div>
  </div>
</footer>
{tail}</body>
</html>
'''
    return set_head(page, rel, title=title, desc=desc, og_type=og_type)


def style_of(page):
    return re.search(r'<style>.*?</style>', page, re.S).group(0)


def date_line(meta):
    s = f'Data as of {meta["base_date"]}'
    return s + (f', Updated {meta["updated"]}' if meta['updated'] > meta['base_date'] else '')


def anchor(h2):
    return 'sec-' + re.sub(r'[^a-z0-9]+', '-', h2.lower()).strip('-')


def build_article(num, css):
    g = GUIDES[num]
    meta, cat = g['meta'], EN_CAT[num]
    intro, *secs = re.split(r'^## ', g['body'], flags=re.M)
    intro = re.sub(r'^# .*\n', '', intro.lstrip(), count=1)
    toc, body = [], []
    for s in secs:
        h2, content = s.split('\n', 1)
        lines = content.split('\n')
        if h2 == 'FAQ':
            part = faq_to_html(lines)
        else:
            part = md_to_html(lines)
            toc.append(f'<li><a href="#{anchor(h2)}">{inline(h2)}</a></li>')
        if h2 == 'Try it in the calculator':
            btns = ''.join(f'<a class="calc-cta" href="../index.html?tab={t}">▶ Open the {inline(TAB_LABEL[t])} tab</a>'
                           for t in meta['calc_tabs'])
            part += f'\n<div class="calc-cta-box"><div class="calc-cta-tit">Run the same numbers in the free calculator</div>{btns}</div>'
        body.append(f'<section class="art-sec" id="{anchor(h2)}"><h2>{inline(h2)}</h2>{part}</section>')
    rel_cards = ''.join(
        f'<a class="rel-card" href="./{GUIDES[r]["slug"]}.html"><span class="rel-no">{EN_NO[r]}</span>'
        f'<span class="rel-tit">{inline(GUIDES[r]["meta"]["short"])}</span></a>' for r in EN_RELATED[num])
    idx = EN_GUIDES.index(g['slug'])

    def near(i, cls, label):
        if not 0 <= i < len(EN_GUIDES):
            return '<span></span>'
        o = GUIDES[EN_GUIDES[i][:2]]
        return f'<a class="pn {cls}" href="./{o["slug"]}.html"><span>{label}</span><b>{inline(o["meta"]["short"])}</b></a>'
    kws = ''.join(f'<span class="kw">#{html.escape(k, quote=False)}</span>' for k in meta['keywords'][:6])
    inner = f'''  <nav class="crumb"><a href="../index.html">Home</a> › <a href="./index.html">Guides</a> › <span>{inline(meta['short'])}</span></nav>
  <header class="art-head">
    <div class="art-meta-row">
      <span class="chip chip-{cat}">{CAT_LABEL[cat]}</span>
      <span class="art-no">Guide {EN_NO[num]}</span>
      <span class="art-date">{date_line(meta)}</span>
    </div>
    <h1>{inline(meta['title'])}</h1>
    <p class="art-desc">{inline(meta['description'])}</p>
    <div class="g-kws" style="margin-top:9px">{kws}</div>
  </header>
  <main class="art-body">
  {md_to_html(intro.split(chr(10)))}
  <nav class="toc"><div class="toc-tit">Contents</div><ol>{''.join(toc)}</ol></nav>
  {chr(10).join(body)}
  </main>
  <section class="rel-sec">
    <h2>Related guides</h2>
    <div class="rel-grid">{rel_cards}</div>
  </section>
  <nav class="pn-nav">{near(idx - 1, 'prev', '← Previous')}{near(idx + 1, 'next', 'Next →')}</nav>'''
    return shell(f'en/guides/{g["slug"]}.html', meta['title'], meta['description'], css, inner, og_type='article')


HUB_SCRIPT = '''<script>
(function () {
  var q = document.getElementById('hub_q');
  var chips = document.querySelectorAll('.chip-btn');
  var cards = document.querySelectorAll('#hub_grid .g-card');
  var cur = 'all';
  function apply() {
    var kw = q.value.trim().toLowerCase();
    cards.forEach(function (c) {
      var okCat = cur === 'all' || c.getAttribute('data-cat') === cur;
      var okKw = !kw || c.textContent.toLowerCase().indexOf(kw) >= 0;
      c.style.display = okCat && okKw ? '' : 'none';
    });
  }
  chips.forEach(function (b) {
    b.addEventListener('click', function () {
      chips.forEach(function (x) { x.classList.toggle('active', x === b); });
      cur = b.getAttribute('data-cat');
      apply();
    });
  });
  q.addEventListener('input', apply);
})();
</script>
'''


def build_hub(css):
    cards = []
    for g in EN_GUIDES:
        num, meta = g[:2], GUIDES[g[:2]]['meta']
        kws = ''.join(f'<span class="g-kw">#{html.escape(k, quote=False)}</span>' for k in meta['keywords'][:4])
        tabs = ', '.join(TAB_LABEL[t] for t in meta['calc_tabs'])
        cards.append(f'''<a class="g-card" href="./{g}.html" data-cat="{EN_CAT[num]}">
  <div class="g-card-top"><span class="g-no">{EN_NO[num]}</span><span class="g-cat {EN_CAT[num]}">{CAT_LABEL[EN_CAT[num]]}</span></div>
  <div class="g-tit">{inline(meta['short'])}</div>
  <div class="g-desc">{inline(meta['description'])}</div>
  <div class="g-kws">{kws}</div>
  <div class="g-tab" style="font-size:11px;color:var(--ink-3)">Calculator tab: {inline(tabs)}</div>
</a>''')
    chips = ''.join(f'<button type="button" class="chip-btn{" active" if k == "all" else ""}" data-cat="{k}">{v}</button>'
                    for k, v in CAT_LABEL.items())
    inner = f'''  <header class="hub-head">
    <h1>{HUB_TITLE}</h1>
    <p>Formulas, tables and worked numbers you can use straight away. Each guide links to the calculator tab that runs the same calculation.</p>
    <div class="hub-tools">
      {chips}
      <span class="hub-search"><input type="search" id="hub_q" placeholder="Search guides (e.g. CBM, FOB, UCP)" aria-label="Search guides"></span>
    </div>
  </header>
  <main class="hub-grid" id="hub_grid">{''.join(cards)}</main>
  <div class="hub-note"><b>Data as of</b> 2026-12-20, updated 2026-12-28. Prices in the examples are for illustration only. Confirm current rates, rules and carrier specifications before you ship.</div>'''
    return shell('en/guides/index.html', f'{HUB_TITLE} (Free)', HUB_DESC, css, inner, tail=HUB_SCRIPT)


def data_basis(calc):
    """소개 페이지의 데이터 기준표. 환율은 계산기에서 읽어 주간 갱신을 그대로 따라간다."""
    period = re.search(r"const CUSTOMS_FX_PERIOD = '([^']+)'", calc).group(1).replace(' ~ ', ' to ')
    fx = {k: float(v) for k, v in re.findall(r'(\w{3}): ([\d.]+)', re.search(r'const CUSTOMS_FX = \{(.*?)\}', calc).group(1))}
    fta = max(re.findall(r'"retrieved": "([\d-]+)"', re.search(r'const FTA_RATE_META = .*', calc).group(0)))
    rows = [
        ('Customs exchange rates', f'Korea Customs Service weekly rates, {period}: USD {fx["USD"]:,.2f}, EUR {fx["EUR"]:,.2f}, JPY {fx["JPY"]:,.2f} per 100, CNY {fx["CNY"]:,.2f} (KRW)'),
        ('HS presets, duty and VAT', '1,000 products by 10-digit Korean HS code: Korean HSK notice No. 2026-34, Customs Act tariff schedule and VAT Act Enforcement Rule Annex 1 (checked 2026-12-27)'),
        ('FTA duty rates', f'Annexes to the Enforcement Decree of the FTA Special Customs Act, 2026 and 2027 rates (retrieved {fta})'),
        ('FTA rules of origin', 'Korea Customs Service FTA-PASS and FTA Portal (retrieved 2026-12-20). Philippines and UAE: Annexes 15-9 and 15-10 to the Enforcement Rule of the FTA Special Customs Act (retrieved 2026-12-28)'),
        ('Korea import requirements', 'Korea Customs Service notice No. 2026-46'),
        ('Trade rules', 'Incoterms® 2020, CISG, UCP 600, ISPM 15, Institute Cargo Clauses 2009, York-Antwerp Rules 2016, Montreal Convention and Hague-Visby Rules (checked 2026-12-26)'),
    ]
    body = '\n'.join(f'        <tr><td>{a}</td><td>{b}</td></tr>' for a, b in rows)
    return f'''  <section class="about-card">
    <h2>Data basis</h2>
    <div class="tbl-wrap"><table>
      <thead><tr><th>Item</th><th>Source and date</th></tr></thead>
      <tbody>
{body}
      </tbody>
    </table></div>
    <p>Rates and rules change. Check the official source before you use a result.</p>
  </section>'''


def build_about(css, calc):
    inner = f'''  <header class="about-card about-hero">
    <h1>{ABOUT_TITLE}</h1>
    <p>A free web calculator for people who plan shipments and quote prices. It puts pallet loading, container CBM, air and sea freight, landed cost and export pricing on one screen. Results can be saved as a PDF report or an Excel (.xls) file.</p>
  </header>

  <section class="about-card">
    <h2>What you can do</h2>
    <ul>
      <li><b>Pallet</b>: boxes per layer, layers, pallets needed and mixed sizes, with 2D and 3D views</li>
      <li><b>Container</b>: pallets or loose cartons in six container types, by space and by weight</li>
      <li><b>Truck</b>: pallets or loose cartons per truck for Korean open-bed, box, wing and reefer trucks from 1 t to 25 t, with double stacking, payload limit, trucks needed and optional freight link to the cost tabs</li>
      <li><b>D&amp;D</b>: demurrage, detention and storage for Korean ports</li>
      <li><b>VGM</b>: verified gross mass (SOLAS Method 2), payload and road weight checks</li>
      <li><b>Origin</b>: origin rules and duty rates under Korea's free trade agreements</li>
      <li><b>Korea Check</b>: import requirements, agencies and documents by 10-digit HS code, for imports into Korea only</li>
      <li><b>AIR vs LCL</b>: air chargeable weight against sea LCL revenue tons</li>
      <li><b>Import Cost</b>: landed cost for imports into Korea, including duty and VAT</li>
      <li><b>Export Price</b>: unit price from EXW to DDP by markup, margin or target price</li>
    </ul>
    <p>The Korean trucking tariff tab is available in the Korean version only.</p>
  </section>

  <section class="about-card">
    <h2>Data and scope</h2>
    <ul>
      <li>Loading, freight and Incoterms tools can be used for any route.</li>
      <li>Exchange rates, HS presets, duty rates and VAT follow Korean customs data. Local charges are entered in Korean won (KRW). For other countries, enter your own rates.</li>
      <li>Guides cover rules that are used internationally: Incoterms 2020, CISG, UCP 600, ISPM 15, Institute Cargo Clauses, York-Antwerp Rules, the Montreal Convention and the Hague-Visby Rules.</li>
      <li>Your entries are saved in your browser and stay there for your next visit.</li>
    </ul>
  </section>

{data_basis(calc)}

  <section class="about-card" id="disclaimer">
    <h2>Disclaimer</h2>
{site_pages.disclaimer_card('en')}
  </section>

  <section class="about-card" id="privacy">
    <h2>Privacy policy</h2>
    <p>Sizes, prices and company names you enter are stored only in your browser (localStorage and sessionStorage). They are not sent to the operator. Advertising cookies, how feedback is handled and your choices are explained in the <a href="./privacy.html">privacy policy</a>. To reach us, see the <a href="./contact.html">contact page</a>.</p>
  </section>'''
    return shell('en/about.html', ABOUT_TITLE, ABOUT_DESC, css, inner)


# ---------------------------------------------------------------- 개인정보처리방침 · 문의
def build_info_pages(site):
    email = f'<a href="mailto:{PRIVACY_EMAIL}">{PRIVACY_EMAIL}</a>'  # 개인정보처리방침 7항에만 쓴다
    about = read(os.path.join(site, 'about.html'))
    css = style_of(about)
    for name, page in (('privacy.html', site_pages.PRIVACY), ('contact.html', site_pages.CONTACT)):
        ko, en = page['ko'], page['en']
        # 한국어는 소개 페이지의 상단 메뉴·푸터를 그대로 쓰고 본문만 바꾼다
        i = about.index('<div class="page-wrap">\n') + len('<div class="page-wrap">\n')
        j = about.index('</div>\n<footer class="site-footer">')
        out = about[:i] + ko['inner']().replace('{email}', email) + '\n' + about[j:]
        out = sub_once(out, 'class="sn-about active"', 'class="sn-about"')
        out = re.sub(r'<title>.*?</title>', f'<title>{html.escape(ko["title"], quote=False)}</title>', out, count=1)
        out = re.sub(r'<meta name="description"[^>]*>',
                     f'<meta name="description" content="{html.escape(ko["desc"], quote=True)}">', out, count=1)
        out = sub_once(out, f'href="./{counterpart("about.html")}"', f'href="./{counterpart(name)}"')
        write(os.path.join(site, name), set_head(out, name))
        write(os.path.join(site, 'en', name),
              shell('en/' + name, en['title'], en['desc'], css, en['inner']().replace('{email}', email)))


def build_404(site):
    """없는 주소로 왔을 때 GitHub Pages가 보여 주는 안내. 어느 깊이의 주소에서도 열리므로 링크는 모두 '/'로 시작한다."""
    about = read(os.path.join(site, 'about.html'))
    i = about.index('<div class="page-wrap">\n') + len('<div class="page-wrap">\n')
    j = about.index('</div>\n<footer class="site-footer">')
    page = about[:i] + site_pages.NOT_FOUND['inner']() + '\n' + about[j:]
    page = sub_once(page, 'class="sn-about active"', 'class="sn-about"')
    page = sub_once(page, 'href="./en/about.html"', 'href="./en/"')
    head, rest = page.split('</head>', 1)
    head = re.sub(r'<!-- seo:start -->.*?<!-- seo:end -->\n', '', head, flags=re.S)
    head = STATS_RE.sub('', ADSENSE_RE.sub('', re.sub(r'<link rel="icon"[^>]*>\n|<meta (?:name="description"|property="og:)[^>]*>\n', '', head)))
    head = re.sub(r'<title>.*?</title>', f'<title>{html.escape(site_pages.NOT_FOUND["title"], quote=False)}</title>', head, count=1)
    page = head + favicon_links('/') + '<meta name="robots" content="noindex">\n' + STATS_SCRIPT + '\n</head>' + rest
    page = page.replace('href="./index.html"', 'href="/"').replace('href="./', 'href="/')
    write(os.path.join(site, '404.html'), page)


# ---------------------------------------------------------------- 한국어 페이지
def update_korean(site, ko_guides):
    path = os.path.join(site, 'index.html')
    page = add_lang_scripts(read(path), 'ko')
    page = add_footer_link(page, './en/index.html', 'en')
    page = re.sub(r'<title>.*?</title>', f'<title>{html.escape(KO_CALC_TITLE)}</title>', page, count=1)
    write(path, set_head(page, 'index.html'))
    for rel in ['about.html', 'guides/index.html'] + [f'guides/{g}.html' for g in ko_guides]:
        page = re.sub(r'      <a class="sn-lang"[^\n]*</a>\n', '', read(os.path.join(site, rel)))
        target = counterpart(rel) or 'en/guides/index.html'
        link = f'      <a class="sn-lang" href="{"../" * rel.count("/") or "./"}{target}" hreflang="en" lang="en">EN</a>\n'
        page = sub_once(page, '\n    </div>\n  </div>\n</nav>', '\n' + link + '    </div>\n  </div>\n</nav>')
        write(os.path.join(site, rel), set_head(page, rel))


# ---------------------------------------------------------------- sitemap · robots
def write_sitemap(site, ko_guides):
    dates = {f'guides/{g}.html': parse_front_matter(read(os.path.join(SRC_KO, g + '.md')))[0]['updated'] for g in ko_guides}
    dates.update({f'en/guides/{g}.html': GUIDES[g[:2]]['meta']['updated'] for g in EN_GUIDES})
    top = ['index.html', 'about.html', 'guides/index.html', 'privacy.html', 'contact.html']
    rels = (top + [f'guides/{g}.html' for g in ko_guides]
            + ['en/' + r for r in top] + [f'en/guides/{g}.html' for g in EN_GUIDES])
    items = []
    for rel in rels:
        other = counterpart(rel)
        alt = ''
        if other:
            ko, en = (other, rel) if rel.startswith('en/') else (rel, other)
            alt = ''.join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{page_url(r)}"/>'
                          for h, r in (('ko', ko), ('en', en), ('x-default', en))) + '\n  '
        prio = '1.0' if rel in ('index.html', 'en/index.html') else ('0.6' if rel.endswith('about.html') else '0.3' if os.path.basename(rel) in NO_AD_PAGES else '0.8')
        items.append(f'  <url><loc>{page_url(rel)}</loc><lastmod>{dates.get(rel, SITE_UPDATED)}</lastmod>'
                     f'<priority>{prio}</priority>{alt}</url>')
    write(os.path.join(site, 'sitemap.xml'),
          '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(items) + '\n</urlset>\n')
    write(os.path.join(site, 'robots.txt'), f'User-agent: *\nAllow: /\nSitemap: {SITE_BASE}/sitemap.xml\n')


def build(site):
    site = os.path.abspath(site)
    ko_guides = sorted(f[:-3] for f in os.listdir(SRC_KO) if re.match(r'\d\d-.*\.md$', f))
    load_guides()
    update_korean(site, ko_guides)
    write(os.path.join(site, 'en', 'index.html'), build_calc(read(os.path.join(site, 'index.html'))))
    write(os.path.join(site, 'en', 'about.html'), build_about(style_of(read(os.path.join(site, 'about.html'))), read(os.path.join(site, 'index.html'))))
    write(os.path.join(site, 'en', 'guides', 'index.html'), build_hub(style_of(read(os.path.join(site, 'guides', 'index.html')))))
    build_info_pages(site)
    build_404(site)
    for name in FAVICON_FILES:
        shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), os.path.join(site, name))
    css = style_of(read(os.path.join(site, 'guides', ko_guides[0] + '.html')))
    for g in EN_GUIDES:
        write(os.path.join(site, 'en', 'guides', g + '.html'), build_article(g[:2], css))
    write_sitemap(site, ko_guides)
    with open(os.path.join(os.path.dirname(__file__), 'og-cover-en.jpg'), 'rb') as f:
        cover = f.read()
    with open(os.path.join(site, 'en', 'og-cover.jpg'), 'wb') as f:
        f.write(cover)
    print(f'built: {site}/en ({len(EN_GUIDES)} guides)')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='영문판(/en/)과 검색엔진 태그를 만든다')
    ap.add_argument('--site', default=os.path.join(ROOT, 'poc-site'), help='사이트 폴더 (기본: poc-site)')
    build(ap.parse_args().site)
