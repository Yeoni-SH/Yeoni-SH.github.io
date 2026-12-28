# -*- coding: utf-8 -*-
"""
면책조항 · 개인정보처리방침(privacy.html) · 문의(contact.html) · 없는 주소 안내(404.html) 본문 — 한국어와 영문.
build_en.py가 소개 페이지의 화면 틀(CSS · 상단 메뉴 · 푸터)에 넣어 페이지로 만든다.
두 언어의 내용은 항상 같게 고치고, 고친 날에는 PRIVACY_DATE도 바꾼다.
"""

from site_config import PRIVACY_OFFICER_KO, PRIVACY_OFFICER_EN

PRIVACY_DATE = '2026-12-28'

GOOGLE_ADS = 'https://policies.google.com/technologies/ads'
GOOGLE_PARTNER = 'https://policies.google.com/technologies/partner-sites'
ADS_SETTINGS = 'https://adssettings.google.com'
ABOUT_ADS = 'https://www.aboutads.info/choices/'
GITHUB_PRIVACY = 'https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement'
STATS_PRIVACY = 'https://www.goatcounter.com/privacy'
CLOUDFLARE_PRIVACY = 'https://www.cloudflare.com/privacypolicy/'
GOOGLE_PRIVACY = 'https://policies.google.com/privacy'


def ext(url, label):
    return f'<a href="{url}" target="_blank" rel="noopener noreferrer">{label}</a>'


def card(title, body, cid=''):
    attr = f' id="{cid}"' if cid else ''
    return f'''  <section class="about-card"{attr}>
    <h2>{title}</h2>
{body}
  </section>'''


def hero(title, text):
    return f'''  <header class="about-card about-hero">
    <h1>{title}</h1>
    <p>{text}</p>
  </header>'''


def items(*rows):
    return '    <ul>\n' + '\n'.join(f'      <li>{r}</li>' for r in rows) + '\n    </ul>'


def table(head, rows):
    """항목이 많은 표. 휴대폰에서는 표 안에서만 옆으로 넘긴다."""
    th = ''.join(f'<th>{h}</th>' for h in head)
    body = '\n'.join('        <tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return (f'    <div class="tbl-wrap"><table style="min-width:760px">\n      <thead><tr>{th}</tr></thead>\n'
            f'      <tbody>\n{body}\n      </tbody>\n    </table></div>')


def stats_switch(label, on, off, turn_off, turn_on, note, blocked):
    """방문 통계 끄기·켜기 버튼. GoatCounter count.js가 읽는 localStorage 값(skipgc = 't')을 그대로 쓴다.
    id를 toggle-goatcounter로 두지 않는다. count.js는 주소 끝이 #toggle-goatcounter이면 열 때마다 설정을 뒤집는다."""
    return f'''
    <div id="stats_opt" style="margin-top:12px;scroll-margin-top:80px">
      <p>{label}: <b id="stats_state" aria-live="polite">{on}</b></p>
      <button type="button" id="stats_btn" style="{BTN};margin-top:4px;border:0;font-family:inherit;cursor:pointer">{turn_off}</button>
      <p style="margin-top:8px">{note}</p>
    </div>
    <script>
    (function () {{
      var state = document.getElementById('stats_state'), btn = document.getElementById('stats_btn');
      function isOff() {{ return localStorage.getItem('skipgc') === 't'; }}
      function show() {{
        state.textContent = isOff() ? '{off}' : '{on}';
        btn.textContent = isOff() ? '{turn_on}' : '{turn_off}';
      }}
      function blocked() {{ state.textContent = '{blocked}'; btn.hidden = true; }}
      btn.addEventListener('click', function () {{
        try {{
          if (isOff()) localStorage.removeItem('skipgc'); else localStorage.setItem('skipgc', 't');
          show();
        }} catch (e) {{ blocked(); }}
      }});
      try {{ show(); }} catch (e) {{ blocked(); }}
    }})();
    </script>'''


