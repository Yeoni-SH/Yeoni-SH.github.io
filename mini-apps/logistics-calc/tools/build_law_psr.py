#!/usr/bin/env python3
"""7번 탭 품목별 원산지결정기준(FTAPASS_PSR_DB) 중 필리핀·UAE를 시행규칙 별표로 채운다.

자료: 「자유무역협정의 이행을 위한 관세법의 특례에 관한 법률 시행규칙」 별표 15의9(필리핀)·15의10(UAE) PDF
      (국가법령정보센터). 파일 이름은 ph.pdf, ae.pdf로 저장한다.
실행: python3 build_law_psr.py <별표 폴더>          (pip install pdfplumber)
      FTAPASS_PSR_DB에 있는 HS 6단위에 두 협정의 기준을 넣고, 새 원문은 FTAPASS_PSR_TEXTS 뒤에 붙인다.
주의: 원문은 줄바꿈 때문에 띄어쓰기가 깨져 있어 SPECIAL에 원문 그대로 다시 적는다. 처음 보는 문구가 나오면 멈춘다.
      에콰도르는 시행규칙 별표가 아직 없다. 별표가 생기면 AGR에 추가한다.
"""
import json
import os
import re
import sys

import pdfplumber

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')
PH_RVC, AE_RVC = '체약당사국 내에서 발생한 부가가치가', '인정가치포함비율이'
AGR = {'ph': ('HS2017', PH_RVC), 'ae': ('HS2022', AE_RVC)}
AE_GENERAL = '4단위 세번변경기준 또는 인정가치포함비율이 40퍼센트 이상일 것 ※ 별표에 따로 정한 기준이 없는 품목의 일반기준(제1호나목)'

_CTH40 = f'4단위 세번변경기준 또는 {PH_RVC} 40퍼센트 이상일 것'
_PART45 = f'나. 부분품: {PH_RVC} 45퍼센트 이상일 것'
_MILK = '우유원료 중 비체약당사국으로부터 수입된 우유원료 총중량이 50퍼센트를 초과하지 않는 경우로 한정한다'
_NUT = '제0802.31호, 제0802.32호, 제0802.41호, 제0802.42호 및 제0802.90호는 완전생산기준인 경우로 한정한다'
_AE_GINSENG = '제1211.20호의 인삼제품 및 제1302.19호의 인삼제품은 제외한다'
# 품목 구분이 있는 기준은 구분마다 한 줄. 계산기는 첫 줄을 기본으로 고르므로 엄격한 쪽을 먼저 둔다
SPECIAL = [
    [f'6단위 세번변경기준 또는 {PH_RVC} 40퍼센트 이상일 것 또는 제8542호의 복합부품집적회로(MCOs)가 아닌 물품에서 복합부품집적회로(MCOs)로 변경된 것'],
    [f'4단위 세번변경기준(제0403호는 {_MILK}) 또는 {PH_RVC} 45퍼센트 이상일 것'],
    [f'4단위 세번변경기준(제0406.30호는 {_MILK}) 또는 {PH_RVC} 45퍼센트 이상일 것'],
    ['2단위 세번변경기준(제1211.20호의 것은 제외한다)'],
    [f'4단위 세번변경기준(제12류는 완전생산기준인 경우로 한정한다) 또는 {PH_RVC} 40퍼센트 이상일 것(제12류는 완전생산기준인 경우로 한정한다)'],
    ['가. 한국의 제1904.90.1010호, 제1904.90.1090호: 4단위 세번변경기준. 다만, 비원산지 재료가 해당 물품의 소호와 다른 소호로 분류되지 않는 한 최소허용기준은 그 물품의 생산에 사용된 비체약당사국으로부터 수입된 비원산지 재료에는 적용되지 않는다. 또는 ' + f'{PH_RVC} 40퍼센트 이상일 것',
     f'나. 기타: {_CTH40}'],
    [f'가. 한국의 제2005.99.1000호: {PH_RVC} 60퍼센트 이상일 것', f'나. 기타: {PH_RVC} 40퍼센트 이상일 것'],
    [f'{PH_RVC} 40퍼센트 이상일 것(제12류의 것은 완전생산기준인 경우로 한정한다)'],
    [f'4단위 세번변경기준({_NUT}) 또는 {PH_RVC} 40퍼센트 이상일 것({_NUT})'],
    [f'{PH_RVC} 40퍼센트 이상일 것(제1211.20호, 제1212.21호, 제1302.14호 및 제1302.19호는 완전생산기준인 경우로 한정한다)'],
    [f'4단위 세번변경기준(제1211.20호 및 제1302.19호의 것은 제외한다) 또는 {PH_RVC} 40퍼센트 이상일 것'],
    [f'가. 서스펜션 시스템(쇼크업소버를 포함한다): {_CTH40}', _PART45],
    [f'가. 방열기: {_CTH40}', _PART45],
    [f'1. 물품과 그 부분품 또는 부속품이 동일한 호에 분류되는 경우: 6단위 세번변경기준 또는 {AE_RVC} 40퍼센트 이상일 것',
     f'2. 제1호 외의 경우: 4단위 세번변경기준 또는 {AE_RVC} 40퍼센트 이상일 것'],
    [f'2단위 세번변경기준({_AE_GINSENG}) 또는 {AE_RVC} 40퍼센트 이상일 것'],
    ['2단위 세번변경기준(제1006호의 것은 제외한다)'],
    ['4단위 세번변경기준(제1211.20호의 인삼제품은 제외한다)'],
    [f'2단위 세번변경기준(제4류의 재료는 제외한다) 또는 {AE_RVC} 40퍼센트 이상일 것(제4류의 재료는 제외한다)'],
    ['1. 김: 2단위 세번변경기준(제1212.21호 및 제1212.29호의 것은 제외한다)', f'2. 제1호 외의 경우: 2단위 세번변경기준 또는 {AE_RVC} 40퍼센트 이상일 것'],
]


