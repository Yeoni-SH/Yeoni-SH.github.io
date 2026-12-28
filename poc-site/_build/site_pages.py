# -*- coding: utf-8 -*-
"""
면책조항 · 개인정보처리방침(privacy.html) · 문의(contact.html) · 없는 주소 안내(404.html) 본문 — 한국어와 영문.
build_en.py가 소개 페이지의 화면 틀(CSS · 상단 메뉴 · 푸터)에 넣어 페이지로 만든다.
두 언어의 내용은 항상 같게 고치고, 고친 날에는 PRIVACY_DATE도 바꾼다.
"""

PRIVACY_DATE = '2026-12-28'

GOOGLE_ADS = 'https://policies.google.com/technologies/ads'
GOOGLE_PARTNER = 'https://policies.google.com/technologies/partner-sites'
ADS_SETTINGS = 'https://adssettings.google.com'
ABOUT_ADS = 'https://www.aboutads.info/choices/'
GITHUB_PRIVACY = 'https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement'
STATS_PRIVACY = 'https://www.goatcounter.com/privacy'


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


# 면책조항. 소개 페이지와 모든 페이지의 면책조항 창이 같은 문구를 쓴다(마지막 문단은 굵게).
# '고의 또는 중대한 과실' 단서와 '법령이 허용하는 범위'는 약관규제법 제7조 때문에 필요하므로 지우지 않는다.
DISCLAIMER = [
    ('본 계산기와 실무 가이드는 무료로 제공하는 참고용 자료이며, 법률·세무·통관 자문이 아닙니다. 계산 결과는 입력값과 게시 시점의 기준 데이터(관세청 고시환율, 2026.11 안전운임 고시 등)에 따르며, 정확성·완전성·최신성을 보증하지 않습니다.',
     'The calculator and guides are free reference material and are not legal, tax or customs advice. Results depend on your entries and on the data available when the page was published. We do not guarantee that they are accurate, complete or up to date.'),
    ('실제 거래·통관·계약 전에는 관세청·국토교통부·선사·포워더의 최신 공고와 공식 세율을 반드시 재확인하시기 바랍니다. 계산 결과를 사용할지는 이용자가 판단하고 그 책임도 이용자에게 있습니다.',
     'Before any transaction, customs entry or contract, confirm current rates and rules with customs, your carrier or your forwarder. Whether to use the results is your own decision and responsibility.'),
    ('본 계산기와 가이드의 이용으로 생긴 손해(추징 세액·가산세·운임 차액 등)와 거래 상대방 등 제3자와의 분쟁·소송에 대해, 운영자는 관련 법령이 허용하는 범위에서 책임을 지지 않습니다. 다만 운영자의 고의 또는 중대한 과실로 인한 책임은 그러하지 않습니다.',
     'To the extent permitted by law, the operator is not liable for losses (such as additional duties, penalties or freight differences) or for disputes or lawsuits with third parties that arise from using the calculator or guides. This does not exclude liability for the operator\'s intentional misconduct or gross negligence.'),
]


def disclaimer_card(lang):
    """소개 페이지 본문용 문단."""
    texts = [d[0 if lang == 'ko' else 1] for d in DISCLAIMER]
    return '\n'.join(f'    <p>{t}</p>' for t in texts[:-1]) + f'\n    <p><b>{texts[-1]}</b></p>'


def disclaimer_modal():
    """면책조항 창용 문단(한·영 함께 넣고 화면 언어에 맞는 쪽만 보인다)."""
    rows = [f'<span class="k">{ko}</span><span class="e">{en}</span>' for ko, en in DISCLAIMER]
    rows[-1] = f'<b>{rows[-1]}</b>'
    return '\n'.join(f'    <p>{r}</p>' for r in rows)