# 관세사가 아니라는 고지. 소개 페이지 면책조항과 모든 페이지 푸터가 같은 문구를 쓴다.
NOT_BROKER = ('본 사이트는 관세사/관세법인이 아니며 통관 대행, 개별 자문을 제공하지 않습니다.',
              'This site is not a customs broker or customs brokerage firm and does not provide customs clearance services or individual advice.')

# 면책조항. 소개 페이지와 모든 페이지의 면책조항 창이 같은 문구를 쓴다(마지막 문단은 굵게).
# '고의 또는 중대한 과실' 단서와 '법령이 허용하는 범위'는 약관규제법 제7조 때문에 필요하므로 지우지 않는다.
DISCLAIMER = [
    ('본 계산기와 실무 가이드는 무료로 제공하는 참고용 자료이며, 법률, 세무, 통관 자문이 아닙니다. 계산 결과는 입력값과 게시 시점의 기준 데이터(관세청 고시환율, 2026.11 안전운임 고시 등)에 따르며, 정확성, 완전성, 최신성을 보증하지 않습니다.',
     'The calculator and guides are free reference material and are not legal, tax or customs advice. Results depend on your entries and on the data available when the page was published. We do not guarantee that they are accurate, complete or up to date.'),
    ('실제 거래, 통관, 계약 전에는 관세청, 국토교통부, 선사, 포워더의 최신 공고와 공식 세율을 반드시 재확인하시기 바랍니다. 계산 결과를 사용할지는 이용자가 판단하고 그 책임도 이용자에게 있습니다.',
     'Before any transaction, customs entry or contract, confirm current rates and rules with customs, your carrier or your forwarder. Whether to use the results is your own decision and responsibility.'),
    ('본 계산기와 가이드의 이용으로 생긴 손해(추징 세액, 가산세, 운임 차액 등)와 거래 상대방 등 제3자와의 분쟁, 소송에 대해, 운영자는 관련 법령이 허용하는 범위에서 책임을 지지 않습니다. 다만 운영자의 고의 또는 중대한 과실로 인한 책임은 그러하지 않습니다.',
     'To the extent permitted by law, the operator is not liable for losses (such as additional duties, penalties or freight differences) or for disputes or lawsuits with third parties that arise from using the calculator or guides. This does not exclude liability for the operator\'s intentional misconduct or gross negligence.'),
]


def disclaimer_card(lang):
    """소개 페이지 본문용 문단."""
    texts = [d[0 if lang == 'ko' else 1] for d in DISCLAIMER]
    texts.insert(0, NOT_BROKER[0 if lang == 'ko' else 1])
    return '\n'.join(f'    <p>{t}</p>' for t in texts[:-1]) + f'\n    <p><b>{texts[-1]}</b></p>'


def disclaimer_modal():
    """면책조항 창용 문단(한·영 함께 넣고 화면 언어에 맞는 쪽만 보인다)."""
    rows = [f'<span class="k">{ko}</span><span class="e">{en}</span>' for ko, en in DISCLAIMER]
    rows[-1] = f'<b>{rows[-1]}</b>'
    return '\n'.join(f'    <p>{r}</p>' for r in rows)


