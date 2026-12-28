#!/usr/bin/env python3
"""7번 탭 협정세율(FTA_RATE_DB · FTA_RATE_PARTY)을 시행령 별표 원본으로 다시 만든다.

자료: 「자유무역협정의 이행을 위한 관세법의 특례에 관한 법률 시행령」 별표 엑셀(국가법령정보센터).
      별표 번호를 파일 이름으로 저장한다(1.xls, 17의2.xls, 17의8.xlsx ...).
실행: python3 build_fta_rates.py <별표 폴더>          (pip install xlrd openpyxl)
      HS_PRESETS에 있는 HSK 10단위를 모두 읽어 원본 index.html의 두 줄을 바꿔 쓴다.
      일부 협정만 고칠 때는 뒤에 협정 코드를 쉼표로 적는다(ph,ae,ec). 나머지 협정 값은 그대로 둔다.
주의: COLS의 열 번호는 2026·2027년 기준이다. 연도가 바뀌면 별표 머리글을 보고 함께 옮긴다.
"""
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import openpyxl
import xlrd

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')

# 협정: (별표 번호, 2026년 열, 2027년 열). 열은 HSK 번호가 0번. None은 당사국별 별표(rate()에서 따로 처리)
COLS = {
    'cl': ('1', 2, 2), 'sg': ('2', 2, 2), 'efta': ('3', None, None), 'asean': ('4', 2, 2),
    'in': ('6', 2, 2), 'eu': ('7', 4, 5), 'pe': ('8', 3, 4), 'us': ('10', 3, 4), 'tr': ('11', 2, 2),
    'co': ('12', 3, 4), 'au': ('13', 3, 4), 'ca': ('14', 3, 4), 'nz': ('15', 3, 4), 'vn': ('16', 3, 4),
    'cn': ('17', 3, 4), 'cen': ('17의2', None, None), 'uk': ('17의3', 4, 5), 'id': ('17의4', 5, 6),
    'il': ('17의5', 6, 7), 'rcep': ('17의6', None, None), 'kh': ('17의7', 6, 7),
    'ph': ('17의8', 4, 5), 'ae': ('17의9', 2, 3), 'ec': ('17의10', 2, 3),
}
SHEET = {'ph': 1}                                 # 필리핀은 둘째 시트가 2025년 이후 세율
PARTY_COLS = {'cen': (3, 4), 'rcep': (6, 7)}      # 시트 = 당사국
EFTA_PARTIES = ('공통', '스위스', '노르웨이', '아이슬란드')


def cell(v):
    """칸 값 → 숫자, 'x'(미양허), 'c:원문'(복합세율), None(빈칸)"""
    s = re.sub(r'\s+', ' ', str(v)).strip().replace('％', '%').replace('㎏', 'kg')
    if not s:
        return None
    if '미양허' in s or s in ('-', '미 양허'):
        return 'x'
    try:
        f = round(float(s.replace('%', '')), 4)
    except ValueError:
        return 'c:' + s
    return int(f) if f == int(f) else f


def sheets(path):
    """별표 엑셀 → (시트 이름, 행 목록)"""
    if path.endswith('.xlsx'):
        for sheet in openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets:
            yield sheet.title, [['' if v is None else v for v in row] for row in sheet.iter_rows(values_only=True)]
    else:
        book = xlrd.open_workbook(path, on_demand=True)
        for name in book.sheet_names():
            sheet = book.sheet_by_name(name)
            yield name, [sheet.row_values(i) for i in range(sheet.nrows)]


def load(job):
    """별표 1개 → {시트: {HSK 10단위: [행, ...]}} (번호 아래 이어지는 빈 번호 행은 세부 용도 행)"""
    agr, path = job
    out = {}
    for name, rows in sheets(path):
        table, cur = {}, None
        for row in rows:
            code = '%d' % row[0] if isinstance(row[0], float) else re.sub(r'\D', '', str(row[0]))
            code = code.zfill(10) if len(code) == 9 else code
            if len(code) == 10:
                cur = code
                table.setdefault(code, []).append(row)
            elif not code and cur and str(row[1]).strip():
                table[cur].append(row)
            else:
                cur = None
        out[name] = table
    return agr, out


