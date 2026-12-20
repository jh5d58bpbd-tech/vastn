"""パースの見積たたき台に、依頼者の単価データ（見積ツール）から単価を入れる。

    python3 perse_quote.py <明細.json> [--quote-repo <見積ツールのフォルダ>]
      → <明細>.md（見積たたき台：単価・金額・出典つき）と <明細>.quote.json（見積ツールで PDF にする用）

単価の決め方（上から順に。どれにも当たらなければ空欄＝推測しない）
  1. "コード"  : 見積ツールの単価マスタ data/prices.csv の見積単価（材工）
  2. "品番"    : カタログ品番 → 見積ツールの計算（定価×掛率＋手間 → 切り上げ）
  3. "仕入ID"  : 仕入表 data/shiire.csv の仕入値 ＋ 材工ルール.csv の手間 → 切り上げ
                 ルールが無いカテゴリは、仕入値を「参考」に出して単価は空欄（要確認）
  4. "単価"    : 依頼者が直接指定した単価（出典に「依頼者指定」と出す）

明細 JSON の例（物件名は仮名で書く）:
{
  "物件": "案件C 洗面所",
  "明細": [
    {"工種": "床", "内容": "CF張替", "仕入ID": "H-059", "数量": 4.5, "単位": "㎡", "根拠": "写真から推定 1.65×3.0（要実測）"},
    {"工種": "共通", "内容": "諸経費", "コード": "KY-02", "数量": 1}
  ]
}
"""
import csv
import importlib.util
import json
import sys
from decimal import Decimal, ROUND_CEILING, ROUND_DOWN
from pathlib import Path

HERE = Path(__file__).resolve().parent
CANDIDATES = [HERE.parent.parent.parent / 'jh5d58bpbd-tech' / 'sturdy-octo-succotash',
              HERE.parent.parent.parent / 'sturdy-octo-succotash',
              HERE.parent.parent / 'sturdy-octo-succotash']


def find_repo(argv):
    if '--quote-repo' in argv:
        return Path(argv[argv.index('--quote-repo') + 1])
    for c in CANDIDATES:
        if (c / 'tools' / 'quote.py').exists():
            return c
    sys.exit('見積ツール（sturdy-octo-succotash）が見つかりません。--quote-repo で場所を指定してください。')


def load_quote(repo):
    spec = importlib.util.spec_from_file_location('quote', repo / 'tools' / 'quote.py')
    q = importlib.util.module_from_spec(spec); spec.loader.exec_module(q)
    return q