def squeeze(s):
    return re.sub(r'\s+', '', s)


KNOWN = {squeeze(''.join(x)): x for x in SPECIAL}


def rows(path):
    """별표 PDF → [류, 호, 소호, 기준]. 쪽 경계에서 잘린 칸은 앞 쪽의 행에 이어 붙인다"""
    out, started, open_row = [], False, False
    for page in pdfplumber.open(path).pages:
        v = [e for e in page.edges if e['orientation'] == 'v' and e['height'] > 8]
        h = [e['top'] for e in page.edges if e['orientation'] == 'h']
        if not v:
            continue
        top, bottom = min(e['top'] for e in v), max(e['bottom'] for e in v)
        has_top, has_bottom = (any(abs(y - edge) < 3 for y in h) for edge in (top, bottom))
        extra = [y for y, has in ((top, has_top), (bottom, has_bottom)) if not has]
        first = True
        for table in page.extract_tables({'explicit_horizontal_lines': extra} if extra else {}):
            for row in table:
                row = [(x or '').strip() for x in row]
                if '품목번호' in squeeze(row[0]):
                    started = True
                elif started and row[0] != '류' and not re.match(r'제\s*\d+\s*부', row[0]):
                    if first and open_row and not has_top:
                        out[-1] = ['\n'.join(x for x in pair if x) for pair in zip(out[-1], row)]
                    else:
                        out.append(row)
                first = False
        if started:
            open_row = not has_bottom
    return out


def rules(path):
    """{HS 2·4·6단위: 붙여 쓴 원문}"""
    table = {}
    for *labels, text in rows(path):
        # '다만, 이 류에 분류되는 물품 중 아래 호…' 단서는 표 읽는 법이라 뺀다
        text = re.sub(r'다만,이[류호]에분류되는물품중아래.*$', '', squeeze(text))
        for label in '\n'.join(labels).split():
            table[label.replace('.', '')] = text
    return table


