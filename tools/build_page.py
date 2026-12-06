"""주간 경쟁사 캠페인 대시보드 정적 페이지 생성기.
사용법: python3 build_page.py data.json index.html
data.json 형식:
{"weekLabel": "2026년 11월 4주차 (11/23~11/29)", "updated": "2026-12-02",
 "highlights": ["...", "...", "..."],
 "rows": [{"brand","campaign","type","channel","summary","source","url","announced"}]}
"""
import json, sys, html
d = json.load(open(sys.argv[1], encoding='utf-8'))
rows, e = d['rows'], html.escape
BR = [('한국타이어','🏆','당사 소식','#f97316',False),('금호','🟡','금호타이어','#facc15',True),('넥센','🟣','넥센타이어','#8b5cf6',True),('미쉐린','🔵','미쉐린코리아','#2563eb',True),('브리지스톤','⚫','브리지스톤 타이어 세일즈 코리아','#000000',True),('피렐리','🔴','피렐리','#dc2626',True)]
TI = {'브랜드 캠페인':'📣','프로모션':'🏷️','이벤트':'🎉','파트너십':'🤝','스폰서십':'🏁','브랜드 문화 IP':'🎨','신제품':'✨','기업 PR':'🏢'}
SI = {'기사':'📰','인스타그램':'📷','유튜브':'▶️','보도자료':'📄'}
def md(s):
    try: y, m, dd = s.split('-'); return f'{int(m)}/{int(dd)}'
    except Exception: return e(str(s))
def bar(label, c, mx, col): return f'<div class="bar-row"><span class="bar-label">{label}</span><span class="bar-track"><span class="bar" style="width:{(c/mx*100 if mx else 0):.0f}%;background:{col}"></span></span><span class="bar-val">{c}건</span></div>'
counts = sorted([(b, ic, col, sum(1 for r in rows if r['brand'] == b)) for b, ic, _, col, _ in BR], key=lambda x: -x[3])
mx = max([c for *_, c in counts] + [1])
bars = ''.join(bar(f'{ic} {e(b)}', c, mx, col) for b, ic, col, c in counts)
types = {}
for r in rows: types[r['type']] = types.get(r['type'], 0) + 1
tmx = max(list(types.values()) + [1])
tbars = ''.join(bar(f'{TI.get(t,"•")} {e(t)}', c, tmx, 'var(--accent)') for t, c in sorted(types.items(), key=lambda x: -x[1])) or '<p class="empty">항목이 없습니다.</p>'
groups = ''
known = [b[0] for b in BR]
extra = sorted({r['brand'] for r in rows if r['brand'] not in known})
for b, ic, sub, col, comp in BR + [(x, '⚪', x, 'var(--line)', False) for x in extra]:
    items = sorted([r for r in rows if r['brand'] == b], key=lambda r: r.get('announced', ''), reverse=True)
    if not items and not comp: continue
    g = f'<div class="group"><h3 class="ghead"><span>{ic}</span><span>{e(b)}</span>' + (f'<span class="gsub">{e(sub)}</span>' if sub != b else '') + f'<span class="gcount">{len(items)}건</span></h3>'
    if not items: g += '<p class="empty">이 주차에 새 발표가 없습니다.</p>'
    else:
        g += '<div class="items">'
        for r in items:
            url = r.get('url', '') or ''
            src = f'{SI.get(r.get("source",""),"🔗")} {e(r.get("source",""))}'
            link = f'<a href="{e(url)}" target="_blank" rel="noopener noreferrer">{src} ↗</a>' if url.startswith(('https://', 'http://')) else f'<span>{src}</span>'
            g += (f'<article class="item" style="border-left-color:{col}"><div class="itop"><span class="chip">{TI.get(r["type"],"•")} {e(r["type"])}</span><span class="date">📅 {md(r.get("announced",""))}</span></div>'
                  f'<h4>{e(r["campaign"])}</h4>' + (f'<p class="sum">{e(r["summary"])}</p>' if r.get('summary') else '') +
                  f'<div class="ifoot"><span>{("📍 " + e(r["channel"])) if r.get("channel") else ""}</span>{link}</div></article>')
        g += '</div>'
    groups += g + '</div>'