def read_csv(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def ceil_to(v, unit):
    return int((Decimal(v) / Decimal(unit)).to_integral_value(rounding=ROUND_CEILING) * Decimal(unit))


def resolve(item, q, master, shiire, rules):
    """returns (単価 or None, 出典, メモ)"""
    if item.get('単価') not in (None, ''):
        return int(item['単価']), '依頼者指定', ''
    if item.get('コード'):
        m = master.get(item['コード'])
        if m and m.get('単価'):
            return int(m['単価']), f"単価マスタ {item['コード']}", m.get('品名', '')
        return None, '', f"コード {item['コード']} が単価マスタに無い（要確認）"
    if item.get('品番'):
        info = q.material_price(item['品番'], item.get('手間'))
        if info:
            return info['単価'], (f"品番 {item['品番']}：定価{info['定価']:,}×{info['掛率']}%＋手間{info['手間']:,}"
                                  f"→切上げ"), info['規格']
        return None, '', f"品番 {item['品番']} の定価・掛率が無い（要確認）"
    if item.get('仕入ID'):
        r = shiire.get(item['仕入ID'])
        if not r:
            return None, '', f"仕入ID {item['仕入ID']} が仕入表に無い（要確認）"
        name = f"{r['メーカー']} {r['品名']} {r['規格']}".strip()
        if not r['仕入単価']:
            return None, '', f"{name}：仕入値が掛率のみ（{r['掛率']}%）。定価（品番）が要る（要確認）"
        cost = Decimal(r['仕入単価']); unit = r['単位'] or item.get('単位', '')
        rule = rules.get((r['カテゴリ'], item.get('単位', unit)))
        if rule and unit == item.get('単位', unit):
            v = cost + Decimal(rule['手間'])
            return ceil_to(v, rule['切上げ単位']), (f"仕入 {item['仕入ID']} {int(cost):,}円/{unit}＋手間{int(rule['手間']):,}"
                                                   f"→{rule['切上げ単位']}円切上げ"), name
        return None, '', f"{name}：仕入 {int(cost):,}円/{unit}（参考）。材工ルール未設定のため単価は空欄（要確認）"
    return None, '', '単価の手がかり（コード・品番・仕入ID）が無い（要確認）'


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1]); spec = json.loads(src.read_text(encoding='utf-8'))
    repo = find_repo(sys.argv); q = load_quote(repo)
    master = {r['コード']: r for r in read_csv(repo / 'data' / 'prices.csv')}
    shiire = {r['ID']: r for r in read_csv(repo / 'data' / 'shiire.csv')}
    rules = {(r['カテゴリ'], r['単位']): r for r in read_csv(HERE / '材工ルール.csv')}

    rows, quote_lines, subtotal, missing = [], [], 0, []
    for n, it in enumerate(spec['明細'], 1):
        price, source, memo = resolve(it, q, master, shiire, rules)
        qty = Decimal(str(it.get('数量', 1)))
        unit = it.get('単位') or (master.get(it.get('コード', ''), {}).get('単位', ''))
        amount = int((Decimal(price) * qty).quantize(Decimal('1'), rounding=ROUND_DOWN)) if price is not None else None
        if amount is not None:
            subtotal += amount
            line = {'品名': f"{it.get('工種', '')} {it.get('内容', '')}".strip(), '数量': float(qty), '単位': unit, '単価': price}
            if it.get('コード'):
                line = {'コード': it['コード'], '数量': float(qty)}
            elif it.get('品番'):
                line = {'品番': it['品番'], '数量': float(qty)}
            quote_lines.append(line)
        else:
            missing.append((n, it, memo))
        rows.append((n, it, unit, qty, price, amount, source, memo))

    md = [f"# 見積たたき台（単価つき）", '', f"- 物件：{spec.get('物件', '（仮名）')}",
          f"- 単価の出典：見積ツールの単価マスタ・仕入表・材工ルール（推測の単価は入れていない）", '',
          '| No. | 工種 | 内容・仕様 | 数量 | 単位 | 数量の根拠 | 単価 | 金額 | 単価の出典・メモ |', '|---|---|---|---|---|---|---|---|---|']
    for n, it, unit, qty, price, amount, source, memo in rows:
        md.append(f"| {n} | {it.get('工種', '')} | {it.get('内容', '')} {('／' + memo) if memo and price is not None else ''} | "
                  f"{format(qty.normalize(), 'f')} | {unit} | {it.get('根拠', '')} | {'' if price is None else f'{price:,}'} | "
                  f"{'' if amount is None else f'{amount:,}'} | {source or memo} |")
    md += ['', f"**単価が入った行の小計：{subtotal:,} 円（税抜）**", '']
    if missing:
        md += ['## 単価が空欄の行（確認してほしいこと）'] + [f"- No.{n} {it.get('工種', '')} {it.get('内容', '')}：{memo}" for n, it, memo in missing]
    out_md = src.with_suffix('.md'); out_md.write_text('\n'.join(md) + '\n', encoding='utf-8')
    out_q = src.with_suffix('.quote.json')
    out_q.write_text(json.dumps({'宛先': spec.get('宛先', ''), '件名': spec.get('物件', ''), '税率': 0.10,
                                 '明細': quote_lines}, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n'.join(md)); print(f"→ {out_md}\n→ {out_q}（見積ツールで: python3 tools/quote.py calc <このファイル>）")


if __name__ == '__main__':
    main()
