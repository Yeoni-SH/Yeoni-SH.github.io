# -*- coding: utf-8 -*-
"""
개인정보처리방침(privacy.html) · 문의(contact.html) · 없는 주소 안내(404.html) 본문 — 한국어와 영문.
build_en.py가 소개 페이지의 화면 틀(CSS · 상단 메뉴 · 푸터)에 넣어 페이지로 만든다.
두 언어의 내용은 항상 같게 고치고, 고친 날에는 PRIVACY_DATE도 바꾼다.
"""

PRIVACY_DATE = '2026-12-27'
ISSUES_URL = 'https://github.com/Yeoni-SH/Yeoni-SH.github.io/issues/new'

GOOGLE_ADS = 'https://policies.google.com/technologies/ads'
GOOGLE_PARTNER = 'https://policies.google.com/technologies/partner-sites'
ADS_SETTINGS = 'https://adssettings.google.com'
ABOUT_ADS = 'https://www.aboutads.info/choices/'
GITHUB_PRIVACY = 'https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement'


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


PRIVACY = {
    'ko': {
        'title': '개인정보처리방침 | 물류·관세 실무 계산기',
        'desc': '물류·관세 실무 계산기의 개인정보처리방침. 입력값 저장 방식, 문의 메일 처리, Google 광고 쿠키와 맞춤 광고 해제 방법을 안내합니다.',
        'inner': lambda: '\n\n'.join([
            hero('개인정보처리방침',
                 f'물류·관세 실무 계산기(이하 사이트)가 어떤 정보를 다루는지 안내합니다. 시행일 {PRIVACY_DATE}'),
            card('1. 계산기 입력값', items(
                '치수·단가·회사명 등 입력값은 사용 중인 브라우저(localStorage·sessionStorage)에만 저장됩니다. 운영자에게 전송되지 않습니다.',
                '브라우저의 사이트 데이터 삭제 기능으로 언제든지 지울 수 있습니다.')),
            card('2. 문의·의견을 보낼 때', items(
                '<b>항목</b>: 보내신 내용(메일로 보낸 경우 메일 주소 포함). 의견개진 코너를 쓰면 의견 유형·관련 탭·버전·브라우저 정보가 본문에 함께 들어갑니다.',
                '<b>의견개진 코너(웹)</b>: 메일이나 계정 없이 보낸 의견은 Cloudflare 중계 서버를 거쳐 운영자의 GitHub 비공개 저장소에 보관됩니다. 운영자가 승인한 의견만 GitHub 공개 이슈로 게시되고, 승인하지 않거나 자동 필터에 걸린 의견은 비공개로 남습니다.',
                '<b>자동 등록 방지</b>: Cloudflare Turnstile이 봇 여부를 확인하는 과정에서 브라우저 정보와 IP 주소를 처리할 수 있습니다. 운영자는 IP 주소를 따로 저장하지 않습니다.',
                '<b>목적</b>: 답변, 오류 수정, 기능 개선',
                '<b>보유 기간</b>: 문의 처리가 끝나면 지체 없이 삭제합니다. 관계 법령에 따라 보관해야 하는 경우는 그 기간을 따릅니다.',
                'GitHub 이슈로 남기거나 승인되어 게시된 내용은 누구나 볼 수 있습니다. 개인정보나 거래 정보는 적지 마세요.')),
            card('3. 광고와 쿠키', items(
                '사이트는 Google 애드센스를 사용합니다. Google을 포함한 제3자 광고 사업자가 쿠키를 사용해, 이용자가 이 사이트나 다른 사이트를 방문한 기록을 바탕으로 광고를 보여 줍니다.',
                'Google은 광고 쿠키를 사용해 이 사이트와 다른 사이트 방문 기록을 바탕으로 Google과 파트너의 광고를 게재합니다. 이 과정에서 쿠키, 기기 식별자, IP 주소가 처리될 수 있습니다.',
                f'<b>맞춤 광고 해제</b>: {ext(ADS_SETTINGS, "Google 광고 설정")}에서 끌 수 있습니다. 다른 광고 사업자의 맞춤 광고는 {ext(ABOUT_ADS, "aboutads.info")}에서 끌 수 있습니다.',
                f'<b>쿠키 거부</b>: 브라우저 설정에서 쿠키를 차단하거나 지울 수 있습니다. 차단해도 계산기는 쓸 수 있습니다.',
                f'자세한 내용: {ext(GOOGLE_ADS, "Google 광고와 쿠키")} · {ext(GOOGLE_PARTNER, "파트너 사이트의 정보를 Google이 사용하는 방법")}')),
            card('4. 접속 기록',
                 f'    <p>사이트는 GitHub Pages에서 제공됩니다. GitHub는 보안을 위해 방문자의 IP 주소를 기록하고 보관합니다({ext(GITHUB_PRIVACY, "GitHub 개인정보 보호정책")}). 운영자는 이 기록을 받지 않으며, 별도의 방문 분석 도구를 쓰지 않습니다.</p>'),
            card('5. 제3자 제공과 국외 처리',
                 '    <p>운영자는 이용자의 개인정보를 판매하거나 제3자에게 제공하지 않습니다. 다만 위 3·4항의 정보는 Google과 GitHub가, 2항의 의견개진 정보는 Cloudflare와 GitHub가 처리하며, 미국 등 국외 서버에서 처리될 수 있습니다.</p>'),
            card('6. 이용자의 권리',
                 '    <p>보내신 문의에 담긴 개인정보의 열람·정정·삭제·처리정지를 요청할 수 있습니다. <a href="./contact.html">문의 페이지</a>의 메일로 요청하시면 처리합니다.</p>'),
            card('7. 개인정보 보호 담당',
                 '    <p>운영자 Yeoni · {email}</p>\n    <p>개인정보 침해 상담은 개인정보침해신고센터(국번 없이 118)에서도 받을 수 있습니다.</p>'),
            card('8. 변경 안내',
                 '    <p>내용이 바뀌면 이 페이지에 바뀐 내용과 시행일을 표시합니다.</p>'),
        ]),
    },
    'en': {
        'title': 'Privacy Policy | Logistics & Customs Calculator',
        'desc': 'How this site handles calculator entries, contact emails, Google advertising cookies and how to opt out of personalized ads.',
        'inner': lambda: '\n\n'.join([
            hero('Privacy policy',
                 f'This page explains what information the Logistics &amp; Customs Calculator (the site) handles. Effective {PRIVACY_DATE}'),
            card('1. Calculator entries', items(
                'Sizes, prices and company names you enter are stored only in your browser (localStorage and sessionStorage). They are not sent to the operator.',
                'You can remove them at any time by clearing the site data in your browser.')),
            card('2. When you contact us', items(
                '<b>What</b>: your message (and your email address if you write by email). If you use the feedback form, the message also includes the feedback type, related tab, version and browser information.',
                '<b>Feedback form (web)</b>: messages sent without an email or account pass through a Cloudflare relay server and are kept in the operator\'s private GitHub repository. Only messages the operator approves are posted as public GitHub issues; messages that are not approved or are caught by the automatic filter stay private.',
                '<b>Anti-bot check</b>: Cloudflare Turnstile may process browser information and your IP address to check for bots. The operator does not store IP addresses.',
                '<b>Why</b>: to reply, fix errors and improve the site',
                '<b>How long</b>: deleted without delay once your request is handled, unless the law requires us to keep it longer.',
                'Anything you post as a GitHub issue, or that is approved and posted, is public. Do not include personal or deal information.')),
            card('3. Advertising and cookies', items(
                'The site uses Google AdSense. Third-party vendors, including Google, use cookies to serve ads based on your prior visits to this site or other sites.',
                "Google's use of advertising cookies enables it and its partners to serve ads based on your visits to this site and other sites. Cookies, device identifiers and IP addresses may be processed.",
                f'<b>Opt out of personalized ads</b>: use {ext(ADS_SETTINGS, "Google Ads Settings")}. For other vendors, use {ext(ABOUT_ADS, "aboutads.info")}.',
                '<b>Refuse cookies</b>: you can block or delete cookies in your browser settings. The calculator still works.',
                f'More information: {ext(GOOGLE_ADS, "Google advertising and cookies")} · {ext(GOOGLE_PARTNER, "How Google uses information from partner sites")}')),
            card('4. Access logs',
                 f'    <p>The site is hosted on GitHub Pages. GitHub logs and stores visitor IP addresses for security purposes ({ext(GITHUB_PRIVACY, "GitHub Privacy Statement")}). The operator does not receive these logs and does not use a separate analytics tool.</p>'),
            card('5. Third parties and transfers',
                 '    <p>The operator does not sell your personal information or give it to third parties. Google and GitHub process the information in sections 3 and 4, and Cloudflare and GitHub process feedback-form data in section 2; this may happen in the United States or other countries.</p>'),
            card('6. Your rights',
                 '    <p>You can ask to access, correct, delete or stop the use of personal information in messages you sent us. Email us at the address on the <a href="./contact.html">contact page</a>.</p>'),
            card('7. Privacy contact',
                 '    <p>Operator: Yeoni · {email}</p>'),
            card('8. Changes',
                 '    <p>If this policy changes, the changes and the new effective date will be shown on this page.</p>'),
        ]),
    },
}