PRIVACY = {
    'ko': {
        'title': '개인정보처리방침 | 물류/관세 실무 계산기',
        'desc': '물류/관세 실무 계산기의 개인정보처리방침. 입력값 저장 방식, 의견 처리, Google 광고 쿠키와 맞춤 광고 해제 방법을 안내합니다.',
        'inner': lambda: '\n\n'.join([
            hero('개인정보처리방침',
                 f'물류/관세 실무 계산기(이하 사이트)가 어떤 정보를 다루는지 안내합니다. 시행일 {PRIVACY_DATE}'),
            card('1. 계산기 입력값', items(
                '치수, 단가, 회사명 등 입력값은 사용 중인 브라우저(localStorage/sessionStorage)에만 저장됩니다. 운영자에게 전송되지 않습니다.',
                '브라우저의 사이트 데이터 삭제 기능으로 언제든지 지울 수 있습니다.')),
            card('2. 문의/의견을 보낼 때', items(
                '<b>항목</b>: 보내신 내용, 의견 유형, 관련 탭, 버전, 브라우저 정보(User-Agent), 언어, 화면 크기. 7항의 메일로 개인정보 관련 요청을 보내면 메일 주소도 포함됩니다.',
                '<b>의견개진 코너(웹)</b>: 메일이나 계정 없이 보낸 의견은 Cloudflare 중계 서버를 거쳐 운영자의 GitHub 비공개 저장소에 보관됩니다. 운영자가 승인한 의견만 GitHub 공개 이슈로 게시되고, 승인하지 않거나 자동 필터에 걸린 의견은 공개하지 않습니다.',
                '<b>공개할 때</b>: 제목과 본문을 일부 고칠 수 있고, 브라우저 정보, 언어, 화면 크기는 빼고 게시합니다. 게시된 글의 삭제는 의견개진 코너나 7항의 연락처로 이슈 번호나 주소를 알려 주시면 처리합니다.',
                '<b>자동 등록 방지</b>: 의견개진 코너를 열면 Cloudflare Turnstile이 봇 여부를 확인하면서 브라우저 정보와 IP 주소를 처리합니다. 중계 서버는 IP 주소를 봇 확인과 전송 횟수 제한에만 쓰고, 운영자는 IP 주소를 저장하지 않습니다.',
                '<b>목적</b>: 오류 수정, 기능 개선, 개인정보 관련 요청 처리',
                '<b>보유 기간</b>: 비공개 저장소의 의견은 승인, 비채택, 자동 필터 처리로 검토가 끝난 날부터 90일이 지나면 삭제합니다. 공개된 글은 삭제 요청이 있을 때까지 게시합니다. 메일로 받은 개인정보 관련 요청은 처리가 끝나면 지체 없이 삭제합니다. 관계 법령에 따라 보관해야 하는 경우는 그 기간을 따릅니다.',
                'GitHub 이슈로 남기거나 승인되어 게시된 내용은 누구나 볼 수 있습니다. 이름, 연락처, 운송장 번호, B/L 번호, 거래 정보는 적지 마세요.')),
            card('3. 광고와 쿠키', items(
                '사이트는 Google 애드센스를 사용합니다. Google을 포함한 제3자 광고 사업자가 쿠키를 사용해, 이용자가 이 사이트나 다른 사이트를 방문한 기록을 바탕으로 광고를 보여 줍니다.',
                'Google은 광고 쿠키를 사용해 이 사이트와 다른 사이트 방문 기록을 바탕으로 Google과 파트너의 광고를 게재합니다. 이 과정에서 쿠키, 기기 식별자, IP 주소가 처리될 수 있습니다.',
                f'<b>맞춤 광고 해제</b>: {ext(ADS_SETTINGS, "Google 광고 설정")}에서 끌 수 있습니다. 다른 광고 사업자의 맞춤 광고는 {ext(ABOUT_ADS, "aboutads.info")}에서 끌 수 있습니다.',
                f'<b>쿠키 거부</b>: 브라우저 설정에서 쿠키를 차단하거나 지울 수 있습니다. 차단해도 계산기는 쓸 수 있습니다.',
                '<b>유럽경제지역(EEA), 영국, 스위스 방문자</b>: 맞춤 광고에는 방문자의 동의가 필요합니다. Google 동의 관리 도구(CMP)의 동의 창이 표시되면 동의, 거부, 세부 설정을 고를 수 있고, 거부해도 계산기는 그대로 쓸 수 있습니다. 동의를 철회하려면 같은 도구의 개인정보 설정 링크를 다시 열거나, 브라우저에서 이 사이트의 쿠키와 사이트 데이터를 지우세요.',
                f'자세한 내용: {ext(GOOGLE_ADS, "Google 광고와 쿠키")}, {ext(GOOGLE_PARTNER, "파트너 사이트의 정보를 Google이 사용하는 방법")}')),
            card('4. 접속 기록',
                 f'    <p>사이트는 GitHub Pages에서 제공됩니다. GitHub는 보안을 위해 방문자의 IP 주소를 기록하고 보관합니다({ext(GITHUB_PRIVACY, "GitHub 개인정보 보호정책")}). 운영자는 이 기록을 받지 않습니다.</p>\n' + items(
                     '<b>방문 통계</b>: 사이트 개선을 위해 방문 분석 도구 GoatCounter를 사용합니다. 방문한 페이지와 시각, 유입 경로, 브라우저/운영체제, 화면 크기, 언어, 국가(일부 국가는 지역), 계산기에서 누른 탭 이름을 집계합니다. 계산기 입력값은 보내지 않습니다.',
                     f'<b>쿠키와 IP 주소</b>: GoatCounter는 방문 통계에 쿠키를 쓰지 않습니다. IP 주소와 브라우저 정보는 중복 방문을 가려내기 위해 최대 8시간 메모리에서만 처리하고 저장하지 않습니다({ext(STATS_PRIVACY, "GoatCounter 개인정보 보호정책")}).') + stats_switch(
                         '이 브라우저의 방문 통계', '켜짐', '꺼짐', '방문 통계 끄기', '방문 통계 켜기',
                         '끄면 이 브라우저의 페이지 방문과 탭 기록을 보내지 않습니다. 설정은 이 브라우저에만 저장되며, 사이트 데이터를 지우면 다시 켜집니다.',
                         '이 브라우저가 저장을 막아 두어 설정을 바꿀 수 없습니다.')),
            card('5. 제3자 제공과 국외 이전',
                 '    <p>운영자는 이용자의 개인정보를 판매하지 않습니다. 사이트 운영에 쓰는 아래 서비스가 국외에서 정보를 처리합니다.</p>\n' + table(
                     ['구분', 'Google', 'Cloudflare', 'GitHub', 'GoatCounter'],
                     [['이전받는 자(연락처)', f'Google LLC ({ext(GOOGLE_PRIVACY, "개인정보처리방침")})',
                       f'Cloudflare, Inc. ({ext(CLOUDFLARE_PRIVACY, "개인정보처리방침")})',
                       f'GitHub, Inc. ({ext(GITHUB_PRIVACY, "개인정보 보호정책")})',
                       f'Martin Tournoij, 아일랜드 ({ext(STATS_PRIVACY, "개인정보 보호정책")})'],
                      ['국가', '미국 등 Google 서버가 있는 국가', '미국, 유럽경제지역 등', '미국 등', '독일/핀란드(서버), 아일랜드(운영자)'],
                      ['항목', '쿠키, 기기 식별자, IP 주소, 방문 기록',
                       '의견 내용, 유형, 탭, 버전, 브라우저 정보, 언어, 화면 크기, IP 주소',
                       '접속 기록(IP 주소), 의견 내용과 함께 보낸 정보(IP 주소 제외)',
                       '방문 페이지, 시각, 유입 경로, 브라우저/운영체제, 화면 크기, 언어, 국가/지역, 누른 탭 이름. IP 주소는 메모리에서만 처리'],
                      ['목적', '광고 게재와 성과 측정', '자동 등록 방지, 의견 중계', '사이트 제공과 보안, 의견 보관/게시', '방문 통계'],
                      ['보유 기간', '광고 기록의 IP 주소 일부는 9개월, 쿠키 정보는 18개월 뒤 익명 처리(Google 정책)',
                       '중계 서버는 저장하지 않음. 봇 확인 기록은 Cloudflare 정책에 따름',
                       '의견은 2항의 기간, 접속 기록은 GitHub 정책에 따름',
                       'IP 주소와 브라우저 정보는 최대 8시간. 집계 통계는 운영자가 지울 때까지'],
                      ['시기/방법', '페이지를 열 때 브라우저에서 직접 전송(HTTPS)', '의견개진 코너를 열거나 의견을 보낼 때 전송(HTTPS)',
                       '페이지를 열 때, 의견을 접수할 때 전송(HTTPS)', '페이지를 열거나 탭을 누를 때 전송(HTTPS)'],
                      ['거부 방법과 효과', '3항의 쿠키 차단, 맞춤 광고 해제. 계산기는 그대로 쓸 수 있음',
                       '의견개진 코너를 열지 않으면 됨. 의견 전송만 할 수 없음',
                       '의견은 보내지 않으면 됨. 접속 기록은 사이트를 이용하지 않아야 거부할 수 있음',
                       '<a href="#stats_opt">4항의 버튼</a>으로 끄거나 켤 수 있음. 계산기는 그대로 쓸 수 있음'],
                      ['이전 근거', 'Google이 이용자 브라우저에서 직접 수집. EEA, 영국, 스위스는 동의', '개인정보 보호법 제28조의8 제1항 제3호(처리위탁, 보관, 이 방침에 공개)', '개인정보 보호법 제28조의8 제1항 제3호(처리위탁, 보관, 이 방침에 공개)', '개인정보 보호법 제28조의8 제1항 제3호(처리위탁, 보관, 이 방침에 공개)']])),
            card('6. 이용자의 권리',
                 '    <p>보내신 문의에 담긴 개인정보의 열람, 정정, 삭제, 처리정지를 요청할 수 있습니다. 아래 7항의 연락처로 요청하시면 처리합니다.</p>'),
            card('7. 개인정보 보호 담당',
                 f'    <p>개인정보 보호책임자: {PRIVACY_OFFICER_KO}, {{email}}</p>\n    <p>개인정보 침해 상담은 개인정보침해신고센터(국번 없이 118)에서도 받을 수 있습니다.</p>'),
            card('8. 파기 절차와 방법', items(
                '<b>절차</b>: 비공개 저장소에서 보유 기간이 지난 의견을 매일 확인해 삭제합니다. 삭제 요청을 받으면 기간과 관계없이 확인 후 삭제합니다.',
                '<b>방법</b>: 전자 파일은 저장소와 메일함에서 영구 삭제합니다. 종이 문서로는 보관하지 않습니다.')),
            card('9. 안전성 확보 조치', items(
                '사이트와 중계 서버는 암호화된 통신(HTTPS)을 사용합니다.',
                '의견은 운영자만 볼 수 있는 비공개 저장소에 보관하고, 저장소에 접근하는 토큰은 필요한 권한만 주어 화면 코드와 분리해 둡니다.',
                '봇 확인과 내용 필터로 자동 등록과 악용을 막습니다.',
                '수집 항목을 줄이기 위해 계산기 입력값은 받지 않습니다.')),
            card('10. 변경 안내',
                 '    <p>내용이 바뀌면 이 페이지에 바뀐 내용과 시행일을 표시합니다.</p>\n    <p>2026-12-28: 일반 문의 창구를 의견개진 코너로 통일하고, 메일은 개인정보 관련 요청에만 쓰도록 바꿨습니다. 쿠키를 쓰지 않는 방문 통계 도구(GoatCounter)를 추가했습니다. 국외 이전 표, 의견 보유 기간(검토 종료 후 90일), 파기 절차, 안전성 확보 조치, EEA, 영국, 스위스 동의 안내를 넣었습니다.</p>'),
        ]),
    },
    'en': {
        'title': 'Privacy Policy | Logistics & Customs Calculator',
        'desc': 'How this site handles calculator entries, feedback, Google advertising cookies and how to opt out of personalized ads.',
        'inner': lambda: '\n\n'.join([
            hero('Privacy policy',
                 f'This page explains what information the Logistics &amp; Customs Calculator (the site) handles. Effective {PRIVACY_DATE}'),
            card('1. Calculator entries', items(
                'Sizes, prices and company names you enter are stored only in your browser (localStorage and sessionStorage). They are not sent to the operator.',
                'You can remove them at any time by clearing the site data in your browser.')),
            card('2. When you contact us', items(
                '<b>What</b>: your message, the feedback type, related tab and version, browser information (User-Agent), language and screen size. If you email a privacy request to the address in section 7, your email address is included too.',
                '<b>Feedback form (web)</b>: messages sent without an email or account pass through a Cloudflare relay server and are kept in the operator\'s private GitHub repository. Only messages the operator approves are posted as public GitHub issues; messages that are not approved or are caught by the automatic filter are not published.',
                '<b>When published</b>: the title and text may be edited, and browser information, language and screen size are removed. To have a published message deleted, send its issue number or link through the feedback form or the contact in section 7.',
                '<b>Anti-bot check</b>: when you open the feedback form, Cloudflare Turnstile processes browser information and your IP address to check for bots. The relay server uses the IP address only for this check and to limit how often messages can be sent. The operator does not store IP addresses.',
                '<b>Why</b>: to fix errors, improve the site and handle privacy requests',
                '<b>How long</b>: messages in the private repository are deleted 90 days after review ends (approved, not approved or filtered). Published messages stay online until deletion is requested. Privacy requests sent by email are deleted without delay once handled. We keep information longer only if the law requires it.',
                'Anything you post as a GitHub issue, or that is approved and posted, is public. Do not include names, contact details, tracking or B/L numbers, or deal information.')),
            card('3. Advertising and cookies', items(
                'The site uses Google AdSense. Third-party vendors, including Google, use cookies to serve ads based on your prior visits to this site or other sites.',
                "Google's use of advertising cookies enables it and its partners to serve ads based on your visits to this site and other sites. Cookies, device identifiers and IP addresses may be processed.",
                f'<b>Opt out of personalized ads</b>: use {ext(ADS_SETTINGS, "Google Ads Settings")}. For other vendors, use {ext(ABOUT_ADS, "aboutads.info")}.',
                '<b>Refuse cookies</b>: you can block or delete cookies in your browser settings. The calculator still works.',
                '<b>Visitors in the EEA, the UK and Switzerland</b>: personalized ads need your consent. When the consent window of Google\'s consent management platform (CMP) appears, you can consent, refuse or manage options. The calculator works the same if you refuse. To withdraw consent, reopen the privacy settings link of the same tool, or clear this site\'s cookies and site data in your browser.',
                f'More information: {ext(GOOGLE_ADS, "Google advertising and cookies")}, {ext(GOOGLE_PARTNER, "How Google uses information from partner sites")}')),
            card('4. Access logs',
                 f'    <p>The site is hosted on GitHub Pages. GitHub logs and stores visitor IP addresses for security purposes ({ext(GITHUB_PRIVACY, "GitHub Privacy Statement")}). The operator does not receive these logs.</p>\n' + items(
                     '<b>Visitor statistics</b>: the site uses GoatCounter to see how it is used and improve it. It counts pages visited and when, referring sites, browser and operating system, screen size, language, country (region for some countries) and the names of calculator tabs clicked. Calculator entries are not sent.',
                     f'<b>Cookies and IP addresses</b>: GoatCounter does not use cookies for these statistics. Your IP address and browser information are held in memory for up to 8 hours to recognize repeat visits and are not stored ({ext(STATS_PRIVACY, "GoatCounter privacy policy")}).') + stats_switch(
                         'Visitor statistics in this browser', 'On', 'Off', 'Turn statistics off', 'Turn statistics on',
                         'When off, page visits and tab clicks from this browser are not sent. The setting is saved only in this browser. Clearing site data turns statistics back on.',
                         'This browser blocks storage, so the setting cannot be changed.')),
            card('5. Third parties and transfers outside Korea',
                 '    <p>The operator does not sell your personal information. The services below help run the site and process information outside Korea.</p>\n' + table(
                     ['Item', 'Google', 'Cloudflare', 'GitHub', 'GoatCounter'],
                     [['Recipient (contact)', f'Google LLC ({ext(GOOGLE_PRIVACY, "privacy policy")})',
                       f'Cloudflare, Inc. ({ext(CLOUDFLARE_PRIVACY, "privacy policy")})',
                       f'GitHub, Inc. ({ext(GITHUB_PRIVACY, "privacy statement")})',
                       f'Martin Tournoij, Ireland ({ext(STATS_PRIVACY, "privacy policy")})'],
                      ['Countries', 'United States and other countries with Google servers', 'United States, European Economic Area and others',
                       'United States and others', 'Germany and Finland (servers), Ireland (operator)'],
                      ['Data', 'Cookies, device identifiers, IP address, visit history',
                       'Message, type, tab, version, browser information, language, screen size, IP address',
                       'Access logs (IP address); messages and the details sent with them (no IP address)',
                       'Pages and times, referring site, browser and operating system, screen size, language, country or region, tabs clicked. IP address in memory only'],
                      ['Purpose', 'Showing and measuring ads', 'Anti-bot check, relaying feedback',
                       'Hosting and security, storing and publishing feedback', 'Visitor statistics'],
                      ['Retention', 'In ad logs, part of the IP address is removed after 9 months and cookie information after 18 months (Google policy)',
                       'Not stored by the relay server. Anti-bot records follow Cloudflare policy',
                       'Messages: see section 2. Access logs follow GitHub policy',
                       'IP address and browser information up to 8 hours. Totals until the operator deletes them'],
                      ['When and how', 'Sent directly by your browser when a page opens (HTTPS)',
                       'Sent when you open the feedback form or send a message (HTTPS)',
                       'Sent when a page opens or a message is received (HTTPS)', 'Sent when a page opens or a tab is clicked (HTTPS)'],
                      ['How to refuse, and effect', 'Block cookies or opt out as in section 3. The calculator still works',
                       'Do not open the feedback form. Only feedback is unavailable',
                       'Do not send a message. Access logs can be avoided only by not using the site',
                       'Turn it off or on with the <a href="#stats_opt">button in section 4</a>. The calculator still works'],
                      ['Legal basis', 'Collected by Google directly from your browser; consent in the EEA, the UK and Switzerland',
                       'Article 28-8(1)3 of Korea\'s Personal Information Protection Act (outsourced processing and storage, disclosed here)', 'Article 28-8(1)3 of Korea\'s Personal Information Protection Act (outsourced processing and storage, disclosed here)', 'Article 28-8(1)3 of Korea\'s Personal Information Protection Act (outsourced processing and storage, disclosed here)']])),
            card('6. Your rights',
                 '    <p>You can ask to access, correct, delete or stop the use of personal information in messages you sent us. Send your request to the contact in section 7.</p>'),
            card('7. Privacy contact',
                 f'    <p>Privacy officer: {PRIVACY_OFFICER_EN}, {{email}}</p>'),
            card('8. Deletion', items(
                '<b>Process</b>: the private repository is checked daily for messages past their retention period, and they are deleted. If you ask for deletion, we delete the information once we have confirmed the request, whatever the period.',
                '<b>Method</b>: electronic records are permanently deleted from the repository and mailbox. No paper records are kept.')),
            card('9. Security measures', items(
                'The site and the relay server use encrypted connections (HTTPS).',
                'Messages are kept in a private repository that only the operator can open. Access tokens have only the permissions they need and are kept out of the page code.',
                'An anti-bot check and a content filter prevent automated posts and abuse.',
                'To keep data collection small, calculator entries are never received.')),
            card('10. Changes',
                 '    <p>If this policy changes, the changes and the new effective date will be shown on this page.</p>\n    <p>2026-12-28: general inquiries now go through the feedback form only. Email is used only for privacy requests. A cookie-free visitor statistics tool (GoatCounter) was added. The transfer table, the 90-day retention period after review, deletion, security measures and consent information for the EEA, the UK and Switzerland were added.</p>'),
        ]),
    },
}