def agg(values):
    """여러 행의 세율을 한 값으로: 같으면 그 값, 다르면 '낮은~높은', 일부 미양허면 '/x'"""
    nums, excluded, compound = [], False, []
    for v in values:
        if v is None:
            continue
        if isinstance(v, (int, float)):
            nums.append(v)
        elif v == 'x':
            excluded = True
        elif v.startswith('c:'):
            if v[2:] not in compound:
                compound.append(v[2:])
        else:
            if v.endswith('/x'):
                excluded, v = True, v[:-2]
            nums += [float(x) for x in v.split('~')]
    if compound:
        return 'c:' + ' / '.join(compound)
    if not nums:
        return 'x' if excluded else None
    lo, hi = min(nums), max(nums)
    base = lo if lo == hi else '%g~%g' % (lo, hi)
    if excluded:
        return (base if isinstance(base, str) else '%g' % base) + '/x'
    return base


def text(v):
    """당사국별 안내 문구용 표기"""
    if v is None:
        return '-'
    if v == 'x':
        return '미양허'
    if isinstance(v, str):
        if v.startswith('c:'):
            return v[2:]
        return v[:-2] + '% / 미양허' if v.endswith('/x') else v + '%'
    return '%g%%' % v


def column(rows, i):
    return agg([cell(r[i]) for r in rows if i < len(r)])


def rate(tables, agr, hsk):
    """(세율 [2026, 2027], 당사국별 문구 또는 None)"""
    if agr in PARTY_COLS:
        now, nxt = PARTY_COLS[agr]
        parties = [(name, column(t[hsk], now), column(t[hsk], nxt)) for name, t in tables[agr].items() if hsk in t]
        if not parties:
            return None, None
        both = [agg([p[1] for p in parties]), agg([p[2] for p in parties])]
        if len({p[1:] for p in parties}) == 1:
            return both, None
        return both, ' · '.join(f'{n} {text(a)}' + ('' if a == b else '→' + text(b)) for n, a, b in parties)
    rows = list(tables[agr].values())[SHEET.get(agr, 0)].get(hsk)
    if not rows:
        return None, None
    if agr == 'efta':
        cols = [column(rows, i) for i in range(2, 6)]
        value = agg(cols)
        named = [(n, v) for n, v in zip(EFTA_PARTIES, cols) if v is not None]
        differs = len({str(v) for _, v in named}) > 1
        return [value, value], ' · '.join(f'{n} {text(v)}' for n, v in named) if differs else None
    _, now, nxt = COLS[agr]
    return [column(rows, now), column(rows, nxt)], None


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    targets = sys.argv[2].split(',') if len(sys.argv) == 3 else list(COLS)
    jobs = []
    for a in targets:
        path = os.path.join(sys.argv[1], COLS[a][0] + '.xls')
        jobs.append((a, path if os.path.exists(path) else path + 'x'))
    with ProcessPoolExecutor(4) as pool:
        tables = dict(pool.map(load, jobs))
    with open(SRC, encoding='utf-8') as f:
        src = f.read()
    presets = src[src.index('const HS_PRESETS'):]
    presets = presets[:presets.index('\n];')]
    codes = sorted({re.sub(r'\D', '', h) for h in re.findall(r"\bhs: '([\d.\-]+)'", presets)})
    old = [json.loads(re.search(rf'^const {n} = (\{{.*\}});$', src, re.M).group(1)) for n in ('FTA_RATE_DB', 'FTA_RATE_PARTY')]
    db, party = ({h: {a: v for a, v in row.items() if a not in targets} for h, row in d.items() if h in codes} for d in old)
    missing = [(h, a) for h in codes for a in COLS if a not in targets and a not in db.get(h, {})]
    for hsk in codes:
        for agr in targets:
            value, note = rate(tables, agr, hsk)
            if value is None or None in value:
                missing.append((hsk, agr))
                continue
            db.setdefault(hsk, {})[agr] = value
            if note:
                party.setdefault(hsk, {})[agr] = note
    party = {h: row for h, row in party.items() if row}
    if missing:
        sys.exit(f'별표에서 찾지 못한 세율 {len(missing)}건: {missing[:10]}')
    for name, data in (('FTA_RATE_DB', db), ('FTA_RATE_PARTY', party)):
        line = f'const {name} = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';'
        src, n = re.subn(rf'^const {name} = \{{.*\}};$', lambda m: line, src, flags=re.M)
        if n != 1:
            sys.exit(f'{name} 줄을 찾지 못했습니다.')
    with open(SRC, 'w', encoding='utf-8') as f:
        f.write(src)
    print(f'{len(codes)} HSK × {len(COLS)} 협정 = {sum(map(len, db.values())):,}건, 당사국별 {len(party)}개 HSK')


if __name__ == '__main__':
    main()