CONTACT = {
    'ko': {
        'title': '문의 | 물류·관세 실무 계산기',
        'desc': '물류·관세 실무 계산기 문의 안내. 오류 제보, 기능 제안, HS·운임·FTA 데이터 요청, 개인정보 관련 요청을 메일로 받습니다.',
        'inner': lambda: '\n\n'.join([
            hero('문의', '오류 제보, 기능 제안, 데이터 요청을 받습니다. 편한 방법으로 보내 주세요.'),
            card('메일', '    <p>{email}</p>\n    <p>운영자 Yeoni가 직접 확인합니다. 개인정보 열람·삭제 요청도 이 메일로 보내 주세요.</p>'),
            card('다른 방법', items(
                '<b>의견개진 코너</b>: <a href="./index.html#fb_card">계산기 화면 아래</a>에서 의견 유형과 관련 탭을 고르면 메일 내용이 자동으로 정리됩니다.',
                f'<b>GitHub 이슈</b>: {ext(ISSUES_URL, "이슈 남기기")} (GitHub 로그인 필요, 내용은 공개됩니다)')),
            card('이렇게 보내 주시면 빨라요', items(
                '<b>오류 제보</b>: 탭 이름, 입력한 값, 나온 결과, 예상한 결과',
                '<b>데이터 요청</b>: HS 번호나 품목명, 협정·터미널·구간 이름, 근거 고시나 공지 주소',
                '거래처 이름이나 실제 단가처럼 민감한 정보는 빼고 보내 주세요.')),
            card('안내', '    <p>개별 거래의 품목분류·세액 확정이나 통관 대행은 하지 않습니다. 확정이 필요한 내용은 관세청이나 관세사에게 확인해 주세요.</p>'),
        ]),
    },
    'en': {
        'title': 'Contact | Logistics & Customs Calculator',
        'desc': 'Contact the Logistics & Customs Calculator to report an error, suggest a feature, request data or make a privacy request.',
        'inner': lambda: '\n\n'.join([
            hero('Contact', 'Error reports, feature ideas and data requests are welcome.'),
            card('Email', '    <p>{email}</p>\n    <p>Messages go directly to the operator, Yeoni. Use the same address for privacy requests.</p>'),
            card('Other ways', items(
                '<b>Feedback form</b>: at the <a href="./index.html#fb_card">bottom of the calculator</a>, choose a type and a tab, and the email is prepared for you.',
                f'<b>GitHub issue</b>: {ext(ISSUES_URL, "open an issue")} (GitHub sign-in required, and the content is public)')),
            card('What to include', items(
                '<b>Errors</b>: the tab, your entries, the result you got and the result you expected',
                '<b>Data requests</b>: the HS code or product, agreement, terminal or route, and a link to the official source',
                'Please leave out sensitive details such as customer names and actual prices.')),
            card('Please note', '    <p>We do not give binding tariff classifications or duty amounts, and we do not act as a customs broker. Confirm these with customs or a licensed broker.</p>'),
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