def code(text, agr):
    """원문 → 기준기호(CTH or BD 40% ...)"""
    body = re.sub(r'^[가나\d]\.[^:]*:', '', squeeze(re.sub(r'\([^)]*\)|※.*', '', text)))   # 앞의 품목 구분은 뺀다
    out = []
    for alt in body.split('또는'):
        toks = []
        for m in re.finditer(r'완전생산기준|([246])단위세번변경기준|부가가치가(\d+)퍼센트|비율이(\d+)퍼센트|로변경된것', alt):
            pct = m.group(2) or m.group(3)
            toks.append({'2': 'CC', '4': 'CTH', '6': 'CTSH'}[m.group(1)] if m.group(1) else f'BD {pct}%' if pct else
                        'WO' if m.group(0) == '완전생산기준' else 'Other')
        if not toks:
            sys.exit('기준기호로 바꾸지 못한 문구: ' + alt)
        out.append('+'.join(toks))
        if agr == 'ph' and 'BD' in out[-1]:       # 필리핀은 공제법·집적법 중 선택
            out.append(out[-1].replace('BD', 'BU'))
    return ' or '.join(out)


def entries(text, agr):
    rvc = AGR[agr][1]
    if text in KNOWN:
        parts = KNOWN[text]
    else:
        plain = re.sub(r'([246])단위세번변경기준', r'\1단위 세번변경기준', text)
        plain = re.sub(squeeze(rvc) + r'(\d+)퍼센트이상일것', lambda m: f'{rvc} {m.group(1)}퍼센트 이상일 것', plain)
        plain = re.sub(r'(?<=[준것])(또는|그리고)', r' \1 ', plain)
        # 규칙만으로 띄어쓰기를 되살릴 수 있는 문구인지 확인
        if not re.fullmatch(rf'(완전생산기준|\d단위 세번변경기준|{rvc} \d+퍼센트 이상일 것)( (또는|그리고) (\d단위 세번변경기준|{rvc} \d+퍼센트 이상일 것))*', plain):
            sys.exit('SPECIAL에 없는 문구: ' + text)
        parts = [plain]
    found = [(code(p, agr), p) for p in parts]
    rank = lambda c: ('CTSH' in c, -max([int(x) for x in re.findall(r'(\d+)%', c)] or [0]))
    return sorted(found, key=lambda e: rank(e[0]))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(SRC, encoding='utf-8') as f:
        src = f.read()
    block = re.search(r'const FTAPASS_PSR_DB = \{\n(.*?)\n\};', src, re.S)
    db = {m.group(1): json.loads(m.group(2)) for m in re.finditer(r'^  "(\d{6})": (\{.*?\}),?$', block.group(1), re.M)}
    text_block = re.search(r'const FTAPASS_PSR_TEXTS = \[\n(.*?)\n\];', src, re.S)
    texts = json.loads('[' + text_block.group(1).rstrip(',') + ']')
    index = {}
    for i, (ko, en) in enumerate(texts):
        if not en:
            index.setdefault(ko, i)
    added, skipped = 0, []
    for agr, (year, _) in AGR.items():
        table = rules(os.path.join(sys.argv[1], agr + '.pdf'))
        for hs, row in db.items():
            row.pop(agr, None)
            text = next((table[hs[:n]] for n in (6, 4, 2) if table.get(hs[:n])), None)
            if text:
                found = entries(text, agr)
            elif agr == 'ae':
                found = [(code(AE_GENERAL, agr), AE_GENERAL)]
            else:
                skipped.append(hs)
                continue
            row[agr] = []
            for symbol, ko in found:
                if ko not in index:
                    index[ko] = len(texts)
                    texts.append([ko, ''])
                    added += 1
                row[agr].append([symbol, index[ko], year])
    dump = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
    lines = ',\n'.join(f'  "{h}": {dump(row)}' for h, row in db.items())
    src = src.replace(block.group(0), 'const FTAPASS_PSR_DB = {\n' + lines + '\n};')
    if added:
        tail = ',\n'.join('  ' + json.dumps(t, ensure_ascii=False) for t in texts[-added:])
        src = src.replace(text_block.group(0), text_block.group(0)[:-3].rstrip(',') + ',\n' + tail + '\n];')
    with open(SRC, 'w', encoding='utf-8') as f:
        f.write(src)
    print(f'HS {len(db)}개, 새 원문 {added}개, 필리핀 별표에 없는 번호 {skipped}')


if __name__ == '__main__':
    main()