PRIVACY = {
    'ko': {
        'title': '개인정보처리방침 | 물류·관세 실무 계산기',
        'desc': '물류·관세 실무 계산기의 개인정보처리방침. 입력값 저장 방식, 의견 처리, Google 광고 쿠키와 맞춤 광고 해제 방법을 안내합니다.',
        'inner': lambda: '\n\n'.join([
            hero('개인정보처리방침',
                 f'물류·관세 실무 계산기(이하 사이트)가 어떤 정보를 다루는지 안내합니다. 시행일 {PRIVACY_DATE}'),
            card('1. 계산기 입력값', items(
                '치수·단가·회사명 등 입력값은 사용 중인 브라우저(localStorage·sessionStorage)에만 저장됩니다. 운영자에게 전송되지 않습니다.',
                '브라우저의 사이트 데이터 삭제 기능으로 언제든지 지울 수 있습니다.')),
            card('2. 문의·의견을 보낼 때', items(
                '<b>항목</b>: 보내신 내용과 의견 유형·관련 탭·버전·브라우저 정보. 7항의 메일로 개인정보 관련 요청을 보내면 메일 주소도 포함됩니다.',
                '<b>의견개진 코너(웹)</b>: 메일이나 계정 없이 보낸 의견은 Cloudflare 중계 서버를 거쳐 운영자의 GitHub 비공개 저장소에 보관됩니다. 운영자가 승인한 의견만 GitHub 공개 이슈로 게시되고, 승인하지 않거나 자동 필터에 걸린 의견은 비공개로 남습니다.',
                '<b>자동 등록 방지</b>: Cloudflare Turnstile이 봇 여부를 확인하는 과정에서 브라우저 정보와 IP 주소를 처리할 수 있습니다. 운영자는 IP 주소를 따로 저장하지 않습니다.',
                '<b>목적</b>: 오류 수정, 기능 개선, 개인정보 관련 요청 처리',
                '<b>보유 기간</b>: 문의 처리가 끝나면 지체 없이 삭제합니다. 관계 법령에 따라 보관해야 하는 경우는 그 기간을 따릅니다.',
                'GitHub 이슈로 남기거나 승인되어 게시된 내용은 누구나 볼 수 있습니다. 개인정보나 거래 정보는 적지 마세요.')),
            card('3. 광고와 쿠키', items(
                '사이트는 Google 애드센스를 사용합니다. Google을 포함한 제3자 광고 사업자가 쿠키를 사용해, 이용자가 이 사이트나 다른 사이트를 방문한 기록을 바탕으로 광고를 보여 줍니다.',
                'Google은 광고 쿠키를 사용해 이 사이트와 다른 사이트 방문 기록을 바탕으로 Google과 파트너의 광고를 게재합니다. 이 과정에서 쿠키, 기기 식별자, IP 주소가 처리될 수 있습니다.',
                f'<b>맞춤 광고 해제</b>: {ext(ADS_SETTINGS, "Google 광고 설정")}에서 끌 수 있습니다. 다른 광고 사업자의 맞춤 광고는 {ext(ABOUT_ADS, "aboutads.info")}에서 끌 수 있습니다.',
                f'<b>쿠키 거부</b>: 브라우저 설정에서 쿠키를 차단하거나 지울 수 있습니다. 차단해도 계산기는 쓸 수 있습니다.',
                f'자세한 내용: {ext(GOOGLE_ADS, "Google 광고와 쿠키")} · {ext(GOOGLE_PARTNER, "파트너 사이트의 정보를 Google이 사용하는 방법")}')),
            card('4. 접속 기록',
                 f'    <p>사이트는 GitHub Pages에서 제공됩니다. GitHub는 보안을 위해 방문자의 IP 주소를 기록하고 보관합니다({ext(GITHUB_PRIVACY, "GitHub 개인정보 보호정책")}). 운영자는 이 기록을 받지 않습니다.</p>\n' + items(
                     '<b>방문 통계</b>: 사이트 개선을 위해 방문 분석 도구 GoatCounter를 사용합니다. 방문한 페이지와 시각, 유입 경로, 브라우저·운영체제, 화면 크기, 언어, 국가(일부 국가는 지역), 계산기에서 누른 탭 이름을 집계합니다. 계산기 입력값은 보내지 않습니다.',
                     f'<b>쿠키·IP 주소</b>: GoatCounter는 방문 통계에 쿠키를 쓰지 않습니다. IP 주소와 브라우저 정보는 중복 방문을 가려내기 위해 최대 8시간 메모리에서만 처리하고 저장하지 않습니다({ext(STATS_PRIVACY, "GoatCounter 개인정보 보호정책")}).')),
            card('5. 제3자 제공과 국외 처리',
                 '    <p>운영자는 이용자의 개인정보를 판매하거나 제3자에게 제공하지 않습니다. 다만 3항의 광고 정보는 Google이, 4항의 접속 기록은 GitHub가, 2항의 의견개진 정보는 Cloudflare와 GitHub가, 4항의 방문 통계는 GoatCounter(서버: 독일·핀란드)가 처리하며, 미국·유럽 등 국외 서버에서 처리될 수 있습니다.</p>'),
            card('6. 이용자의 권리',
                 '    <p>보내신 문의에 담긴 개인정보의 열람·정정·삭제·처리정지를 요청할 수 있습니다. 아래 7항의 연락처로 요청하시면 처리합니다.</p>'),
            card('7. 개인정보 보호 담당',
                 '    <p>운영자 Yeoni · {email}</p>\n    <p>개인정보 침해 상담은 개인정보침해신고센터(국번 없이 118)에서도 받을 수 있습니다.</p>'),
            card('8. 변경 안내',
                 '    <p>내용이 바뀌면 이 페이지에 바뀐 내용과 시행일을 표시합니다.</p>\n    <p>2026-12-28: 일반 문의 창구를 의견개진 코너로 통일하고, 메일은 개인정보 관련 요청에만 쓰도록 바꿨습니다. 쿠키를 쓰지 않는 방문 통계 도구(GoatCounter)를 추가했습니다.</p>'),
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
                '<b>What</b>: your message, with the feedback type, related tab, version and browser information. If you email a privacy request to the address in section 7, your email address is included too.',
                '<b>Feedback form (web)</b>: messages sent without an email or account pass through a Cloudflare relay server and are kept in the operator\'s private GitHub repository. Only messages the operator approves are posted as public GitHub issues; messages that are not approved or are caught by the automatic filter stay private.',
                '<b>Anti-bot check</b>: Cloudflare Turnstile may process browser information and your IP address to check for bots. The operator does not store IP addresses.',
                '<b>Why</b>: to fix errors, improve the site and handle privacy requests',
                '<b>How long</b>: deleted without delay once your request is handled, unless the law requires us to keep it longer.',
                'Anything you post as a GitHub issue, or that is approved and posted, is public. Do not include personal or deal information.')),
            card('3. Advertising and cookies', items(
                'The site uses Google AdSense. Third-party vendors, including Google, use cookies to serve ads based on your prior visits to this site or other sites.',
                "Google's use of advertising cookies enables it and its partners to serve ads based on your visits to this site and other sites. Cookies, device identifiers and IP addresses may be processed.",
                f'<b>Opt out of personalized ads</b>: use {ext(ADS_SETTINGS, "Google Ads Settings")}. For other vendors, use {ext(ABOUT_ADS, "aboutads.info")}.',
                '<b>Refuse cookies</b>: you can block or delete cookies in your browser settings. The calculator still works.',
                f'More information: {ext(GOOGLE_ADS, "Google advertising and cookies")} · {ext(GOOGLE_PARTNER, "How Google uses information from partner sites")}')),
            card('4. Access logs',
                 f'    <p>The site is hosted on GitHub Pages. GitHub logs and stores visitor IP addresses for security purposes ({ext(GITHUB_PRIVACY, "GitHub Privacy Statement")}). The operator does not receive these logs.</p>\n' + items(
                     '<b>Visitor statistics</b>: the site uses GoatCounter to see how it is used and improve it. It counts pages visited and when, referring sites, browser and operating system, screen size, language, country (region for some countries) and the names of calculator tabs clicked. Calculator entries are not sent.',
                     f'<b>Cookies and IP addresses</b>: GoatCounter does not use cookies for these statistics. Your IP address and browser information are held in memory for up to 8 hours to recognize repeat visits and are not stored ({ext(STATS_PRIVACY, "GoatCounter privacy policy")}).')),
            card('5. Third parties and transfers',
                 '    <p>The operator does not sell your personal information or give it to third parties. Google processes the advertising data in section 3, GitHub the access logs in section 4, GoatCounter the visitor statistics in section 4 (servers in Germany and Finland), and Cloudflare and GitHub the feedback-form data in section 2; this may happen in the United States, Europe or other countries.</p>'),
            card('6. Your rights',
                 '    <p>You can ask to access, correct, delete or stop the use of personal information in messages you sent us. Send your request to the contact in section 7.</p>'),
            card('7. Privacy contact',
                 '    <p>Operator: Yeoni · {email}</p>'),
            card('8. Changes',
                 '    <p>If this policy changes, the changes and the new effective date will be shown on this page.</p>\n    <p>2026-12-28: general inquiries now go through the feedback form only. Email is used only for privacy requests. A cookie-free visitor statistics tool (GoatCounter) was added.</p>'),
        ]),
    },
}

