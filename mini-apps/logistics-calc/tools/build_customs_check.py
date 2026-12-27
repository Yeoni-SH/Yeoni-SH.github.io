#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
8번 탭(세관장확인) 데이터 빌드 스크립트
- 공식 엑셀 3개를 읽어 계산기 원본의 <script id="cc_data"> 블록을 새로 쓴다.
  --notice : 세관장확인고시 별표 2의2 (HSK 10단위로 연계되는 물품의 수입요건)
  --hsk    : 관세ㆍ통계통합품목분류표 별표 (현행 HSK 10단위 번호·호 품명)
  --public : 통합공고 별표 2 (수입요령)
- 받는 곳: 국가법령정보센터(www.law.go.kr) 각 행정규칙의 「첨부파일」
- 고시가 바뀌면 META의 고시번호·시행일과 검산 건수를 함께 고친다.

실행: python3 mini-apps/logistics-calc/tools/build_customs_check.py --notice a.xlsx --hsk b.xlsx --public c.xlsx
"""
import argparse
import collections
import json
import os
import re

import openpyxl

APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')
META = {
    'notice': '관세청고시 제2026-46호', 'noticeFrom': '2026-07-16',
    'pub': '산업통상부고시 제2026-126호', 'pubFrom': '2026-10-30',
    'hsk': '관세ㆍ통계통합품목분류표 고시 제2026-34호', 'checked': '2026-12-27',
}
NOTICE_ROWS = 7377   # 관세청 입안계획서의 「법령별 산정」 수입 건수

# 통합공고는 같은 법을 여러 표기로 적는다. 공백·가운뎃점을 뺀 이름으로 묶은 뒤 아래 이름으로 표시한다.
PUB_NAME = {
    '자원의절약과재활용촉진에관한법률': '자원의 절약과 재활용촉진에 관한 법률',
    '전기전자제품및자동차의자원순환에관한법률': '전기ㆍ전자제품 및 자동차의 자원순환에 관한 법률',
    '석유및석유대체연료사업법': '석유 및 석유대체연료 사업법',
    '총포도검화약류등의안전관리에관한법률': '총포ㆍ도검ㆍ화약류 등의 안전관리에 관한 법률',
    '총포도검화약류등안전관리에관한법률': '총포ㆍ도검ㆍ화약류 등의 안전관리에 관한 법률',
    '화학무기생물무기의금지와특정화학물질생물작용제등의제조수출입규제등에관한법률':
        '화학무기ㆍ생물무기의 금지와 특정화학물질ㆍ생물작용제 등의 제조ㆍ수출입규제 등에 관한 법률',
    '화학무기생물무기의금지와특정화학물질생물작용제등의제조수출입규제등에관한법률제12조':
        '화학무기ㆍ생물무기의 금지와 특정화학물질ㆍ생물작용제 등의 제조ㆍ수출입규제 등에 관한 법률',
    '고압가스안전관리법률': '고압가스 안전관리법', '고압가스안전관리법': '고압가스 안전관리법',
    '어린이제품안전특별법': '어린이제품 안전 특별법', '수산생물질병관리법': '수산생물질병 관리법',
    '계량에관한법률': '계량에 관한 법률', '에너지이용합리화법': '에너지이용 합리화법',
    '생물다양성보전및이용에관한법률': '생물다양성보전 및 이용에 관한 법률',
    '야생생물보호및관리에관한법률': '야생생물 보호 및 관리에 관한 법률',
    '액화석유가스의안전관리및사업법': '액화석유가스의 안전관리 및 사업법',
    '마약류관리에관한법률': '마약류 관리에 관한 법률', '가축전염병예방법': '가축전염병 예방법',
    '인체조직안전및관리등에관한법률': '인체조직안전 및 관리 등에 관한 법률',
    '폐기물의국가간이동및그처리에관한법률': '폐기물의 국가 간 이동 및 그 처리에 관한 법률',
    '소음진동규제법': '소음ㆍ진동관리법', '소음진동관리법': '소음ㆍ진동관리법',
    '농농수산물품질관리법': '농수산물 품질관리법', '농수산물품질관리법': '농수산물 품질관리법',
    '낚시관리및육성법': '낚시 관리 및 육성법',
    'CCSBT협약남방참다랑어보존위원회(CCSBT)남방참다랑어어획증명제도의이행(해수부고시)': 'CCSBT협약',
    '지방세법제64조': '지방세법', '지방세법시행령제71조': '지방세법',
}
# 한 칸에 두 법을 붙여 적은 경우
PUB_SPLIT = [
    ('자원의절약과재활용촉진에관한법률 전기전자제품', '자원의절약과재활용촉진에관한법률,전기전자제품'),
    ('식물방역법 가축전염병', '식물방역법,가축전염병'), ('CCSBT협약 CCAMLR협약', 'CCSBT협약,CCAMLR협약'),
    ('사료관리법 식물방역법', '사료관리법,식물방역법'), ('비료관리법 가축전염병', '비료관리법,가축전염병'),
    ('약사법 또는 화장품법', '약사법,화장품법'),
    ('전기용품 및 생활용품 안전관리법 하수도법(주방용오물분쇄기에 한함)', '전기용품 및 생활용품 안전관리법,하수도법'),
]


def rows(path):
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets[0]
    return list(ws.iter_rows(values_only=True))


def digits(v):
    return re.sub(r'\D', '', str(v or ''))


def key(s):
    return re.sub(r'[\s·ㆍ․‧・「」]', '', s)


def one(s):
    return re.sub(r'\s+', ' ', str(s or '')).strip()


def b36(n):
    s = ''
    while True:
        n, r = divmod(n, 36)
        s = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + s
        if not n:
            return s


class Index(dict):
    def of(self, v):
        return self.setdefault(v, len(self))


def read_hsk(path):
    codes, heads, cur = {}, {}, ['', '', '', '']
    for r in rows(path):
        cells = [str(c).strip() if c is not None else '' for c in r[:4]]
        if not any(cells) or not all(re.fullmatch(r'\d*', c) for c in cells):
            continue
        for k in range(4):
            if cells[k]:
                cur[k:] = [cells[k]] + [''] * (3 - k)
        d = ''.join(cur)
        if len(cells[0]) == 4:
            heads.setdefault(cells[0], one(r[4]))
        if len(d) == 10:
            codes[d] = one(r[5])          # 영문 품명
    return codes, heads


def clean_lines(text):
    out = []
    for i, line in enumerate(str(text).split('\n')):
        line = re.sub(r'[ \t\u00a0]+', ' ', line).strip()
        if i == 0 and re.fullmatch(r'\[.*\]', line):
            continue                      # 첫 줄의 [법령명]은 화면에서 따로 보여 준다
        line = re.sub(r'^[.·]\s+', '', line)
        if line:
            out.append(line)
    return out


def main():
    ap = argparse.ArgumentParser()
    for a in ('notice', 'hsk', 'public'):
        ap.add_argument('--' + a, required=True)
    args = ap.parse_args()

    hsk, heads = read_hsk(args.hsk)
    notice = [r for r in rows(args.notice) if len(digits(r[0])) == 10 and r[3]]
    assert len(notice) == NOTICE_ROWS, f'별표 2의2 건수 {len(notice)} (기대 {NOTICE_ROWS})'

    laws, lines, texts = Index(), Index(), Index()
    subj, names = collections.OrderedDict(), {}
    for code, name, req, law in (r[:4] for r in notice):
        d = digits(code)
        assert d in hsk, f'현행 HSK에 없는 번호: {code}'
        entry = b36(laws.of(one(law))) + ':' + '.'.join(b36(lines.of(x)) for x in clean_lines(req))
        t = texts.of(entry)
        if t not in subj.setdefault(d, []):
            subj[d].append(t)
        if len(one(name)) > len(names.get(d, '')):
            names[d] = one(name)

    # 통합공고: 10자리보다 짧은 번호는 그 아래 모든 10단위에 적용한다
    pub = collections.defaultdict(set)
    for r in rows(args.public)[1:]:
        d, law = digits(r[1]), one(r[4])
        if len(d) < 4 or not law:
            continue
        for a, b in PUB_SPLIT:
            law = law.replace(a, b)
        found = {PUB_NAME.get(key(x), one(x)) for x in law.split(',') if x.strip()}
        for c in ([d] if d in hsk else [h for h in hsk if len(d) < 10 and h.startswith(d)]):
            pub[c] |= found
    law_keys = {key(x): x for x in laws}
    law_list = list(laws)
    pub_laws, pub_sets, pub_only = Index(), Index(), {}
    for c in sorted(pub):
        mine = {key(law_list[int(list(texts)[t].split(':')[0], 36)]) for t in subj.get(c, [])}
        rest = sorted({law_keys.get(key(x), x) for x in pub[c] if key(x) not in mine})
        if rest:
            pub_only[c] = pub_sets.of('.'.join(b36(pub_laws.of(x)) for x in rest))

    by4 = collections.defaultdict(lambda: [[], '', ''])
    for c in sorted(hsk):
        g = by4[c[:4]]
        if c in subj:
            g[0].append(f"{c[4:]}|{names[c]}|{'.'.join(b36(t) for t in subj[c])}|{hsk[c]}")
        else:
            g[1] += c[4:]
        if c in pub_only:
            g[2] += c[4:] + b36(pub_only[c]).rjust(2, '0')
    assert len(pub_sets) < 36 * 36
    data = {
        'meta': dict(META, rows=len(notice), codes=len(subj), laws=len(laws), hskCount=len(hsk)),
        'laws': law_list, 'lines': list(lines), 'texts': list(texts),
        'pubLaws': list(pub_laws), 'pubSets': list(pub_sets),
        'heads': {h: heads[h] for h in sorted(by4)}, 'hs': {h: by4[h] for h in sorted(by4)},
    }
    body = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    # 한 줄이 지나치게 길지 않게 큰 묶음마다 줄을 나눈다
    for k in ('laws', 'lines', 'texts', 'pubLaws', 'pubSets', 'heads', 'hs'):
        body = body.replace(f',"{k}":', f',\n"{k}":', 1)
    block = f'<script type="application/json" id="cc_data">\n{body}\n</script>'

    with open(APP, encoding='utf-8') as f:
        page = f.read()
    page, n = re.subn(r'<script type="application/json" id="cc_data">\n.*?\n</script>', lambda m: block, page, flags=re.S)
    assert n == 1, 'cc_data 블록을 찾지 못했습니다'
    with open(APP, 'w', encoding='utf-8') as f:
        f.write(page)
    print(data['meta'], 'pub-only', len(pub_only), 'pubLaws', len(pub_laws), 'KB', len(block.encode()) // 1024)
    print(list(pub_laws))


if __name__ == '__main__':
    main()
