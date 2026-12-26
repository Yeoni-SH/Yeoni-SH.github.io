# -*- coding: utf-8 -*-
"""
사이트 주소 설정 — 도메인이 바뀌면 SITE_BASE 한 줄만 고친다.
canonical · hreflang · og · sitemap.xml · robots.txt 의 절대 주소가 모두 이 값을 쓴다.
"""

# 끝에 '/'를 붙이지 않는다. 예: 'https://yeonilogi.com'
SITE_BASE = 'https://yeonilogi.com'

# 계산기·소개·가이드 목록 페이지의 sitemap 수정일. 화면이 바뀌면 함께 고친다.
SITE_UPDATED = '2026-12-27'

# Google AdSense 게시자 ID · 로더 스크립트 · ads.txt
# 스크립트는 공개 HTML(한·영 계산기·소개·가이드)의 <head>에 한 번만 들어간다(피클 미니앱 · 개인정보처리방침 · 문의 제외).
ADSENSE_PUBLISHER_ID = 'pub-5990051991007008'
ADSENSE_CLIENT = f'ca-{ADSENSE_PUBLISHER_ID}'
ADSENSE_SCRIPT = (
    f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_CLIENT}"\n'
    '     crossorigin="anonymous"></script>'
)
ADS_TXT = f'google.com, {ADSENSE_PUBLISHER_ID}, DIRECT, f08c47fec0942fa0\n'