CONTACT = {
    'ko': {
        'title': '문의 | 물류/관세 실무 계산기',
        'desc': '물류/관세 실무 계산기 문의 안내. 오류 제보, 기능 제안, HS/운임/FTA 데이터 요청을 의견개진 코너로 받습니다.',
        'inner': lambda: '\n\n'.join([
            hero('문의', '오류 제보, 기능 제안, 데이터 요청을 의견개진 코너로 받습니다.'),
            card('의견개진 코너',
                 '    <p>계산기 화면 아래에서 의견 유형과 관련 탭을 고르고 내용을 적어 보내 주세요. 메일 주소나 GitHub 계정은 필요 없습니다.</p>\n'
                 '    <p>운영자 Yeoni가 직접 검토합니다. 승인된 의견은 GitHub 공개 이슈로 게시되며, 개별 회신은 드리지 않습니다.</p>\n'
                 '    <p>제목과 본문은 일부 고쳐서 공개할 수 있습니다. 게시된 글을 지우고 싶으면 의견개진 코너나 <a href="./privacy.html">개인정보처리방침</a> 7항의 연락처로 이슈 번호나 주소를 알려 주세요.</p>\n'
                 f'    <p><a href="./index.html#fb_card" style="{BTN}">의견 보내기</a></p>'),
            card('이렇게 보내 주시면 빨라요', items(
                '<b>오류 제보</b>: 탭 이름, 입력한 값, 나온 결과, 예상한 결과',
                '<b>데이터 요청</b>: HS 번호나 품목명, 협정/터미널/구간 이름, 근거 고시나 공지 주소',
                '거래처 이름, 실제 단가, 운송장 번호, B/L 번호처럼 민감한 정보는 빼고 보내 주세요.')),
            card('안내',
                 '    <p>개별 거래의 품목분류, 세액 확정이나 통관 대행은 하지 않습니다. 확정이 필요한 내용은 관세청이나 관세사에게 확인해 주세요.</p>\n'
                 '    <p>개인정보 열람, 삭제 요청은 <a href="./privacy.html">개인정보처리방침</a> 7항의 연락처로 보내 주세요.</p>'),
        ]),
    },
    'en': {
        'title': 'Contact | Logistics & Customs Calculator',
        'desc': 'Use the feedback form in the Logistics & Customs Calculator to report an error, suggest a feature or request data.',
        'inner': lambda: '\n\n'.join([
            hero('Contact', 'Error reports, feature ideas and data requests are welcome through the feedback form.'),
            card('Feedback form',
                 '    <p>At the bottom of the calculator, choose a type and a tab, then write your message. No email address or GitHub account is needed.</p>\n'
                 '    <p>The operator, Yeoni, reviews every message. Approved messages are posted as public GitHub issues. We do not send individual replies.</p>\n'
                 '    <p>The title and text may be edited before publication. To have a published message deleted, send its issue number or link through the feedback form or the contact in section 7 of the <a href="./privacy.html">privacy policy</a>.</p>\n'
                 f'    <p><a href="./index.html#fb_card" style="{BTN}">Send feedback</a></p>'),
            card('What to include', items(
                '<b>Errors</b>: the tab, your entries, the result you got and the result you expected',
                '<b>Data requests</b>: the HS code or product, agreement, terminal or route, and a link to the official source',
                'Please leave out sensitive details such as customer names, actual prices, and tracking or B/L numbers.')),
            card('Please note',
                 '    <p>We do not give binding tariff classifications or duty amounts, and we do not act as a customs broker. Confirm these with customs or a licensed broker.</p>\n'
                 '    <p>For privacy requests, use the contact in section 7 of the <a href="./privacy.html">privacy policy</a>.</p>'),
        ]),
    },
}


# 없는 주소 안내(404.html). 한 파일이 한·영 주소를 모두 맡으므로 두 언어를 함께 보여 준다.
BTN = ('display:inline-block;margin:12px 8px 0 0;background:var(--brand);color:#fff;text-decoration:none;'
       'font-size:13px;font-weight:700;padding:10px 16px;border-radius:10px')
NOT_FOUND = {
    'title': '페이지를 찾을 수 없습니다 | 물류/관세 실무 계산기',
    'inner': lambda: '\n\n'.join([
        hero('페이지를 찾을 수 없습니다', '주소가 잘못 입력되었거나 옮겨진 페이지입니다. 아래 버튼으로 계산기로 돌아갈 수 있습니다.</p>\n'
             f'    <p><a href="./index.html" style="{BTN}">계산기로 돌아가기</a><a href="./guides/index.html" style="{BTN}">실무 가이드 보기</a>'),
        '  <div lang="en">\n' + card('Page not found', '    <p style="margin:0">The address may be mistyped, or the page has moved.</p>\n'
             f'    <p style="margin:0"><a href="./en/" style="{BTN}">Open the calculator</a><a href="./en/guides/index.html" style="{BTN}">Read the guides</a></p>') + '\n  </div>',
    ]),
}
