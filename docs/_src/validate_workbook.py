#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_workbook.py - контроль сумм и согласованности xlsx без openpyxl.

Только stdlib (zipfile + xml.etree). Файл открывается на чтение, ничего не пишет.

Использование:
    python3 validate_workbook.py reports/kt2-gap-roadmap-budget.xlsx
    python3 validate_workbook.py reports/kt2-gap-roadmap-budget.xlsx --kt1 docs/gap-roadmap-budget-risks.xlsx

Коды: PASS - проверка прошла, WARN - прошла, но есть замечание к оформлению/связям,
FAIL - арифметика или ссылки не сходятся.
"""
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict

NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
M = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
LIMIT = 50_000_000

results = []


def rec(kind, sheet, msg):
    results.append((kind, sheet, msg))
    print(f'[{kind}] {sheet}: {msg}')


class Book:
    def __init__(self, path):
        self.z = zipfile.ZipFile(path)
        self.shared = []
        if 'xl/sharedStrings.xml' in self.z.namelist():
            r = ET.fromstring(self.z.read('xl/sharedStrings.xml'))
            for si in r.findall('m:si', NS):
                self.shared.append(''.join(t.text or '' for t in si.iter(M + 't')))
        wb = ET.fromstring(self.z.read('xl/workbook.xml'))
        rels = ET.fromstring(self.z.read('xl/_rels/workbook.xml.rels'))
        relmap = {c.attrib['Id']: c.attrib['Target'] for c in rels}
        self.sheets = {}
        for sh in wb.find('m:sheets', NS):
            rid = sh.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']
            target = relmap[rid]
            if not target.startswith('xl/'):
                target = 'xl/' + target.lstrip('/')
            self.sheets[sh.attrib['name']] = target
        self._cache = {}

    def cells(self, name):
        """dict ref -> {'v': str|None, 'f': str|None}"""
        if name in self._cache:
            return self._cache[name]
        root = ET.fromstring(self.z.read(self.sheets[name]))
        out = {}
        for c in root.iter(M + 'c'):
            v = c.find(M + 'v')
            f = c.find(M + 'f')
            val = None
            if v is not None and v.text is not None:
                val = self.shared[int(v.text)] if c.attrib.get('t') == 's' else v.text
            out[c.attrib['r']] = {'v': val, 'f': f.text if f is not None else None,
                                  's': c.attrib.get('s')}
        self._cache[name] = out
        return out

    def sheet_xml(self, name):
        return ET.fromstring(self.z.read(self.sheets[name]))

    def num(self, sheet, ref):
        v = self.cells(sheet).get(ref, {}).get('v')
        try:
            return float(v)
        except (TypeError, ValueError):
            return None

    def txt(self, sheet, ref):
        return self.cells(sheet).get(ref, {}).get('v')

    def has_formula(self, sheet, ref):
        return self.cells(sheet).get(ref, {}).get('f') is not None


def near(a, b, tol=1.0):
    return a is not None and b is not None and abs(a - b) <= tol


def check_sheets(b):
    expected = ['01_Целевая_архитектура', '02_Gap-анализ', '03_Roadmap_TOGAF', '04_Бюджет',
                '05_Риски', '06_Требования_СБ', '07_Источники', '08_Допущения']
    missing = [s for s in expected if s not in b.sheets]
    if missing:
        rec('FAIL', 'workbook', f'нет листов: {", ".join(missing)}')
    else:
        rec('PASS', 'workbook', f'8 листов на месте: {", ".join(expected)}')


def check_styles(b):
    for name in b.sheets:
        root = b.sheet_xml(name)
        freeze = root.find('.//m:pane', NS)
        filt = root.find('m:autoFilter', NS)
        dv = root.findall('m:dataValidations/m:dataValidation', NS)
        cf = root.findall('m:conditionalFormatting', NS)
        if freeze is None:
            rec('WARN', name, 'нет закрепления строк (freeze panes)')
        if filt is None:
            rec('WARN', name, 'нет автофильтра')
        if not dv:
            rec('WARN', name, 'нет ни одного списка проверки данных (data validation)')
        if not cf:
            rec('WARN', name, 'нет условного форматирования (conditional formatting)')
    rec('PASS', 'workbook', 'проверка оформления: закрепление/фильтр/валидации/условный формат')


def sheet03(b):
    s = '03_Roadmap_TOGAF'
    rows = []
    for r in range(5, 20):
        adm = b.txt(s, f'A{r}')
        wave = b.txt(s, f'B{r}')
        start = b.num(s, f'D{r}')
        end = b.num(s, f'E{r}')
        dur = b.num(s, f'F{r}')
        dep = b.txt(s, f'G{r}')
        cg = b.txt(s, f'I{r}')
        money = b.num(s, f'K{r}')
        if adm is None:
            continue
        rows.append(dict(row=r, adm=adm, wave=wave, start=start, end=end, dur=dur,
                         dep=dep, cg=cg, money=money))
    if len(rows) != 15:
        rec('WARN', s, f'ожидалось 15 строк этапов, найдено {len(rows)}')
    bad = 0
    for x in rows:
        if None in (x['start'], x['end'], x['dur']):
            rec('FAIL', s, f'строка {x["row"]} ({x["wave"]}): пустые месяцы/длительность')
            bad += 1
            continue
        if not near(x['end'] - x['start'], x['dur'], 0.01):
            rec('FAIL', s, f'строка {x["row"]} ({x["wave"]}): длительность {x["dur"]:g} != '
                           f'{x["end"]:g}-{x["start"]:g}')
            bad += 1
        if x['end'] > 36 or x['start'] < 0:
            rec('FAIL', s, f'строка {x["row"]} ({x["wave"]}): месяцы вне 0..36')
            bad += 1
    if not bad:
        rec('PASS', s, 'все 15 строк: длительность = конец - начало, месяцы в 0..36')

    total = sum(x['money'] or 0 for x in rows)
    k20 = b.num(s, 'K20')
    if near(total, LIMIT):
        rec('PASS', s, f'сумма бюджетов этапов K5:K19 = {total:,.0f} ₽ = 50 000 000 ₽')
    else:
        rec('FAIL', s, f'сумма бюджетов этапов {total:,.0f} ₽ != 50 000 000 ₽')
    if near(k20, total):
        rec('PASS', s, f'K20 (SUM) = {k20:,.0f} ₽ совпадает с построчной суммой')
    else:
        rec('FAIL', s, f'K20 = {k20} не совпадает с построчной суммой {total:,.0f}')

    ops = [x for x in rows if (x['wave'] or '').startswith('Эксплуатация')]
    if ops and near(ops[0]['dur'], 18, 0.01) and near(ops[0]['start'], 18, 0.01) and near(ops[0]['end'], 36, 0.01):
        rec('PASS', s, 'Operations: M18-M36, 18 мес')
    else:
        rec('WARN', s, 'Operations: интервал отличается от M18-M36 / 18 мес')
    cont = [x for x in rows if (x['adm'] or '') == 'Contingency']
    if cont and near(cont[0]['start'], 0, 0.01) and near(cont[0]['end'], 36, 0.01):
        rec('PASS', s, 'Contingency: M0-M36 (36 мес), резерв в общем конверте')
    else:
        rec('WARN', s, 'Contingency не покрывает M0-M36')

    waves = [x for x in rows if (x['adm'] or '') == 'Phase G']
    if len(waves) == 5:
        rec('PASS', s, 'Phase G: 5 волн (Wave 1..5)')
    else:
        rec('WARN', s, f'Phase G: {len(waves)} строк вместо 5 волн')

    # зависимости: имя предшественника должно существовать, а месяц старта - не раньше конца
    names = {x['adm']: x for x in rows}
    names.update({x['wave']: x for x in rows})
    overlap = []
    for x in rows:
        dep = (x['dep'] or '').strip()
        if not dep or dep in ('—', '-'):
            continue
        pred = None
        for key, val in names.items():
            if key and (dep == key or dep.startswith(key) or key.startswith(dep)):
                pred = val
                break
        if pred is None:
            rec('WARN', s, f'строка {x["row"]} ({x["wave"]}): зависимость "{dep}" не найдена среди строк')
            continue
        if x['start'] is not None and pred['end'] is not None and x['start'] < pred['end']:
            overlap.append((x['wave'], dep, x['start'], pred['end']))
    if overlap:
        for w, dep, st, pe in overlap:
            rec('WARN', s, f'{w}: старт M{st:g} раньше конца "{dep}" M{pe:g} - фактически '
                           f'fast-start (SS/FS-1), а в колонке "Зависимости" это не указано')
    else:
        rec('PASS', s, 'все зависимости - чистый FS (старт не раньше конца предшественника)')

    cgs = set()
    dup = defaultdict(int)
    for x in rows:
        for tok in (x['cg'] or '').replace('.', ' ').replace(',', ' ').split():
            tok = tok.strip('();')
            if tok.startswith('CG'):
                cgs.add(tok)
                dup[tok] += 1
    need = {f'CG{i}' for i in range(10)}
    miss = sorted(need - cgs)
    if miss:
        rec('FAIL', s, f'не хватает контрольных точек: {", ".join(miss)}')
    else:
        rec('PASS', s, 'контрольные точки CG0..CG9 упомянуты в колонке "Контрольная точка"')
    dbl = sorted(k for k, v in dup.items() if v > 1)
    if dbl:
        rec('WARN', s, f'повторяются CG-метки: {", ".join(dbl)} (нумерация неоднозначна)')

    zero = [x['wave'] for x in rows if not x['cg'] or not x['money']]
    if zero:
        rec('WARN', s, f'без CG или без бюджета: {", ".join(zero)}')
    return rows


def sheet04(b):
    s = '04_Бюджет'
    det = []
    for r in range(17, 67):
        cat = b.txt(s, f'B{r}')
        if not cat:
            continue
        det.append(dict(row=r, code=b.txt(s, f'A{r}'), cat=cat, qty=b.num(s, f'E{r}'),
                        price=b.num(s, f'F{r}'), months=b.num(s, f'G{r}'),
                        amount=b.num(s, f'H{r}'), src=b.txt(s, f'I{r}'),
                        note=b.txt(s, f'J{r}')))
    if not det:
        rec('FAIL', s, 'детализация пуста')
        return
    rec('PASS', s, f'детализация: {len(det)} строк (17..66)')

    by_cat = defaultdict(float)
    bad_calc = 0
    for d in det:
        if None in (d['qty'], d['price'], d['months'], d['amount']):
            rec('FAIL', s, f'строка {d["row"]}: пустые числа')
            continue
        exp = d['qty'] * d['price'] * d['months']
        if not near(exp, d['amount'], 1.0):
            bad_calc += 1
            rec('FAIL', s, f'строка {d["row"]} ({d["code"]}): H={d["amount"]:.2f} != '
                           f'E*F*G={exp:.2f}')
        if not b.has_formula(s, f'H{d["row"]}'):
            rec('WARN', s, f'строка {d["row"]}: сумма без формулы (константа)')
        by_cat[d['cat']] += d['amount']
    if not bad_calc:
        rec('PASS', s, 'во всех строках детализации H = Кол-во * Цена * Мес')
    if all(b.has_formula(s, f'H{d["row"]}') for d in det):
        rec('PASS', s, 'колонка H детализации вся на формулах E*F*G')

    det_total = sum(by_cat.values())
    h67 = b.num(s, 'H67')
    if near(det_total, LIMIT) and near(h67, LIMIT):
        rec('PASS', s, f'итог детализации H67 = {h67:,.0f} ₽ = 50 000 000 ₽')
    else:
        rec('FAIL', s, f'итог детализации H67={h67} / сумма {det_total:,.0f} != 50 000 000 ₽')
    if 'OK' in str(b.txt(s, 'H68')):
        rec('PASS', s, 'контроль лимита H68 = OK')
    else:
        rec('WARN', s, f'контроль лимита H68 = {b.txt(s, "H68")!r}')

    # сводка
    for r in range(6, 13):
        name = b.txt(s, f'A{r}')
        val = b.num(s, f'C{r}')
        share = b.num(s, f'D{r}')
        ds = by_cat.get(name)
        if ds is None:
            rec('FAIL', s, f'сводка "{name}": нет ни одной строки детализации с таким направлением')
            continue
        if not near(val, ds, 1.0):
            rec('FAIL', s, f'сводка "{name}" C{r}={val:,.0f} != детализация {ds:,.2f}')
        elif not b.has_formula(s, f'C{r}'):
            rec('WARN', s, f'сводка "{name}" C{r} - константа вместо SUMIFS(...): сейчас совпадает, '
                           f'но при правке детализации разъедется')
        if share is not None and val:
            if abs(share - val / LIMIT) > 0.001:
                rec('FAIL', s, f'сводка "{name}" доля D{r}={share} != {val/LIMIT:.4f}')
            elif not b.has_formula(s, f'D{r}'):
                rec('WARN', s, f'сводка "{name}" доля D{r} - константа вместо C/C$13')
    c13 = b.num(s, 'C13')
    if near(c13, LIMIT):
        rec('PASS', s, f'сводка C13 = {c13:,.0f} ₽ = лимит')
    else:
        rec('FAIL', s, f'сводка C13 = {c13} != 50 000 000')
    shares = [b.num(s, f'D{r}') for r in range(6, 13)]
    if all(v is not None for v in shares) and abs(sum(shares) - 1) < 0.002:
        rec('PASS', s, f'сумма долей D6:D12 = {sum(shares):.4f} = 1')
    else:
        rec('FAIL', s, f'сумма долей D6:D12 = {sum(v or 0 for v in shares):.4f} != 1')

    years = [b.num(s, f'G{r}') for r in (6, 7, 8)]
    if all(v is not None for v in years) and near(sum(years), LIMIT):
        rec('PASS', s, f'бюджет по годам G6:G8 = {years[0]:,.0f} / {years[1]:,.0f} / {years[2]:,.0f}, '
                       f'сумма = 50 000 000 ₽')
    else:
        rec('FAIL', s, f'бюджет по годам {years} не сходится к 50 000 000 ₽')
    if all(not b.has_formula(s, f'G{r}') for r in (6, 7, 8)):
        rec('WARN', s, 'разбивка по годам G6:G8 - константы и из сроков строк не выводятся '
                       f'(нет колонок "год/фаза" в детализации) - на защите цифру нечем воспроизвести')

    cats = sorted({d['cat'] for d in det})
    sum_cats = sorted({b.txt(s, f'A{r}') for r in range(6, 13)})
    extra = [c for c in cats if c not in sum_cats]
    if extra:
        rec('FAIL', s, f'в детализации есть направления вне сводки: {", ".join(extra)}')
    codes = [d['code'] for d in det]
    if len(codes) != len(set(codes)):
        rec('FAIL', s, 'повторяются коды статей в колонке A')
    else:
        rec('PASS', s, f'коды статей уникальны ({len(codes)} шт.)')

    n_est = sum(1 for d in det if 'нужен КП' in (d['note'] or '') or (d['src'] or '') == 'КП')
    n_vendor = sum(1 for d in det if 'по запросу' in (d['note'] or ''))
    est_sum = sum(d['amount'] for d in det
                  if 'нужен КП' in (d['note'] or '') or 'по запросу' in (d['note'] or ''))
    if n_est + n_vendor:
        rec('WARN', s, f'{n_est + n_vendor} строк ({est_sum:,.0f} ₽ = {est_sum/LIMIT:.1%}) без '
                       f'подтверждённой цены: "нужен КП" / "цена по запросу"')
    cloud = by_cat.get('Облачная инфраструктура (36 мес.)', 0)
    if any('yandex.cloud' in (d['src'] or '') for d in det):
        rec('PASS', s, f'облачные строки со ссылкой на прайс: {cloud:,.0f} ₽ '
                       f'({cloud/LIMIT:.1%}) - проверяемая часть бюджета')
    return det, by_cat


def sheet05(b):
    s = '05_Риски'
    rows = []
    for r in range(5, 40):
        rid = b.txt(s, f'A{r}')
        if not rid:
            continue
        l = b.num(s, f'F{r}')
        i = b.num(s, f'G{r}')
        rows.append(dict(row=r, id=rid, l=l, i=i, h=b.num(s, f'H{r}'),
                         lvl=b.txt(s, f'I{r}'), owner=b.txt(s, f'M{r}'),
                         residual=b.txt(s, f'N{r}'), measures=b.txt(s, f'K{r}'),
                         trigger=b.txt(s, f'L{r}')))
    if len(rows) < 10:
        rec('FAIL', s, f'слишком мало рисков: {len(rows)}')
    else:
        rec('PASS', s, f'реестр рисков: {len(rows)} строк (A5..A{rows[-1]["row"]})')
    ids = [x['id'] for x in rows]
    if len(ids) != len(set(ids)):
        rec('FAIL', s, 'повторяются ID рисков')
    bad = 0
    for x in rows:
        if None in (x['l'], x['i'], x['h']):
            rec('FAIL', s, f'{x["id"]}: пустые L/I/оценка')
            bad += 1
            continue
        if not near(x['l'] * x['i'], x['h'], 0.01):
            rec('FAIL', s, f'{x["id"]}: оценка H={x["h"]} != L*I={x["l"]*x["i"]}')
            bad += 1
        exp_lvl = 'Высокий' if x['h'] >= 15 else ('Средний' if x['h'] >= 8 else 'Низкий')
        if x['lvl'] != exp_lvl:
            rec('WARN', s, f'{x["id"]}: уровень "{x["lvl"]}" != "{exp_lvl}" при оценке {x["h"]:g}')
    if not bad:
        rec('PASS', s, 'во всех строках оценка = Вероятность * Влияние')
    lv = defaultdict(int)
    for x in rows:
        lv[x['lvl']] += 1
    rec('PASS', s, 'уровни: ' + ', '.join(f'{k}={v}' for k, v in sorted(lv.items())))
    empty_trig = [x['id'] for x in rows if not x['trigger']]
    if empty_trig:
        rec('WARN', s, f'без триггера: {", ".join(empty_trig)}')
    if all((x['residual'] or '') in ('Высокий', 'Средний', 'Низкий', '') for x in rows):
        rec('WARN', s, 'остаточный риск задан словом, без чисел - нельзя проверить, что он ниже исходного')
    if not any(b.has_formula(s, f'F{x["row"]}') for x in rows):
        rec('WARN', s, 'шкалы 1-5 не заданы (нет листа со шкалами), значения L/I - числа без якорей')
    return rows


def sheet06(b):
    s = '06_Требования_СБ'
    ids = []
    for r in range(5, 40):
        q = b.txt(s, f'A{r}')
        if q and q.startswith('SR-'):
            ids.append(q)
    if len(ids) >= 15:
        rec('PASS', s, f'требований СБ: {len(ids)} ({ids[0]}..{ids[-1]})')
    else:
        rec('WARN', s, f'требований СБ: {len(ids)}')
    if len(ids) != len(set(ids)):
        rec('FAIL', s, 'повторяются ID требований')
    nums = sorted(int(q.split('-')[1]) for q in set(ids))
    gaps = [n for n in range(1, max(nums) + 1) if n not in nums]
    if gaps:
        rec('WARN', s, f'пропуски в нумерации SR-*: {gaps}')
    else:
        rec('PASS', s, f'нумерация SR-01..SR-{max(nums):02d} без пропусков')
    owners = {b.txt(s, f'G{r}') for r in range(5, 5 + len(ids))}
    rec('PASS', s, f'владельцы требований: {len([o for o in owners if o])} уникальных значений')
    return ids


def sheet02(b, stages):
    s = '02_Gap-анализ'
    ids = []
    phases = set()
    for r in range(5, 40):
        g = b.txt(s, f'A{r}')
        if g and g.startswith('G-'):
            ids.append(g)
            phases.add(b.txt(s, f'J{r}') or '')
    if len(ids) == 24:
        rec('PASS', s, '24 gap-строки G-01..G-24')
    else:
        rec('WARN', s, f'gap-строк: {len(ids)}')
    if len(ids) != len(set(ids)):
        rec('FAIL', s, 'повторяются ID gap')
    known = {'Preliminary', 'Phase A', 'Phase B', 'Phase C', 'Phase D', 'Phase E',
             'Phase F', 'Phase G', 'Phase H', 'Operations'}
    wave_names = [x['wave'] for x in stages if (x['adm'] or '') == 'Phase G']
    bad = []
    for p in sorted(phases):
        for tok in p.replace('/', ' ').split():
            if tok.startswith('G') and tok[1:].isdigit():
                if not any(tok in (w or '') or tok == f'G{i+1}' for i, w in enumerate(wave_names)):
                    bad.append((p, tok))
            elif tok not in ('A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'Preliminary'):
                bad.append((p, tok))
    if bad:
        rec('WARN', s, 'ссылки на фазы/волны в колонке "Фаза" не совпадают с 03: '
                       + ', '.join(f'{v} из "{p}"' for p, v in bad[:8]))
    else:
        rec('PASS', s, 'колонка "Фаза" ссылается на фазы/волны из 03')


def sheet07(b):
    s = '07_Источники'
    n = 0
    urls = []
    for r in range(5, 60):
        if b.txt(s, f'B{r}'):
            n += 1
            urls.append(b.txt(s, f'C{r}'))
    if n:
        rec('PASS', s, f'источников: {n}, уникальных URL: {len(set(u for u in urls if u))}')
    dup = {u for u in urls if u and urls.count(u) > 1}
    if dup:
        rec('WARN', s, f'повторяются URL: {", ".join(sorted(dup))[:200]}')


def sheet08(b, by_cat):
    s = '08_Допущения'
    text = ' '.join(str(b.txt(s, f'B{r}')) for r in range(5, 30) if b.txt(s, f'B{r}'))
    rec('PASS', s, f'строк допущений: {sum(1 for r in range(5, 30) if b.txt(s, f"B{r}"))}')
    cloud = by_cat.get('Облачная инфраструктура (36 мес.)', 0)
    reserve = by_cat.get('Резерв', 0)
    build = LIMIT - cloud - reserve
    if near(cloud, 11_700_000) and near(reserve, 4_700_000):
        rec('PASS', s, f'допущение "создание 33,6 / эксплуатация 11,7 / резерв 4,7" сходится: '
                       f'{"{:.1f}".format(build/1e6)} + {cloud/1e6:.1f} + {reserve/1e6:.1f} = 50,0 млн ₽')
    else:
        rec('WARN', s, f'допущение о структуре бюджета не совпадает с 04: '
                       f'облако {cloud:,.0f}, резерв {reserve:,.0f}')
    if not b.has_formula(s, 'B5'):
        rec('WARN', s, 'лист без закрепления/фильтра и без формул - вручную не проверить')


def kt1(path):
    try:
        b = Book(path)
    except Exception as e:  # noqa
        rec('WARN', 'docs/КТ1', f'не открылся: {e}')
        return
    names = list(b.sheets)
    s = names[0]
    rows = sum(1 for r in range(1, 120) if any(b.txt(s, f'{c}{r}') for c in 'ABCDEFGHIJK'))
    rec('WARN', 'docs/КТ1', f'листов: {len(names)} ({", ".join(names)}); строк: {rows}')
    text = ' '.join(str(v.get('v') or '') for v in b.cells(s).values())
    if 'резерв' in text.lower():
        rec('WARN', 'docs/КТ1', 'в книге КТ-1 остался 12-месячный план и резерв "10 (резерв)" - '
                                 'он не совпадает с 36-мес / 50 млн в reports (см. README)')
    rec('WARN', 'docs/КТ1', 'нет контрольных сумм и формул (сводка только текстом) - '
                             'книга не проверяема, оставить как историю КТ-1')


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    path = argv[1]
    b = Book(path)
    print(f'== {path} ==')
    check_sheets(b)
    check_styles(b)
    stages = sheet03(b)
    det, by_cat = sheet04(b)
    sheet05(b)
    sheet06(b)
    sheet02(b, stages)
    sheet07(b)
    sheet08(b, by_cat)
    if '--kt1' in argv:
        kt1(argv[argv.index('--kt1') + 1])
    fails = [r for r in results if r[0] == 'FAIL']
    warns = [r for r in results if r[0] == 'WARN']
    print(f'\nИТОГО: PASS={len(results)-len(fails)-len(warns)} WARN={len(warns)} FAIL={len(fails)}')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
