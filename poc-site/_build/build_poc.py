#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
poc-site 빌드 스크립트
- mini-apps/logistics-calc/index.html (v7.3, A안 9탭 순서) + calc-guides/*.md 를 읽어
  웹사이트 PoC 패키지(poc-site/)를 만든다. 원본은 절대 수정하지 않는다.
실행: python3 poc-site/_build/build_poc.py
"""
import re, os, html, json

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC_CALC = os.path.join(ROOT, 'mini-apps/logistics-calc/index.html')
SRC_GUIDES = os.path.join(ROOT, 'calc-guides')
OUT = os.path.join(ROOT, 'poc-site')

# 의견개진 중계 서버 (feedback-relay/README.md 참고). Worker 배포 후 두 값을 채우고 다시 빌드한다.
# 비어 있으면 [검토 후 등록하기] 버튼이 숨겨지고 메일·GitHub·복사 버튼만 보인다.
FB_RELAY_URL = 'https://calc-feedback-relay.seserea2.workers.dev'
FB_TURNSTILE_SITEKEY = '0x4AAAAAAG5k5XAKPuly-QZa'   # Turnstile 사이트 키(공개용). 비밀 키는 Worker에만 둔다.

CALC_TAB_NAMES = {
    'pallet': ['1. 팔렛트', 'Pallet'],
    'container': ['2. 컨테이너', 'Container'],
    'lcl': ['3. 항공/LCL', 'Air/LCL'],
    'vgm': ['4. VGM', 'VGM'],
    'freight': ['5. 안전운임', 'Trucking'],
    'surcharge': ['6. D&D', 'D&D'],
    'fta': ['7. 원산지결정', '7. Origin'],
    'cost': ['수입원가', 'Import Cost'],
    'export': ['수출원가', 'Export Price'],
}
GUIDE_FILES = [
    '01-pallet-loading-guide', '02-container-cbm-reefer', '03-air-cw-vs-sea-lcl',
    '04-incoterms-2020-cost', '05-import-landed-cost-tax', '06-export-quote-margin',
    '07-safe-trucking-freight', '08-hsk-classification-food', '09-wood-pallet-ispm15',
    '10-customs-fx-vs-spot', '11-lcl-vs-fcl-switch', '12-cost-request-checklist',
    '13-origin-determination-fta', '14-customs-act-summary', '15-ucp600-letter-of-credit',
    '16-incoterms-cisg-rules', '17-marine-insurance-general-average',
    '18-carriage-conventions-liability',
]
GUIDE_EN = {
    '01': 'Pallet loading guide', '02': 'Container CBM & reefer', '03': 'Air C/W vs sea LCL',
    '04': 'Incoterms 2020 cost', '05': 'Import landed cost & tax', '06': 'Export quote & margin',
    '07': 'Safe trucking freight', '08': 'Food HS classification', '09': 'Wood pallet ISPM-15',
    '10': 'Customs FX vs spot', '11': 'LCL to FCL switch', '12': 'Cost request checklist',
    '13': 'FTA origin determination', '14': 'Customs Act summary', '15': 'UCP 600 letters of credit',
    '16': 'Incoterms 2020 & CISG rules', '17': 'Marine insurance & general average',
    '18': 'Carriage conventions & liability',
}
CATS = [
    ('all', '전체', 'All'),
    ('loading', '적재/컨테이너', 'Loading/Container'),
    ('freight', '운임/항공·LCL', 'Freight/Air·LCL'),
    ('cost', '원가/환율/HS', 'Cost/FX/HS'),
    ('law', '법령/무역규범', 'Law/Trade rules'),
]
GUIDE_CAT = {
    '01': 'loading', '02': 'loading', '09': 'loading', '11': 'loading',
    '03': 'freight', '07': 'freight',
    '04': 'cost', '05': 'cost', '06': 'cost', '08': 'cost', '10': 'cost', '12': 'cost', '13': 'cost',
    '14': 'law', '15': 'law', '16': 'law', '17': 'law', '18': 'law',
}
RELATED = {
    '01': ['02', '11', '09'], '02': ['01', '11', '03'], '03': ['02', '11', '04'],
    '04': ['06', '05', '16'], '05': ['04', '10', '14'], '06': ['04', '10', '12'],
    '07': ['12', '09', '02'], '08': ['05', '13', '04'], '09': ['01', '07', '02'],
    '10': ['05', '06', '04'], '11': ['02', '03', '01'], '12': ['06', '07', '13'],
    '13': ['05', '08', '12'], '14': ['05', '10', '13'], '15': ['16', '17', '06'],
    '16': ['04', '15', '17'], '17': ['16', '18', '06'], '18': ['17', '03', '15'],
}
TAB_GUIDES = {
    'pallet': ['01', '02', '09'],
    'container': ['01', '02', '11'],
    'lcl': ['02', '03', '11', '16', '17', '18'],
    'vgm': ['02', '07', '11'],
    'freight': ['07', '09', '12'],
    'surcharge': ['04', '06', '12'],
    'fta': ['05', '08', '13'],
    'cost': ['05', '10', '13', '14', '16', '17'],
    'export': ['04', '06', '10', '15', '16', '17'],
}

GUIDES = {}  # num -> dict(slug, meta, body)


def load_guides():
    for f in GUIDE_FILES:
        num = f[:2]
        with open(os.path.join(SRC_GUIDES, f + '.md'), encoding='utf-8') as fh:
            meta, body = parse_front_matter(fh.read())
        GUIDES[num] = {'slug': f[3:], 'meta': meta, 'body': body}


def parse_front_matter(text):
    m = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    meta = {}
    if not m:
        return meta, text
    fm, body = m.group(1), text[m.end():]
    for line in fm.split('\n'):
        km = re.match(r'^(\w+):\s*(.*)$', line)
        if not km:
            continue
        k, v = km.group(1), km.group(2).strip()
        if v.startswith('[') and v.endswith(']'):
            v = [x.strip().strip('"\'') for x in v[1:-1].split(',') if x.strip()]
        else:
            v = v.strip('"\'')
        meta[k] = v
    return meta, body


def gtitle(num):
    t = GUIDES[num]['meta'].get('title', '')
    return t.split(' — ')[0]


# ---------------------------------------------------------------- markdown
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', s)
    return s


def render_table(rows):
    def cells(r):
        return [c.strip() for c in r.strip().strip('|').split('|')]
    head = cells(rows[0])
    body_rows = rows[2:] if (len(rows) > 1 and re.match(r'^\|?[\s:|-]+\|?$', rows[1])) else rows[1:]
    thead = '<thead><tr>' + ''.join('<th>' + inline(c) + '</th>' for c in head) + '</tr></thead>'
    tbody = '<tbody>' + ''.join(
        '<tr>' + ''.join('<td>' + inline(c) + '</td>' for c in cells(r)) + '</tr>' for r in body_rows
    ) + '</tbody>'
    return '<div class="tbl-wrap"><table>' + thead + tbody + '</table></div>'


def md_blocks_to_html(lines):
    out = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if line.strip() == '':
            i += 1
            continue
        if line.strip().startswith('```'):
            i += 1
            code = []
            while i < n and not lines[i].strip().startswith('```'):
                code.append(lines[i])
                i += 1
            i += 1
            out.append('<pre><code>' + html.escape('\n'.join(code), quote=False) + '</code></pre>')
            continue
        if line.lstrip().startswith('|'):
            rows = []
            while i < n and lines[i].lstrip().startswith('|'):
                rows.append(lines[i].strip())
                i += 1
            out.append(render_table(rows))
            continue
        if line.lstrip().startswith('>'):
            q = []
            while i < n and lines[i].lstrip().startswith('>'):
                q.append(lines[i].lstrip()[1:].strip())
                i += 1
            out.append('<div class="callout">' + inline(' '.join(q)) + '</div>')
            continue
        if re.match(r'^\s*[-*]\s+', line):
            items = []
            while i < n and re.match(r'^\s*[-*]\s+', lines[i]):
                items.append(re.sub(r'^\s*[-*]\s+', '', lines[i]).strip())
                i += 1
            out.append('<ul>' + ''.join('<li>' + inline(x) + '</li>' for x in items) + '</ul>')
            continue
        if re.match(r'^\s*\d+[).]\s+', line):
            items = []
            while i < n and re.match(r'^\s*\d+[).]\s+', lines[i]):
                items.append(re.sub(r'^\s*\d+[).]\s+', '', lines[i]).strip())
                i += 1
            out.append('<ol>' + ''.join('<li>' + inline(x) + '</li>' for x in items) + '</ol>')
            continue
        para = []
        while i < n and lines[i].strip() != '' and not lines[i].lstrip().startswith(('|', '>', '```')) \
                and not re.match(r'^\s*([-*]|\d+[).])\s+', lines[i]) and not lines[i].startswith('#'):
            para.append(lines[i].strip())
            i += 1
        out.append('<p>' + inline(' '.join(para)) + '</p>')
    return '\n'.join(out)


def convert_faq(lines):
    items = []
    i, n = 0, len(lines)
    while i < n:
        if lines[i].strip().startswith('**Q'):
            q = lines[i].strip().strip('*').strip()
            i += 1
            ans = []
            while i < n and not lines[i].strip().startswith('**Q') and lines[i].strip() != '':
                ans.append(lines[i].strip())
                i += 1
            items.append((q, ' '.join(ans)))
        else:
            i += 1
    out = []
    for q, a in items:
        out.append('<details class="faq"><summary>' + inline(q) + '</summary>'
                   '<div class="faq-a">' + inline(a) + '</div></details>')
    return '\n'.join(out)


# ---------------------------------------------------------------- shared UI
def site_nav(ctx):
    def cls(key):
        return ' active' if ctx == key else ''
    # about.html은 index.html과 같은 폴더에 있으므로 하위 폴더인 guides만 '../'를 쓴다.
    pre = '../' if ctx == 'guides' else './'
    return f'''<nav class="site-nav">
  <div class="site-nav-in">
    <a class="sn-brand" href="{pre}index.html"><span class="sn-logo">▦</span><span class="k">물류·관세 실무 계산기</span><span class="e">Logistics &amp; Customs Calculator</span></a>
    <div class="sn-links">
      <a href="{pre}index.html" class="sn-calc{cls('calc')}"><span class="k">계산기</span><span class="e">Calculator</span></a>
      <a href="{pre}guides/index.html" class="sn-guides{cls('guides')}"><span class="k">실무 가이드(18)</span><span class="e">Guides (18)</span></a>
      <a href="{pre}about.html" class="sn-about{cls('about')}"><span class="k">소개·이용안내</span><span class="e">About</span></a>
    </div>
  </div>
</nav>'''


MODAL_SCRIPT = '''
<script>
(function(){
  document.addEventListener('click', function(e){
    var opener = e.target.closest('[data-modal]');
    if (opener) {
      e.preventDefault();
      var m = document.getElementById('modal_' + opener.getAttribute('data-modal'));
      if (m) { m.hidden = false; }
      return;
    }
    if (e.target.closest('[data-close]')) {
      var bg = e.target.closest('.modal-bg');
      if (bg) bg.hidden = true;
      return;
    }
    if (e.target.classList && e.target.classList.contains('modal-bg')) {
      e.target.hidden = true;
    }
  });
})();
</script>'''

MODALS = '''
  <div class="modal-bg" id="modal_disc" hidden><div class="modal-card" role="dialog" aria-modal="true">
    <button class="modal-x" data-close aria-label="닫기">✕</button>
    <h3><span class="k">면책조항</span><span class="e">Disclaimer</span></h3>
    <p><span class="k">본 계산기와 실무 가이드는 참고용이며, 계산 결과는 입력값과 게시 시점의 기준 데이터(관세청 고시환율, 2026.11 안전운임 고시 등)에 따릅니다. 실제 거래·통관·계약 전에는 관세청·국토교통부·선사·포워더의 최신 공고와 공식 세율로 반드시 재확인하시기 바랍니다. 계산 결과의 사용에 따른 손실·분쟁에 대해 제작자는 책임을 지지 않습니다.</span><span class="e">The calculator and guides are provided for reference only. Verify final rates and notices with official sources before any transaction. The author accepts no liability for decisions made from these results.</span></p>
  </div></div>
  <div class="modal-bg" id="modal_priv" hidden><div class="modal-card" role="dialog" aria-modal="true">
    <button class="modal-x" data-close aria-label="닫기">✕</button>
    <h3><span class="k">개인정보처리방침</span><span class="e">Privacy</span></h3>
    <p><span class="k">계산기에 입력한 치수·단가·회사명 등의 값은 사용 중인 브라우저의 로컬 저장소(localStorage·sessionStorage)에만 저장되며, 서버로 전송되거나 수집되지 않습니다. 단, 의견개진 코너에서 직접 보낸 의견(유형·관련 탭·버전·브라우저 정보 포함)은 검토를 위해 GitHub 비공개 저장소에 보관되며, 운영자 승인 시 GitHub 공개 이슈로 게시됩니다. 본 사이트는 별도의 접속 기록 수집·쿠키 추적 도구를 사용하지 않습니다.</span><span class="e">Values you enter are stored only in your browser's local storage and are not sent to a server. Feedback you choose to send (with type, related tab, version and browser info) is kept in a private GitHub repository for review and may be posted as a public GitHub issue after approval. No third-party tracking cookies are used.</span></p>
  </div></div>'''


def site_footer(ctx):
    # about.html은 index.html과 같은 폴더에 있으므로 하위 폴더인 guides만 '../'를 쓴다.
    pre = '../' if ctx == 'guides' else './'
    footer = f'''<footer class="site-footer">
  <div class="sf-in">
    <a href="{pre}index.html">계산기</a> ·
    <a href="{pre}guides/index.html">실무 가이드</a> ·
    <a href="{pre}about.html">소개·이용안내</a> ·
    <a href="#" data-modal="disc">면책조항</a> ·
    <a href="#" data-modal="priv">개인정보처리방침</a>
    <div class="sf-copy">© Made by Yeoni</div>
  </div>
</footer>'''
    return footer + MODAL_SCRIPT + MODALS


AD_SLOT = '''<div class="ad-slot" aria-hidden="true"><span>Ad Slot Preview</span><em>본문형 광고 · 시안 확인용 (실제 스크립트 없음)</em></div>'''
AD_SLOT_MID = '''<div class="ad-slot ad-mid" aria-hidden="true"><span>Ad Slot Preview</span><em>인아티클 광고 · 시안 확인용 (실제 스크립트 없음)</em></div>'''
AD_SLOT_TOP = '''<div class="ad-slot" aria-hidden="true"><span>Ad Slot Preview</span><em>디스플레이 광고 · 시안 확인용 (실제 스크립트 없음)</em></div>'''

# ---------------------------------------------------------------- CSS
SITE_CSS = '''
  :root {
    --bg:#F3F6FA; --surface:#FFFFFF; --surface-2:#EBF1F7; --result-bg:#EFF5FC; --result-border:#C3D5EB;
    --ink:#0F2236; --ink-2:#4A6078; --ink-3:#6E86A0; --line:#D5E0EC;
    --brand:#0E4A82; --brand-2:#1B6EC2; --accent:#0D9488; --warn:#D97706; --good:#059669; --bad:#DC2626;
    --radius:14px;
    --mono:'Pretendard', -apple-system, BlinkMacSystemFont, 'Apple SD Gothic Neo', sans-serif;
    --sans:'Pretendard', -apple-system, BlinkMacSystemFont, 'Apple SD Gothic Neo', sans-serif;
  }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#0B1420; --surface:#121F30; --surface-2:#1A2B42; --result-bg:#17273C; --result-border:#2D4666;
      --ink:#EDF3FA; --ink-2:#94ACC5; --ink-3:#7E96B0; --line:#263B56; --brand:#3B82F6; --brand-2:#60A5FA; --accent:#2DD4BF; }
  }
  * { box-sizing:border-box; }
  html { -webkit-text-size-adjust:100%; }
  body { margin:0; background:var(--bg); color:var(--ink); font-family:var(--sans);
    line-height:1.6; word-break:keep-all; overflow-x:hidden; }
  a { color:var(--brand-2); }
  /* ---- site nav ---- */
  .site-nav { position:sticky; top:0; z-index:60; background:var(--surface); border-bottom:1px solid var(--line);
    box-shadow:0 1px 6px rgba(15,34,54,.06); }
  .site-nav-in { max-width:1060px; margin:0 auto; padding:9px 16px; display:flex; align-items:center;
    justify-content:space-between; gap:10px; }
  .sn-brand { font-weight:800; font-size:14.5px; color:var(--ink); text-decoration:none; letter-spacing:-.02em;
    display:flex; align-items:center; gap:7px; min-width:0; white-space:nowrap; }
  .sn-logo { display:inline-grid; place-items:center; width:24px; height:24px; border-radius:7px;
    background:var(--brand); color:#fff; font-size:13px; flex-shrink:0; }
  .sn-links { display:flex; gap:4px; flex-shrink:0; }
  .sn-links a { font-size:13px; font-weight:700; color:var(--ink-2); text-decoration:none;
    padding:6px 11px; border-radius:999px; white-space:nowrap; }
  .sn-links a.active { background:var(--brand); color:#fff; }
  .sn-links a:not(.active):hover { background:var(--surface-2); color:var(--ink); }
  /* lang visibility (계산기 index는 body.lang-en 토글에 따름, 그 외 페이지는 .k 기본 표시) */
  .e { display:none; }
  body.lang-en .site-nav .k, body.lang-en .site-footer .k, body.lang-en .modal-card .k, body.lang-en .footer-i18n .k { display:none; }
  body.lang-en .site-nav .e, body.lang-en .site-footer .e, body.lang-en .modal-card .e, body.lang-en .footer-i18n .e { display:inline; }
  /* ---- footer ---- */
  .site-footer { border-top:1px solid var(--line); background:var(--surface); margin-top:26px; }
  .sf-in { max-width:1060px; margin:0 auto; padding:16px; font-size:13px; color:var(--ink-2); }
  .sf-in a { color:var(--ink-2); text-decoration:none; }
  .sf-in a:hover { color:var(--brand-2); text-decoration:underline; }
  .sf-copy { margin-top:7px; font-size:12px; color:var(--ink-3); }
  /* ---- modal ---- */
  .modal-bg { position:fixed; inset:0; background:rgba(9,20,33,.55); z-index:100; display:flex;
    align-items:center; justify-content:center; padding:18px; }
  .modal-bg[hidden] { display:none; }
  .modal-card { background:var(--surface); color:var(--ink); border:1px solid var(--line); border-radius:16px;
    max-width:520px; width:100%; padding:20px 22px; position:relative; max-height:80vh; overflow:auto; }
  .modal-card h3 { margin:0 0 10px; font-size:16px; }
  .modal-card p { margin:0; font-size:13px; color:var(--ink-2); }
  .modal-x { position:absolute; top:10px; right:12px; border:none; background:var(--surface-2); color:var(--ink-2);
    width:28px; height:28px; border-radius:8px; cursor:pointer; font-size:13px; }
  @media (max-width:560px) {
    .sn-brand .k, .sn-brand .e { display:none; }
    .sn-links a { padding:6px 8px; font-size:12px; }
  }'''

ARTICLE_CSS = '''
  .page-wrap { max-width:860px; margin:0 auto; padding:18px 16px 8px; }
  .crumb { font-size:12px; color:var(--ink-3); margin-bottom:12px; }
  .crumb a { color:var(--ink-3); text-decoration:none; }
  .crumb a:hover { color:var(--brand-2); }
  .art-head { background:var(--surface); border:1px solid var(--line); border-radius:var(--radius); padding:20px 20px 16px;
    box-shadow:0 1px 3px rgba(15,34,54,.04); }
  .art-meta-row { display:flex; flex-wrap:wrap; align-items:center; gap:8px; margin-bottom:10px; }
  .chip { font-size:11px; font-weight:800; padding:3px 10px; border-radius:999px; }
  .chip-loading { background:#E3EEFB; color:#1B6EC2; }
  .chip-freight { background:#E0F5F2; color:#0D9488; }
  .chip-cost { background:#FDF0E0; color:#D97706; }
  .chip-law { background:#EFE9FB; color:#6D4BC3; }
  .art-no { font-size:12px; color:var(--ink-3); font-weight:700; }
  .art-date { font-size:12px; color:var(--ink-3); }
  .ad-toggle { margin-left:auto; font-size:12px; color:var(--ink-2); display:flex; align-items:center; gap:5px; cursor:pointer; }
  .ad-toggle input { accent-color:var(--brand); }
  .art-head h1 { font-size:18px; line-height:1.35; margin:2px 0 8px; letter-spacing:-.02em; }
  .art-head .kw { font-size:11px; color:var(--ink-3); background:var(--surface-2); padding:2px 8px; border-radius:6px; }
  .art-head .g-kws { display:flex; flex-wrap:wrap; gap:5px; }
  .art-desc { margin:0; font-size:13px; color:var(--ink-2); }
  /* TOC */
  .toc { background:var(--surface); border:1px solid var(--line); border-radius:var(--radius); padding:14px 18px; margin:14px 0; }
  .toc-tit { font-size:12px; font-weight:800; color:var(--ink-2); margin-bottom:6px; }
  .toc ol { margin:0; padding-left:0; list-style:none; font-size:13px; }
  .toc a { color:var(--ink-2); text-decoration:none; }
  .toc a:hover { color:var(--brand-2); text-decoration:underline; }
  /* article body */
  .art-body { background:var(--surface); border:1px solid var(--line); border-radius:var(--radius); padding:6px 20px 20px; margin-top:14px; }
  .art-sec { padding:14px 0 6px; border-bottom:1px dashed var(--line); }
  .art-sec:last-child { border-bottom:none; }
  .art-sec h2 { font-size:16px; margin:4px 0 10px; letter-spacing:-.02em; padding-left:10px; border-left:4px solid var(--brand); }
  .art-body h3 { font-size:14.5px; margin:14px 0 6px; }
  .art-body p, .art-body li { font-size:14.5px; color:var(--ink); }
  .art-body ul, .art-body ol { padding-left:20px; }
  .art-body li { margin-bottom:6px; }
  .art-body code { font-family:var(--mono); font-size:13px; background:var(--surface-2); padding:1px 6px; border-radius:6px; }
  pre { background:var(--surface-2); border:1px solid var(--line); border-radius:10px; padding:12px 14px; overflow-x:auto; }
  pre code { background:none; padding:0; font-size:13px; line-height:1.55; }
  .callout { background:var(--result-bg); border:1px solid var(--result-border); border-radius:12px; padding:12px 15px;
    font-size:13px; color:var(--ink); margin:10px 0 14px; }
  .tbl-wrap { overflow-x:auto; margin:10px 0 16px; border:1px solid var(--line); border-radius:10px; }
  table { border-collapse:collapse; width:100%; font-size:13px; min-width:520px; }
  th, td { border-bottom:1px solid var(--line); padding:7px 10px; text-align:left; vertical-align:top; }
  th { background:var(--surface-2); font-size:12px; color:var(--ink-2); white-space:nowrap; }
  tr:last-child td { border-bottom:none; }
  td:nth-child(n+2) { font-variant-numeric:tabular-nums; }
  /* FAQ */
  .faq { border:1px solid var(--line); border-radius:10px; margin-bottom:8px; background:var(--surface); }
  .faq summary { cursor:pointer; font-weight:700; font-size:13px; padding:11px 14px; list-style:none; }
  .faq summary::-webkit-details-marker { display:none; }
  .faq[open] summary { color:var(--brand); }
  .faq-a { padding:0 14px 12px; font-size:13px; color:var(--ink-2); }
  /* calculator CTA */
  .calc-cta-box { background:var(--result-bg); border:1.5px solid var(--result-border); border-radius:12px;
    padding:13px 15px; margin:12px 0 16px; }
  .calc-cta-tit { font-size:13px; font-weight:800; color:var(--brand); margin-bottom:9px; }
  .calc-cta { display:inline-block; margin:0 8px 8px 0; background:var(--brand); color:#fff; text-decoration:none;
    font-size:13px; font-weight:700; padding:8px 14px; border-radius:999px; }
  .calc-cta:hover { background:var(--brand-2); }
  /* ad slots */
  .ad-slot { border:1.5px dashed var(--line); border-radius:10px; background:var(--surface-2); color:var(--ink-3);
    text-align:center; padding:18px 12px; margin:16px 0; font-size:12px; }
  .ad-slot span { display:block; font-weight:800; letter-spacing:.06em; text-transform:uppercase; font-size:11px; }
  .ad-slot em { font-style:normal; font-size:11px; }
  body.no-ads .ad-slot { display:none; }
  /* related */
  .rel-sec h2, .pn-nav h2 { font-size:14.5px; margin:22px 0 10px; }
  .rel-grid { display:grid; grid-template-columns:repeat(3, 1fr); gap:10px; }
  .rel-card { background:var(--surface); border:1px solid var(--line); border-radius:12px; padding:11px 12px;
    text-decoration:none; display:flex; gap:9px; align-items:center; }
  .rel-card:hover { border-color:var(--brand-2); }
  .rel-no { font-family:var(--mono); font-weight:800; font-size:13px; color:var(--brand-2); }
  .rel-tit { display:flex; flex-direction:column; font-size:13px; color:var(--ink); min-width:0; }
  .rel-tit b { font-size:11px; color:var(--ink-3); font-weight:600; }
  @media (max-width:640px) { .rel-grid { grid-template-columns:1fr; } }
  /* prev/next */
  .pn-nav { display:flex; justify-content:space-between; gap:10px; margin:20px 0 0; }
  .pn { flex:1; background:var(--surface); border:1px solid var(--line); border-radius:12px; padding:10px 14px;
    text-decoration:none; color:var(--ink); min-width:0; }
  .pn.next { text-align:right; }
  .pn span { display:block; font-size:11px; color:var(--ink-3); }
  .pn b { font-size:13px; }
  .pn:hover { border-color:var(--brand-2); }'''

HUB_CSS = '''
  .page-wrap { max-width:1060px; margin:0 auto; padding:18px 16px 8px; }
  .hub-head { background:var(--surface); border:1px solid var(--line); border-radius:var(--radius); padding:22px 20px 18px; }
  .hub-head h1 { font-size:18px; margin:0 0 8px; letter-spacing:-.02em; }
  .hub-head p { margin:0; font-size:13px; color:var(--ink-2); }
  .hub-tools { display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin:16px 0 4px; }
  .chip-btn { border:1px solid var(--line); background:var(--surface); color:var(--ink-2); font-size:13px;
    font-weight:700; padding:7px 14px; border-radius:999px; cursor:pointer; }
  .chip-btn.active { background:var(--brand); border-color:var(--brand); color:#fff; }
  .hub-search { margin-left:auto; }
  .hub-search input { border:1px solid var(--line); border-radius:999px; padding:8px 14px; font-size:13px;
    width:210px; max-width:60vw; background:var(--surface); color:var(--ink); font-family:var(--sans); }
  .hub-search input:focus { outline:2px solid var(--brand-2); outline-offset:-1px; }
  .hub-grid { display:grid; grid-template-columns:repeat(3, 1fr); gap:12px; margin-top:14px; }
  @media (max-width:900px) { .hub-grid { grid-template-columns:repeat(2, 1fr); } }
  @media (max-width:620px) { .hub-grid { grid-template-columns:1fr; } .hub-search { margin-left:0; width:100%; } .hub-search input { width:100%; } }
  .g-card { display:flex; flex-direction:column; gap:7px; background:var(--surface); border:1px solid var(--line);
    border-radius:var(--radius); padding:15px 16px; text-decoration:none; color:var(--ink); min-height:150px; }
  .g-card:hover { border-color:var(--brand-2); box-shadow:0 2px 8px rgba(15,34,54,.07); }
  .g-card-top { display:flex; align-items:center; gap:7px; }
  .g-no { font-family:var(--mono); font-size:12px; font-weight:800; color:var(--brand-2); }
  .g-cat { font-size:11px; font-weight:800; padding:2px 9px; border-radius:999px; }
  .g-cat.loading { background:#E3EEFB; color:#1B6EC2; }
  .g-cat.freight { background:#E0F5F2; color:#0D9488; }
  .g-cat.cost { background:#FDF0E0; color:#D97706; }
  .g-cat.law { background:#EFE9FB; color:#6D4BC3; }
  .g-tit { font-size:14.5px; font-weight:800; line-height:1.4; letter-spacing:-.01em; }
  .g-desc { font-size:13px; color:var(--ink-2); line-height:1.5; flex:1; }
  .g-kws { display:flex; flex-wrap:wrap; gap:4px; }
  .g-kw { font-size:11px; color:var(--ink-3); background:var(--surface-2); padding:2px 7px; border-radius:6px; }
  .hub-note { background:var(--result-bg); border:1px solid var(--result-border); border-radius:12px;
    padding:13px 16px; font-size:13px; color:var(--ink-2); margin-top:18px; }
  .hub-note b { color:var(--ink); }'''

ABOUT_CSS = '''
  .page-wrap { max-width:860px; margin:0 auto; padding:18px 16px 8px; }
  .about-card { background:var(--surface); border:1px solid var(--line); border-radius:var(--radius); padding:20px 22px; margin-bottom:14px; }
  .about-card h2 { font-size:16px; margin:0 0 10px; padding-left:10px; border-left:4px solid var(--brand); }
  .about-card p, .about-card li { font-size:13px; color:var(--ink); }
  .about-card ul, .about-card ol { padding-left:20px; }
  .about-card code { font-family:var(--mono); font-size:13px; background:var(--surface-2); padding:1px 6px; border-radius:6px; }
  .about-hero h1 { font-size:18px; margin:0 0 8px; letter-spacing:-.02em; }
  .about-hero p { margin:0; color:var(--ink-2); font-size:13px; }
  .tbl-wrap { overflow-x:auto; margin:10px 0; border:1px solid var(--line); border-radius:10px; }
  table { border-collapse:collapse; width:100%; font-size:13px; min-width:460px; }
  th, td { border-bottom:1px solid var(--line); padding:7px 10px; text-align:left; vertical-align:top; }
  th { background:var(--surface-2); font-size:12px; color:var(--ink-2); white-space:nowrap; }
  tr:last-child td { border-bottom:none; }'''


# ---------------------------------------------------------------- article build
def calc_cta_box(calc_tabs):
    btns = ''.join(
        f'<a class="calc-cta" href="../index.html?tab={t}">▶ {inline(CALC_TAB_NAMES[t][0])} 탭에서 바로 해보기</a>'
        for t in calc_tabs if t in CALC_TAB_NAMES)
    return '<div class="calc-cta-box"><div class="calc-cta-tit">이 가이드의 계산, 계산기에서 그대로 확인하세요</div>' + btns + '</div>'


def build_article(num):
    g = GUIDES[num]
    meta = g['meta']
    slug = f"{num}-{g['slug']}"
    title = meta.get('title', '')
    desc = meta.get('description', '')
    keywords = meta.get('keywords', []) or []
    calc_tabs = [('cost' if t == 'import' else t) for t in (meta.get('calc_tabs', []) or [])]
    cat_key = GUIDE_CAT[num]
    cat_label = {k: v for k, v, e in CATS}[cat_key]
    # 기준일(base_date)은 고정, 이후 수정분은 갱신일(updated)로 따로 표시한다.
    updated = meta.get('updated', '')
    base_date = meta.get('base_date', '') or updated
    date_html = f'기준일 {base_date}'
    if updated and updated > base_date:
        date_html += f' · 갱신일 {updated}'

    lines = g['body'].split('\n')
    if lines and lines[0].startswith('# '):
        lines = lines[1:]
    sections, cur = [], (None, [])
    for ln in lines:
        if ln.startswith('## '):
            sections.append(cur)
            cur = (ln[3:].strip(), [])
        else:
            cur[1].append(ln)
    sections.append(cur)
    named = [s for s in sections if s[0]]
    last_named_idx = len(named) - 1

    toc = []
    body_html = []
    sec_count = len(named)
    mid_at = sec_count // 2
    sec_i = -1
    cta_done = False
    for h2, content in sections:
        if h2 is None:
            continue
        sec_i += 1
        anchor = 'sec-' + re.sub(r'[^a-z0-9가-힣]+', '-', h2.lower()).strip('-')
        parts = []
        if h2 == '계산기에서 바로 확인하기':
            parts.append(md_blocks_to_html(content))
            parts.append(calc_cta_box(calc_tabs))
            cta_done = True
        elif h2 == 'FAQ':
            parts.append(convert_faq(content))
        else:
            parts.append(md_blocks_to_html(content))
        if sec_i == last_named_idx and not cta_done:
            parts.append(calc_cta_box(calc_tabs))
        body_html.append(f'<section class="art-sec" id="{anchor}"><h2>{inline(h2)}</h2>' + '\n'.join(parts) + '</section>')
        if h2 != 'FAQ':
            toc.append(h2)
        if sec_i == 0:
            body_html.append(AD_SLOT)
        if sec_i + 1 == mid_at:
            body_html.append(AD_SLOT_MID)
    body_html.append(AD_SLOT)

    idx = GUIDE_FILES.index(slug)
    prev_slug = GUIDE_FILES[idx - 1] if idx > 0 else None
    next_slug = GUIDE_FILES[idx + 1] if idx < len(GUIDE_FILES) - 1 else None
    nav_prev = (f'<a class="pn prev" href="./{prev_slug}.html"><span>← 이전 글</span><b>{inline(gtitle(prev_slug[:2]))}</b></a>'
                if prev_slug else '<span></span>')
    nav_next = (f'<a class="pn next" href="./{next_slug}.html"><span>다음 글 →</span><b>{inline(gtitle(next_slug[:2]))}</b></a>'
                if next_slug else '<span></span>')

    toc_html = ''
    if toc:
        lis = ''.join('<li><a href="#' + 'sec-' + re.sub(r'[^a-z0-9가-힣]+', '-', t.lower()).strip('-') + f'">{inline(t)}</a></li>' for t in toc)
        toc_html = f'<nav class="toc"><div class="toc-tit">목차</div><ol>{lis}</ol></nav>'

    kw_tags = ''.join(f'<span class="kw">#{html.escape(k, quote=False)}</span>' for k in keywords[:6])
    related_html = ''
    for n2 in RELATED[num]:
        f2 = GUIDE_FILES[int(n2) - 1]
        related_html += (f'<a class="rel-card" href="./{f2}.html"><span class="rel-no">{n2}</span>'
                         f'<span class="rel-tit">{inline(gtitle(n2))}<b>{GUIDE_EN[n2]}</b></span></a>')

    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{html.escape(title, quote=True)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<meta name="keywords" content="{html.escape(', '.join(keywords), quote=True)}">
<style>
{SITE_CSS}
{ARTICLE_CSS}
</style>
</head>
<body>
{site_nav('guides')}
<div class="page-wrap">
  <nav class="crumb"><a href="../index.html">홈</a> › <a href="./index.html">실무 가이드</a> › <span>{inline(gtitle(num))}</span></nav>
  <header class="art-head">
    <div class="art-meta-row">
      <span class="chip chip-{cat_key}">{cat_label}</span>
      <span class="art-no">가이드 {num}</span>
      <span class="art-date">{date_html}</span>
      <label class="ad-toggle"><input type="checkbox" id="ad_toggle" checked onchange="document.body.classList.toggle('no-ads', !this.checked)"> 광고 슬롯 미리보기</label>
    </div>
    <h1>{inline(title)}</h1>
    <p class="art-desc">{inline(desc)}</p>
    <div class="g-kws" style="margin-top:9px">{kw_tags}</div>
  </header>
  {AD_SLOT_TOP}
  <main class="art-body">
  {toc_html}
  {chr(10).join(body_html)}
  </main>
  <section class="rel-sec">
    <h2>같이 보면 좋은 글</h2>
    <div class="rel-grid">{related_html}</div>
  </section>
  <nav class="pn-nav">{nav_prev}{nav_next}</nav>
</div>
{site_footer('guides')}
</body>
</html>'''


# ---------------------------------------------------------------- hub
def build_hub():
    cards = ''
    for num, slug in ((f[:2], f) for f in GUIDE_FILES):
        meta = GUIDES[num]['meta']
        cat = GUIDE_CAT[num]
        cat_label = {k: v for k, v, e in CATS}[cat]
        kws = ' '.join(html.escape(k, quote=False).lower() for k in (meta.get('keywords', []) or []))
        kw_tags = ''.join(f'<span class="g-kw">#{html.escape(k, quote=False)}</span>' for k in (meta.get('keywords', []) or [])[:4])
        tabs = ', '.join(CALC_TAB_NAMES[t][0] for t in [('cost' if x == 'import' else x) for x in (meta.get('calc_tabs', []) or [])] if t in CALC_TAB_NAMES)
        cards += f'''<a class="g-card" href="./{slug}.html" data-cat="{cat}" data-search="{html.escape(meta.get('title',''), quote=True)} {kws} {html.escape(meta.get('description',''), quote=True)}">
  <div class="g-card-top"><span class="g-no">{num}</span><span class="g-cat {cat}">{cat_label}</span></div>
  <div class="g-tit">{inline(gtitle(num))}</div>
  <div class="g-desc">{inline(meta.get('description', ''))}</div>
  <div class="g-kws">{kw_tags}</div>
  <div class="g-tab" style="font-size:11px;color:var(--ink-3)">연동 탭 · {inline(tabs)}</div>
</a>'''

    chips = ''.join(f'<button type="button" class="chip-btn{" active" if k == "all" else ""}" data-cat="{k}">{v}</button>'
                    for k, v, e in CATS)
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>물류·관세 실무 해설 가이드 18편 | 물류·관세 실무 계산기</title>
<meta name="description" content="팔렛트 적재, 컨테이너 CBM, 항공/LCL, 인코텀즈, 수입·수출원가, 안전운임, HS분류, ISPM-15, 고시환율, FTA 원산지결정, 관세법·UCP 600·해상보험 등 무역 규범까지 실무자를 위한 해설 가이드 18편.">
<style>
{SITE_CSS}
{HUB_CSS}
</style>
</head>
<body>
{site_nav('guides')}
<div class="page-wrap">
  <header class="hub-head">
    <h1>물류·관세 실무 해설 가이드 18편</h1>
    <p>단순 용어 설명이 아니라 <b>실무자가 검색해서 바로 숫자에 대입할 수 있는 공식·표·사례</b> 중심으로 정리했습니다. 모든 수치는 계산기 내장 데이터(관세청 고시환율 2026-12-20~26 · 2026.11 안전운임 고시 · HS 프리셋 300품목)와 맞춰져 있고, 글 끝의 버튼에서 해당 계산기 탭으로 바로 이동합니다.</p>
    <div class="hub-tools">
      {chips}
      <span class="hub-search"><input type="search" id="hub_q" placeholder="키워드 검색 (예: 리퍼, 인코텀즈, 부가세)" aria-label="가이드 검색"></span>
    </div>
  </header>
  <div class="hub-grid" id="hub_grid">{cards}</div>
  <div class="hub-note"><b>기준 시점</b> 2026-12-20 · <b>근거 데이터</b> 관세청 고시환율(USD 1,337.88 · EUR 1,436.60 · JPY 827.09/100엔 · CNY 199.60), 국토교통부고시 제2026-595호(2026.11.01 시행) 안전운임, HS 프리셋 300품목 · FTAPASS PSR 251개 HS6 · 협정세율 2026/2027(시행령 별표) · 보완적 규정 21개 협정(2026-12-20 조회) · 무역 규범(14~18편)은 관세법 현행본과 2026-12-22 공포 개정법, 각 규칙·협약 원문과 공식 해설(2026-12-26 대조). 발행 전 실무 검수와 최신 고시·세율 확인이 필요한 초안입니다.</div>
</div>
{site_footer('guides')}
<script>
(function(){{
  var q = document.getElementById('hub_q');
  var chips = document.querySelectorAll('.chip-btn');
  var cards = document.querySelectorAll('#hub_grid .g-card');
  var cur = 'all';
  function apply() {{
    var kw = (q.value || '').trim().toLowerCase();
    cards.forEach(function (c) {{
      var okCat = (cur === 'all') || (c.getAttribute('data-cat') === cur);
      var okKw = !kw || (c.getAttribute('data-search') || '').toLowerCase().indexOf(kw) >= 0;
      c.style.display = (okCat && okKw) ? '' : 'none';
    }});
  }}
  chips.forEach(function (b) {{
    b.addEventListener('click', function () {{
      chips.forEach(function (x) {{ x.classList.remove('active'); }});
      b.classList.add('active');
      cur = b.getAttribute('data-cat');
      apply();
    }});
  }});
  q.addEventListener('input', apply);
}})();
</script>
</body>
</html>'''


# ---------------------------------------------------------------- about
def build_about():
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>소개·이용안내 | 물류·관세 실무 계산기</title>
<meta name="description" content="물류·관세 실무 계산기의 소개, 데이터 기준(관세청 고시환율·2026.11 안전운임 고시), 이용안내, 면책조항, 개인정보처리방침.">
<style>
{SITE_CSS}
{ABOUT_CSS}
</style>
</head>
<body>
{site_nav('about')}
<div class="page-wrap">
  <header class="about-card about-hero">
    <h1>물류·관세 실무 계산기 <span style="font-size:12px;color:var(--ink-3)">v7.3</span></h1>
    <p>물류·SCM·무역·관세 실무에서 매번 손으로 계산하던 숫자 — 팔렛트 적재 수량, 컨테이너 CBM, 항공 부피중량, 수입·수출원가, 화물 안전운임, 컨테이너 D&amp;D, 수출 반입규칙(선반입권 vs ODCY) — 를 한 화면에서 계산하고 2D·3D로 적재를 미리 보는 실무용 웹 계산기입니다. 계산 결과는 PDF 산출서와 엑셀(.xls)로 저장할 수 있고, 필요정보 요청서(IMP-REQ·EXP-REQ) 양식도 함께 제공합니다.</p>
  </header>

  <section class="about-card">
    <h2>무엇을 할 수 있나요</h2>
    <ul>
      <li><b>1. 팔렛트</b> — 박스 외경·수량·팔렛트 규격(1100×1100, 1200×1000, 48"×40", EPAL)별 1단 배열·단수·필요 PLT·총고 계산, 최대 3종 층별 혼적 지원</li>
      <li><b>2. 컨테이너</b> — 6종 컨테이너 내경·용적 기준 팔렛트/까대기 적재 계산(까대기 최대 적재 · 규격별 필요 대수 비교 포함), 리퍼 냉기유로(Red Line) 반영, 컨테이너당 운임 → 수입·수출원가 연동</li>
      <li><b>3. 항공/LCL</b> — 항공 청구중량(C/W, CBM×166.67)과 해상 LCL W/M(max(CBM, 톤)·최소 1 R/T) 비교</li>
      <li><b>4. VGM</b> — SOLAS Method 2 검증총중량(VGM)과 Max Gross·Max Payload·도로 과적 판정 (EN 모드 US DOT 80,000 lb 기준)</li>
      <li><b>5. 안전운임</b> — 2026.11 고시 화물자동차 안전운임(라운드·편도·의왕ICD), 제22조 할증, 2곳 작업(투도어) 가산 → 수입·수출원가 연동</li>
      <li><b>6. D&amp;D</b> — 수입 컨테이너 D&amp;D(DEM/DET 구간 요율·Free Time·보세창고 보관료·터미널 경과보관료) · 수출 터미널 반입규칙(터미널별 반입 허용일수 · 선반입권 vs 외부 ODCY/OFCY 비용·수출 DET 연계 비교)</li>
      <li><b>7. 원산지결정</b> — 세번변경(CTC)·가공공정(SP)·부가가치(RVC) 중 품목별 기준에 맞춰 판정, FTAPASS PSR(251개 HS6 × 21개 협정), 협정별 보완적 규정(직접운송·누적·미소기준), 2026 실행세율 vs 2027 예정 협정세율 비교, 결정 관세율 → 수입·수출원가 연동</li>
      <li><b>수입원가</b> — CIF 과세가격 → 관세·부가세·통관수수료·내륙비까지 도착원가 산출</li>
      <li><b>수출원가</b> — EXW~DDP 인코텀즈별 원가 쌓기, Markup/Margin/목표단가 역산, 관세환급 예상치(간이정액·개별 자동 선택) 차감</li>
    </ul>
  </section>

  <section class="about-card">
    <h2>데이터 기준</h2>
    <div class="tbl-wrap"><table>
      <thead><tr><th>항목</th><th>기준</th></tr></thead>
      <tbody>
        <tr><td>관세청 고시환율</td><td>2026-12-20~12-26 주간 고시 (USD 1,337.88 · EUR 1,436.60 · JPY 827.09/100엔 · CNY 199.60) — 계산기 내 잠금값, 운임 USD는 +2원</td></tr>
        <tr><td>화물자동차 안전운임</td><td>국토교통부고시 제2026-595호 (2026.11.01 시행), 전국 249개 시군구 중앙값 내장</td></tr>
        <tr><td>HS 프리셋 · FTA PSR</td><td>식품·가공품 중심 300품목 (HSK 10자리, 기본관세율·부가세 포함) · FTAPASS PSR 251개 HS6 × 한국 FTA 21개 협정 (2026-12-20 조회)</td></tr>
        <tr><td>FTA 협정세율 · 보완적 규정</td><td>2026 실행세율·2027 예정 협정세율: FTA관세특례법 시행령 별표 엑셀 원본 284개 HSK × 21개 협정 (2026-12-20 조회) · 직접운송·누적·미소기준: 관세청 FTA 포털 «FTA 한눈에 보기» 21개 협정 (2026-12-20 조회)</td></tr>
        <tr><td>무역 규범</td><td>관세법(2026-10-02 시행본 · 2026-12-22 공포 개정법), UCP 600, 인코텀즈 2020, CISG, 영국 해상보험법(MIA 1906), 협회적하약관(ICC 2009), 요크-앤트워프 규칙 2016, 바르샤바·몬트리올 협약, 상법 해상·항공편 (2026-12-26 대조) — 가이드 14~18편</td></tr>
        <tr><td>기타</td><td>ISPM-15(농림축산검역본부 고시 제2024-57호), IATA 1:6,000 규칙 등 — 각 계산 결과의 근거는 실무 가이드 18편에 정리</td></tr>
      </tbody>
    </table></div>
  </section>

  <section class="about-card">
    <h2>이용안내</h2>
    <ul>
      <li>입력값은 브라우저에 자동 저장되어 다음 방문에도 유지됩니다(기기·브라우저별로 별도 저장).</li>
      <li>계산 결과는 <code>PDF 산출서</code>·<code>엑셀(.xls)</code>로 저장하거나, 수입원가·수출원가 탭의 <code>필요정보 요청서</code>로 공급사·포워더에 보낼 항목을 정리해 발송할 수 있습니다.</li>
      <li>헤더의 <b>한국어 | EN</b> 버튼 또는 주소 <code>?lang=en</code>으로 영문 모드를 쓸 수 있습니다(영문 모드에서는 국내 전용인 5. 안전운임 탭이 숨겨지고, <b>in·lb / cm·kg</b> 단위 전환 버튼이 표시됩니다).</li>
      <li>실무 해설은 <a href="./guides/index.html">가이드 18편</a>에서 읽을 수 있고, 각 글에서 계산기 탭으로 바로 이동합니다.</li>
    </ul>
  </section>

  <section class="about-card">
    <h2>면책조항</h2>
    <p>본 계산기와 가이드는 참고용이며, 계산 결과는 입력값과 게시 시점의 기준 데이터에 따릅니다. 실제 거래·통관·계약 전에는 관세청·국토교통부·선사·포워더의 최신 공고와 공식 세율로 반드시 재확인하시기 바랍니다. 계산 결과의 사용에 따른 손실·분쟁에 대해 제작자는 책임을 지지 않습니다.</p>
  </section>

  <section class="about-card">
    <h2>개인정보처리방침</h2>
    <p>계산기에 입력한 치수·단가·회사명 등의 값은 사용 중인 브라우저의 로컬 저장소(localStorage·sessionStorage)에만 저장되며, 서버로 전송되거나 수집되지 않습니다. 단, 의견개진 코너에서 직접 보낸 의견(유형·관련 탭·버전·브라우저 정보 포함)은 검토를 위해 GitHub 비공개 저장소에 보관되며, 운영자 승인 시 GitHub 공개 이슈로 게시됩니다. 본 사이트는 별도의 접속 기록 수집·쿠키 추적 도구를 사용하지 않습니다.</p>
  </section>
</div>
{site_footer('about')}
</body>
</html>'''


# ---------------------------------------------------------------- calc index
def build_calc_index():
    with open(SRC_CALC, encoding='utf-8') as f:
        src = f.read()
    assert src.count('<body>') == 1 and src.count('</body>') == 1

    guide_meta_js = ',\n'.join(
        f'"{f[:2]}":{{t:{json.dumps(gtitle(f[:2]), ensure_ascii=False)}, e:{json.dumps(GUIDE_EN[f[:2]])}}}' for f in GUIDE_FILES)

    inject_css = '''
  /* ---- PoC site (nav / related guides / footer) ---- */
  .site-nav { position:sticky; top:0; z-index:60; background:var(--surface); border-bottom:1px solid var(--line);
    box-shadow:0 1px 6px rgba(15,34,54,.06); margin:-14px -14px 12px; padding:0 14px; }
  .site-nav-in { max-width:1032px; margin:0 auto; padding:9px 0; display:flex; align-items:center;
    justify-content:space-between; gap:10px; }
  .sn-brand { font-weight:800; font-size:14.5px; color:var(--ink); text-decoration:none; letter-spacing:-.02em;
    display:flex; align-items:center; gap:7px; min-width:0; white-space:nowrap; }
  .sn-logo { display:inline-grid; place-items:center; width:24px; height:24px; border-radius:7px;
    background:var(--brand); color:#fff; font-size:13px; flex-shrink:0; }
  .sn-links { display:flex; gap:4px; flex-shrink:0; }
  .sn-links a { font-size:13px; font-weight:700; color:var(--ink-2); text-decoration:none;
    padding:6px 11px; border-radius:999px; white-space:nowrap; cursor:pointer; }
  .sn-links a.active { background:var(--brand); color:#fff; }
  .sn-links a:not(.active):hover { background:var(--surface-2); color:var(--ink); }
  .related-guides { background:var(--surface); border:1px solid var(--line); border-radius:var(--radius);
    padding:15px 16px; margin-top:12px; box-shadow:0 1px 3px rgba(15,34,54,.04); }
  .rg-tit { font-size:13px; font-weight:800; margin-bottom:3px; letter-spacing:-.01em; }
  .rg-sub { font-size:12px; color:var(--ink-3); margin-bottom:10px; }
  .rg-grid { display:grid; grid-template-columns:repeat(3, 1fr); gap:8px; }
  @media (max-width:720px) { .rg-grid { grid-template-columns:1fr; } }
  .rg-card { display:flex; align-items:center; gap:9px; background:var(--surface-2); border:1px solid var(--line);
    border-radius:11px; padding:10px 12px; text-decoration:none; min-width:0; }
  .rg-card:hover { border-color:var(--brand-2); }
  .rg-no { font-family:var(--mono); font-weight:800; font-size:13px; color:var(--brand-2); flex-shrink:0; }
  .rg-t { display:flex; flex-direction:column; min-width:0; }
  .rg-t b { font-size:13px; color:var(--ink); line-height:1.35; }
  .rg-t span { font-size:11px; color:var(--ink-3); }
  .site-footer { border-top:1px solid var(--line); background:var(--surface); border-radius:var(--radius);
    padding:13px 16px; margin-top:12px; font-size:13px; color:var(--ink-2); text-align:center; }
  .site-footer a { color:var(--ink-2); text-decoration:none; }
  .site-footer a:hover { color:var(--brand-2); text-decoration:underline; }
  .modal-bg { position:fixed; inset:0; background:rgba(9,20,33,.55); z-index:200; display:flex;
    align-items:center; justify-content:center; padding:18px; }
  .modal-bg[hidden] { display:none; }
  .modal-card { background:var(--surface); color:var(--ink); border:1px solid var(--line); border-radius:16px;
    max-width:520px; width:100%; padding:20px 22px; position:relative; max-height:80vh; overflow:auto; }
  .modal-card h3 { margin:0 0 10px; font-size:16px; }
  .modal-card p { margin:0; font-size:13px; color:var(--ink-2); }
  .modal-x { position:absolute; top:10px; right:12px; border:none; background:var(--surface-2); color:var(--ink-2);
    width:28px; height:28px; border-radius:8px; cursor:pointer; font-size:13px; }
  .e { display:none; }
  body.lang-en .site-nav .k, body.lang-en .site-footer .k, body.lang-en .modal-card .k,
  body.lang-en .rg-t b .k { display:none; }
  body.lang-en .site-nav .e, body.lang-en .site-footer .e, body.lang-en .modal-card .e { display:inline; }
  @media (max-width:560px) {
    .sn-brand .k, .sn-brand .e { display:none; }
    .sn-links a { padding:6px 7px; font-size:12px; }
  }
'''

    nav_html = f'''<nav class="site-nav">
  <div class="site-nav-in">
    <a class="sn-brand" href="./index.html"><span class="sn-logo">▦</span><span class="k">물류·관세 실무 계산기</span><span class="e">Logistics &amp; Customs Calculator</span></a>
    <div class="sn-links">
      <a href="./index.html" class="sn-calc active"><span class="k">계산기</span><span class="e">Calculator</span></a>
      <a href="./guides/index.html" class="sn-guides"><span class="k">실무 가이드(18)</span><span class="e">Guides (18)</span></a>
      <a href="./about.html" class="sn-about"><span class="k">소개·이용안내</span><span class="e">About</span></a>
    </div>
  </div>
</nav>'''

    related_html = '''<section class="related-guides" id="related_guides" aria-live="polite">
  <div class="rg-tit"><span class="k">현재 탭과 관련된 실무 해설</span><span class="e">Related practical guides</span></div>
  <div class="rg-sub"><span class="k">탭을 바꾸면 관련 글도 바뀝니다.</span><span class="e">Cards follow the active tab.</span></div>
  <div class="rg-grid" id="rg_grid"></div>
</section>'''

    footer_html = '''<footer class="site-footer">
  <a href="./about.html"><span class="k">소개·이용안내</span><span class="e">About</span></a> ·
  <a href="#" data-modal="disc"><span class="k">면책조항</span><span class="e">Disclaimer</span></a> ·
  <a href="#" data-modal="priv"><span class="k">개인정보처리방침</span><span class="e">Privacy</span></a>
</footer>''' + MODALS

    inject_js = f'''<script>
/* ---- PoC site integration: URL ?lang= / ?tab=, 관련 가이드 카드, 모달 ---- */
(function () {{
  var LC_GUIDES = {{
{guide_meta_js}
  }};
  var LC_TAB_GUIDES = {{
    pallet: ['01', '02', '09'],
    container: ['01', '02', '11'],
    lcl: ['02', '03', '11', '16', '17', '18'],
    vgm: ['02', '07', '11'],
    freight: ['07', '09', '12'],
    surcharge: ['04', '06', '12'],
    fta: ['05', '08', '13'],
    cost: ['05', '10', '13', '14', '16', '17'],
    export: ['04', '06', '10', '15', '16', '17']
  }};
  var LC_SLUGS = {{ '01': '{GUIDE_FILES[0]}', '02': '{GUIDE_FILES[1]}', '03': '{GUIDE_FILES[2]}', '04': '{GUIDE_FILES[3]}', '05': '{GUIDE_FILES[4]}', '06': '{GUIDE_FILES[5]}', '07': '{GUIDE_FILES[6]}', '08': '{GUIDE_FILES[7]}', '09': '{GUIDE_FILES[8]}', '10': '{GUIDE_FILES[9]}', '11': '{GUIDE_FILES[10]}', '12': '{GUIDE_FILES[11]}', '13': '{GUIDE_FILES[12]}', '14': '{GUIDE_FILES[13]}', '15': '{GUIDE_FILES[14]}', '16': '{GUIDE_FILES[15]}', '17': '{GUIDE_FILES[16]}', '18': '{GUIDE_FILES[17]}' }};
  var LC_TAB_LABEL = {{ pallet: ['1. 팔렛트', 'Pallet'], container: ['2. 컨테이너', 'Container'], lcl: ['3. 항공/LCL', 'Air/LCL'], vgm: ['4. VGM', 'VGM'], freight: ['5. 안전운임', 'Trucking'], surcharge: ['6. D&D', 'D&D'], fta: ['7. 원산지결정', '7. Origin'], cost: ['수입원가', 'Import Cost'], export: ['수출원가', 'Export Price'] }};

  function updateRelatedGuides() {{
    var grid = document.getElementById('rg_grid');
    if (!grid) return;
    var tab = (typeof getActiveTabName === 'function') ? getActiveTabName() : 'pallet';
    var en = (typeof isEn === 'function') && isEn();
    var label = (LC_TAB_LABEL[tab] || [tab, tab])[en ? 1 : 0];
    var html = '';
    /* 카드는 항상 가이드 번호 오름차순으로 표시한다 */
    (LC_TAB_GUIDES[tab] || []).slice().sort().forEach(function (no) {{
      var g = LC_GUIDES[no];
      if (!g) return;
      html += '<a class="rg-card" href="guides/' + LC_SLUGS[no] + '.html">' +
        '<span class="rg-no">' + no + '</span>' +
        '<span class="rg-t"><b>' + (en ? g.e : g.t) + '</b><span>' + (en ? 'Linked tab · ' + label : label + ' 탭 연동') + '</span></span></a>';
    }});
    grid.innerHTML = html;
  }}

  /* URL 쿼리: ?lang=ko|en 시작 언어, ?tab= 시작 탭 */
  try {{
    var qp = new URLSearchParams(location.search);
    var ql = qp.get('lang');
    if (ql === 'en' || ql === 'ko') {{
      try {{ sessionStorage.setItem('lc_lang_v1', ql); }} catch (e) {{}}
      if (currentLang !== ql) {{ currentLang = ql; }}
      if (typeof applyLanguage === 'function') applyLanguage(true);
    }}
    var qt = qp.get('tab');
    if (qt && Object.keys(LC_TAB_GUIDES).indexOf(qt) >= 0 && typeof setTab === 'function') {{
      if (typeof isEn === 'function' && isEn() && qt === 'freight') qt = 'pallet';
      setTab(qt);
    }}
    /* 탭·언어 전환 시 관련 가이드 카드 갱신 */
    if (typeof setTab === 'function') {{
      var __setTab = setTab;
      setTab = function (n) {{ __setTab(n); try {{ updateRelatedGuides(); }} catch (e) {{}} }};
      document.querySelectorAll('.tab-btn').forEach(function (b) {{
        b.addEventListener('click', function () {{ try {{ updateRelatedGuides(); }} catch (e) {{}} }});
      }});
    }}
    if (typeof applyLanguage === 'function') {{
      var __ap = applyLanguage;
      applyLanguage = function (r) {{ __ap(r); try {{ updateRelatedGuides(); }} catch (e) {{}} }};
    }}
    /* 웹(정적 사이트) 전용: 메일 버튼을 mailto 링크로 동작시킨다 */
    if (typeof updateFeedbackLinks === 'function') {{
      var __ufl = updateFeedbackLinks;
      updateFeedbackLinks = function () {{
        __ufl();
        var a = document.getElementById('fb_mail_btn');
        if (a && a.tagName === 'A') a.setAttribute('href', feedbackMailURL());
      }};
      try {{ updateFeedbackLinks(); }} catch (e) {{}}
    }}
    updateRelatedGuides();
  }} catch (e) {{ console.warn('poc integration', e); }}

  /* 웹 전용 메일 링크 클릭: 메시지가 비어 있으면 이동을 막고 안내한다 */
  window.onFeedbackMailLinkClick = function (ev) {{
    try {{
      updateFeedbackLinks();
      if (!feedbackMessage()) {{
        showFeedbackEmpty();
        if (ev) ev.preventDefault();
        return false;
      }}
      setFeedbackStatus('fb.statusMailReady', 'ok');
    }} catch (e) {{}}
    return true;
  }};

  /* 푸터 모달 */
  document.addEventListener('click', function (e) {{
    var opener = e.target.closest('[data-modal]');
    if (opener) {{
      e.preventDefault();
      var m = document.getElementById('modal_' + opener.getAttribute('data-modal'));
      if (m) m.hidden = false;
      return;
    }}
    if (e.target.closest('[data-close]')) {{
      var bg = e.target.closest('.modal-bg');
      if (bg) bg.hidden = true;
      return;
    }}
    if (e.target.classList && e.target.classList.contains('modal-bg')) e.target.hidden = true;
  }});
}})();
</script>'''

    out = src.replace('</style>', inject_css + '</style>', 1)
    out = out.replace('<body>\n', '<body>\n\n' + nav_html + '\n', 1)
    fb_card = '<section class="fb-card" id="fb_card"'
    assert out.count(fb_card) == 1
    out = out.replace(fb_card, related_html + '\n\n' + fb_card, 1)
    # 의견개진 중계 서버: 웹 빌드에만 주소·Turnstile 키를 넣는다 (미니앱 화면은 출처가 달라 사용하지 않음)
    if FB_RELAY_URL:
        relay_src = "const FB_RELAY_URL = '';"
        assert out.count(relay_src) == 1
        out = out.replace(relay_src, f"const FB_RELAY_URL = '{FB_RELAY_URL}';", 1)
        ts_src = "const FB_TURNSTILE_SITEKEY = '';"
        assert out.count(ts_src) == 1
        out = out.replace(ts_src, f"const FB_TURNSTILE_SITEKEY = '{FB_TURNSTILE_SITEKEY}';", 1)
    out = out.replace('<div class="made-by">', footer_html + '\n\n<div class="made-by">', 1)
    # 웹 정적 환경에서는 메일 버튼을 실제 mailto 링크로 내보낸다(미니앱 화면은 mailto를 열지 못함)
    mail_btn = '<button type="button" class="fb-btn primary" id="fb_mail_btn" onclick="openFeedbackMail()" data-i18n="fb.btnMail">메일로 보내기</button>'
    mail_link = '<a class="fb-btn primary" id="fb_mail_btn" href="mailto:seserea2@naver.com" onclick="return onFeedbackMailLinkClick(event)" data-i18n="fb.btnMail">메일로 보내기</a>'
    assert out.count(mail_btn) == 1
    out = out.replace(mail_btn, mail_link, 1)
    out = out.replace('</body>', inject_js + '\n</body>', 1)
    return out


# ---------------------------------------------------------------- main
def inject_seo_head(html_str, rel_path):
    base = 'https://yeoni-sh.github.io'
    canon = f'{base}/{rel_path}' if rel_path != 'index.html' else f'{base}/'
    seo = f'<link rel="canonical" href="{canon}">\n<meta property="og:image" content="{base}/og-cover.svg">\n'
    return html_str.replace('</head>', seo + '</head>', 1)


def write_seo_assets():
    base = 'https://yeoni-sh.github.io'
    with open(os.path.join(OUT, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write(f'User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n')
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0F2236"/>
      <stop offset="100%" stop-color="#1E3A5F"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="630" fill="url(#bg)"/>
  <rect x="64" y="64" width="1072" height="502" rx="28" fill="rgba(255,255,255,0.06)" stroke="rgba(255,255,255,0.16)"/>
  <text x="110" y="190" fill="#5EEAD4" font-family="Pretendard, -apple-system, sans-serif" font-size="28" font-weight="700">LOGISTICS &amp; CUSTOMS TOOLKIT · v7.3</text>
  <text x="110" y="295" fill="#FFFFFF" font-family="Pretendard, -apple-system, sans-serif" font-size="64" font-weight="800">물류·관세 실무 계산기</text>
  <text x="110" y="375" fill="#CBD5E1" font-family="Pretendard, -apple-system, sans-serif" font-size="30" font-weight="500">팔렛트 · 컨테이너 · 항공/LCL · VGM · 안전운임 · D&amp;D · 원산지결정 · 수출입원가</text>
  <text x="110" y="470" fill="#94A3B8" font-family="Pretendard, -apple-system, sans-serif" font-size="24">HS 300품목 · 관세청 FTAPASS PSR · 고시환율 · 실무 가이드 18편</text>
</svg>'''
    with open(os.path.join(OUT, 'og-cover.svg'), 'w', encoding='utf-8') as f:
        f.write(svg)
    urls = ['index.html', 'about.html', 'guides/index.html'] + [f'guides/{g}.html' for g in GUIDE_FILES]
    items = []
    for u in urls:
        loc = f'{base}/' if u == 'index.html' else f'{base}/{u}'
        prio = '1.0' if u == 'index.html' else ('0.8' if u.startswith('guides/') else '0.6')
        items.append(f'  <url><loc>{loc}</loc><lastmod>2026-12-20</lastmod><priority>{prio}</priority></url>')
    with open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(items) + '\n</urlset>\n')


def main():
    load_guides()
    os.makedirs(os.path.join(OUT, 'guides'), exist_ok=True)

    with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(inject_seo_head(build_calc_index(), 'index.html'))
    with open(os.path.join(OUT, 'guides', 'index.html'), 'w', encoding='utf-8') as f:
        f.write(inject_seo_head(build_hub(), 'guides/index.html'))
    with open(os.path.join(OUT, 'about.html'), 'w', encoding='utf-8') as f:
        f.write(inject_seo_head(build_about(), 'about.html'))
    for f in GUIDE_FILES:
        num = f[:2]
        rel = f'guides/{f}.html'
        with open(os.path.join(OUT, 'guides', f + '.html'), 'w', encoding='utf-8') as fh:
            fh.write(inject_seo_head(build_article(num), rel))
    write_seo_assets()
    print('built:', OUT)
    for f in ['index.html', 'about.html', 'robots.txt', 'sitemap.xml', 'og-cover.svg'] + ['guides/index.html'] + [f'guides/{g}.html' for g in GUIDE_FILES]:
        p = os.path.join(OUT, f)
        print(f'  {f}: {os.path.getsize(p)} bytes')


if __name__ == '__main__':
    main()