nb = len({r['brand'] for r in rows})
hl = ''.join('<li>' + e(p) + '</li>' for p in d.get('highlights', []) if p) or '<li>이 주차의 요약이 아직 없습니다.</li>'
page = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>한국타이어 국내 경쟁사 브랜드 주간 동향</title>
<style>
:root{{--bg:#f7f7f5;--panel:#fff;--fg:#1f1f1f;--muted:#6b6b6b;--line:#e3e3df;--accent:#5b6ee1}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1b1b1a;--panel:#242423;--fg:#ececea;--muted:#a3a3a0;--line:#3a3a38;--accent:#8b9af0}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif;line-height:1.55}}
.wrap{{max-width:1100px;margin:0 auto;padding:28px 16px 48px;display:flex;flex-direction:column;gap:20px}}
.eyebrow{{color:var(--muted);font-size:13px;margin:0 0 4px}}
h1{{font-size:28px;font-weight:600;margin:0}}
.lede{{margin:0}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:20px}}
.card h2{{font-size:17px;margin:0 0 14px}}
ol{{margin:0;padding-left:1.3em;display:flex;flex-direction:column;gap:8px}}
.grid2{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}}
.bar-row{{display:grid;grid-template-columns:120px 1fr 40px;align-items:center;gap:8px;font-size:13px;margin:6px 0}}
.bar-label{{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.bar-track{{height:16px;background:var(--bg);border-radius:4px;overflow:hidden}}
.bar{{display:block;height:100%;border-radius:4px;min-width:2px}}
.bar-val{{color:var(--muted);text-align:right;font-variant-numeric:tabular-nums}}
.legend{{color:var(--muted);font-size:13px;margin:0}}
.groups{{display:flex;flex-direction:column;gap:22px;margin-top:22px;padding-top:14px;border-top:1px solid var(--line)}}
.ghead{{display:flex;align-items:center;gap:8px;margin:0 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line);font-size:16px}}
.gsub{{color:var(--muted);font-size:13px;font-weight:400}}
.gcount{{margin-left:auto;font-size:12px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:0 8px;font-weight:400}}
.items{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}}
.item{{display:flex;flex-direction:column;gap:6px;background:var(--bg);border:1px solid var(--line);border-left-width:4px;border-radius:10px;padding:14px}}
.itop{{display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px;font-size:12px}}
.chip{{border:1px solid var(--line);border-radius:999px;padding:0 8px;white-space:nowrap}}
.date{{color:var(--muted)}}
.item h4{{margin:0;font-size:15px;overflow-wrap:anywhere}}
.sum{{margin:0;font-size:13px;overflow-wrap:anywhere}}
.ifoot{{display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px;margin-top:auto;padding-top:6px;font-size:12px;color:var(--muted)}}
.ifoot a{{color:var(--fg);white-space:nowrap}}
.empty{{color:var(--muted);font-size:13px;margin:0}}
.note{{color:var(--muted);font-size:12px;margin:0}}
</style></head><body><div class="wrap">
<div><p class="eyebrow">한국타이어 국내 경쟁사 브랜드 주간 동향</p><h1>{e(d["weekLabel"])}</h1></div>
<p class="lede">이번 주 <b>{nb}</b>개 브랜드에서 캠페인·프로모션 <b>{len(rows)}</b>건이 확인됐습니다.</p>
<section class="card"><h2>📌 이번 주 핵심</h2><ol>{hl}</ol></section>
<div class="grid2"><section class="card"><h2>📊 브랜드 별 주간 활동 수</h2>{bars}</section><section class="card"><h2>🗂️ 유형별 활동 수</h2>{tbars}</section></div>
<section class="card"><h2>📋 브랜드별 세부 목록</h2>
<p class="legend">유형 📣 브랜드 캠페인 · 🏷️ 프로모션 · 🎉 이벤트 · 🤝 파트너십 · 🏁 스폰서십 · 🎨 브랜드 문화 IP · ✨ 신제품 · 🏢 기업 PR &nbsp;|&nbsp; 출처 📰 기사 · 📷 인스타그램 · ▶️ 유튜브 · 📄 보도자료 (누르면 원문이 열립니다)</p>
<div class="groups">{groups}</div></section>
<p class="note">출처: 공개 기사와 브랜드 공식 채널. {e(d.get("updated",""))} 업데이트 · 매주 월요일 오전 자동 갱신 · 사내 공유용 자료입니다.</p>
</div></body></html>
'''
open(sys.argv[2], 'w', encoding='utf-8').write(page)
print('rows', len(rows))