CONTACT = {
    'ko': {
        'title': '문의 | 물류·관세 실무 계산기',
        'desc': '물류·관세 실무 계산기 문의 안내. 오류 제보, 기능 제안, HS·운임·FTA 데이터 요청을 의견개진 코너로 받습니다.',
        'inner': lambda: '\n\n'.join([
            hero('문의', '오류 제보, 기능 제안, 데이터 요청을 의견개진 코너로 받습니다.'),
            card('의견개진 코너',
                 '    <p>계산기 화면 아래에서 의견 유형과 관련 탭을 고르고 내용을 적어 보내 주세요. 메일 주소나 GitHub 계정은 필요 없습니다.</p>\n'
                 '    <p>운영자 Yeoni가 직접 검토합니다. 승인된 의견은 GitHub 공개 이슈로 게시되며, 개별 회신은 드리지 않습니다.</p>\n'
                 f'    <p><a href="./index.html#fb_card" style="{BTN}">의견 보내기</a></p>'),
            card('이렇게 보내 주시면 빨라요', items(
                '<b>오류 제보</b>: 탭 이름, 입력한 값, 나온 결과, 예상한 결과',
                '<b>데이터 요청</b>: HS 번호나 품목명, 협정·터미널·구간 이름, 근거 고시나 공지 주소',
                '거래처 이름이나 실제 단가처럼 민감한 정보는 빼고 보내 주세요.')),
            card('안내',
                 '    <p>개별 거래의 품목분류·세액 확정이나 통관 대행은 하지 않습니다. 확정이 필요한 내용은 관세청이나 관세사에게 확인해 주세요.</p>\n'
                 '    <p>개인정보 열람·삭제 요청은 <a href="./privacy.html">개인정보처리방침</a> 7항의 연락처로 보내 주세요.</p>'),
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
                 f'    <p><a href="./index.html#fb_card" style="{BTN}">Send feedback</a></p>'),
            card('What to include', items(
                '<b>Errors</b>: the tab, your entries, the result you got and the result you expected',
                '<b>Data requests</b>: the HS code or product, agreement, terminal or route, and a link to the official source',
                'Please leave out sensitive details such as customer names and actual prices.')),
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
    'title': '페이지를 찾을 수 없습니다 | 물류·관세 실무 계산기',
    'inner': lambda: '\n\n'.join([
        hero('페이지를 찾을 수 없습니다', '주소가 잘못 입력되었거나 옮겨진 페이지입니다. 아래 버튼으로 계산기로 돌아갈 수 있습니다.</p>\n'
             f'    <p><a href="./index.html" style="{BTN}">계산기로 돌아가기</a><a href="./guides/index.html" style="{BTN}">실무 가이드 보기</a>'),
        '  <div lang="en">\n' + card('Page not found', '    <p style="margin:0">The address may be mistyped, or the page has moved.</p>\n'
             f'    <p style="margin:0"><a href="./en/" style="{BTN}">Open the calculator</a><a href="./en/guides/index.html" style="{BTN}">Read the guides</a></p>') + '\n  </div>',
    ]),
}
