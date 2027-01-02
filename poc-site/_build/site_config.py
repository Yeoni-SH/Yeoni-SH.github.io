# -*- coding: utf-8 -*-
"""
사이트 주소 설정 — 도메인이 바뀌면 SITE_BASE 한 줄만 고친다.
canonical · hreflang · og · sitemap.xml · robots.txt 의 절대 주소가 모두 이 값을 쓴다.
"""

# 끝에 '/'를 붙이지 않는다. 예: 'https://yeonilogi.com'
SITE_BASE = 'https://yeonilogi.com'

# 계산기·소개·가이드 목록 페이지의 sitemap 수정일. 화면이 바뀌면 함께 고친다.
SITE_UPDATED = '2027-01-02'

# 개인정보 관련 요청을 받는 연락처(개인정보 보호법 제30조 제1항 제6호).
# 개인정보처리방침 7항에만 표시한다. 일반 문의는 의견개진 코너로만 받는다(상광 요청 2026-12-27).
PRIVACY_EMAIL = 'seserea2@naver.com'

# 개인정보처리방침 7항에 표시하는 보호책임자 이름(한·영). 실명으로 바꿀 때는 이 두 줄만 고친다.
# 개인정보 보호법 제30조 제1항 제6호는 보호책임자의 성명 또는 담당 부서의 명칭과 연락처를 적도록 한다.
PRIVACY_OFFICER_KO = '운영자 Yeoni'
PRIVACY_OFFICER_EN = 'Yeoni (site operator)'

# Google AdSense 게시자 ID · 로더 스크립트 · ads.txt
# 스크립트는 공개 HTML(한·영 계산기·소개·가이드)의 <head>에 한 번만 들어간다(피클 미니앱 · 개인정보처리방침 · 문의 제외).
ADSENSE_PUBLISHER_ID = 'pub-5990051991007008'
ADSENSE_CLIENT = f'ca-{ADSENSE_PUBLISHER_ID}'
ADSENSE_SCRIPT = (
    f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_CLIENT}"\n'
    '     crossorigin="anonymous"></script>'
)
ADS_TXT = f'google.com, {ADSENSE_PUBLISHER_ID}, DIRECT, f08c47fec0942fa0\n'

# GoatCounter 방문 분석 — 계정 이름(https://계정이름.goatcounter.com). 쿠키를 쓰지 않는다.
# 스크립트는 한·영 모든 공개 페이지의 <head>에 한 번만 들어간다(피클 미니앱 제외).
STATS_CODE = 'yeonilogi'
STATS_SCRIPT = (
    f'<script async src="https://gc.zgo.at/count.js" data-goatcounter="https://{STATS_CODE}.goatcounter.com/count"></script>'
)
