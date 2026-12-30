"""Render a dependency-free static report using only public inputs."""
import json
from pathlib import Path
from html import escape

labels={
'1111':'Reconstruct the published figure¹',
'1110':'Restore the New Zealand observation²',
'1100':'Also weight each country-year equally',
'1000':'Also restore the excluded early years',
'0000':'Also restore the omitted countries',
'0100':'Only exclude early years',
'0010':'Only weight countries equally',
'1010':'Omit countries and weight countries equally',
'0110':'Exclude early years and weight countries equally'}
def build(r):
    cells=r['cells']
    if not r['verified'] or set(cells)!=set(labels) or not all(
        v['within_tolerance'] and v['editor_match'] for v in cells.values()):
        raise ValueError('Stop for review before rendering this release')
    def val(key):
        return cells[key]['computed']
    def table(keys):
        return ''.join(f'<tr><td>{labels[k]}</td><td>{v["countries"]}</td><td>{v["years"]}</td><td>{v["printed"]}%</td><td>{val(k):.3f}%</td></tr>'
            for k in keys for v in [cells[k]])
    head='<tr><th>Calculation</th><th>Countries</th><th>Years³</th><th>Print</th><th>Rerun</th></tr>'
    s=r['sensitivity']
    ext=r['extension']
    leave=s['leave_out'].values()
    cutoff=''.join(f'<tr><td>{t}%</td><td>{v["n"]}</td><td>{v["above"]:.2f}%</td><td>{v["other"]:.2f}%</td></tr>' for t,v in s.items() if t.isdigit())
    lenses=json.loads(Path('lenses.json').read_text())
    if list(lenses)!=r['p']['lenses'] or not all(len(v)==3 and all(v) for v in lenses.values()):
        raise ValueError('Missing perspective or counter-test')
    views=''.join(f'<article><h3>{escape(k)}</h3><p>{escape(a)}</p><p><b>Test</b> {escape(b)}</p><p><b>Counterevidence</b> {escape(c)}</p></article>' for k,(a,b,c) in lenses.items())
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Debt above 90% · The Great Economic Audit</title>
<style>
*{{box-sizing:border-box}}body{{background:#faf8f0;color:#192f30;font:17px/1.55 system-ui;margin:0 auto;max-width:990px;padding:3vw 5vw 6em}}
header,footer{{border-block:2px solid;padding:12px 0;font: bold 13px/1.6 monospace;letter-spacing:.06em}}
h1,h2,h3,strong{{font-family:Georgia,serif;line-height:1.06;font-weight:normal}}h1{{font-size:clamp(39px,6vw,72px);letter-spacing:-.04em;margin:.6em 0 .4em}}h2{{font-size:34px;border-top:1px solid;padding-top:.65em;margin-top:1.4em}}h3{{font-size:25px;margin:.5em 0}}
section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:20px}}article{{border-top:4px solid #ad4a24;font-size:16px}}strong{{font-size:50px;display:block;margin-top:.25em}}a{{color:#02675e}}div{{overflow:auto}}table{{width:100%;text-align:right;border-collapse:collapse;font:15px/1.5 system-ui;font-variant-numeric:tabular-nums}}td,th{{padding:10px 5px;border-bottom:1px solid #bec7c2}}td:first-child,th:first-child{{text-align:left}}summary{{cursor:pointer;padding:14px 0;color:#02675e}}small{{display:block;margin:12px 0;color:#415653}}footer{{margin-top:3em}}@media print{{details>*{{display:block!important}}}}
</style>
<header>THE GREAT ECONOMIC AUDIT &nbsp; / &nbsp; 001 &nbsp; · &nbsp; RESEARCH DRAFT &nbsp; · &nbsp; 30 DEC 2026</header>
<main><h1>Does growth turn negative above 90% debt?</h1>
<p>Across the full set of high-debt years, real GDP grew by <b>{val('0000'):.2f}% on average</b>.
The earlier negative figure depends on which observations enter the calculation and how much each counts. Growth still averaged less than in lower-debt years.</p>
<section><article><strong>{val('1111'):.2f}%</strong><b>2010 · Reconstructed</b>
<p>Reinhart &amp; Rogoff, <a href="https://doi.org/10.1257/aer.100.2.573">Growth in a Time of Debt</a>, Figure 2. Seven countries contribute equally. One New Zealand year accounts for one seventh of the mean.</p></article>
<article><strong>+{val('0000'):.2f}%</strong><b>2014 · Recalculated</b>
<p>Herndon, Ash &amp; Pollin, <a href="https://doi.org/10.1093/cje/bet075">Does high public debt consistently stifle economic growth?</a>, Tables 4–5. Each of 110 country-years counts once, including 25 from Belgium.</p></article></section>
<h2>What changes the answer?</h2>
<p>The difference is {val('0000')-val('1111'):.2f} percentage points. The steps below show one sequence. Their contributions depend on the order. Weighting countries equally asks about a typical country. Weighting observations equally asks about a typical country-year.</p>
<div><table>{head}{table(list(labels)[:5])}</table></div>
<details><summary>Show the remaining four combinations</summary><div><table>{head}{table(list(labels)[5:])}</table></div></details>
<small>¹ Uses the documented −7.9% New Zealand summary entry as an input. ² Restores the underlying 1951 growth value of approximately −7.64%. ³ The years column counts country-year observations. Print refers to the high-debt column of Table 5 in the 2014 critique.</small>
<p>All nine cells agree within 0.05 percentage points. The <a href="https://carmenreinhart.com/wp-content/uploads/2020/02/36_data.pdf">original authors’ correction</a> acknowledges a spreadsheet omission and explains disagreements over historical series. Our reconstruction uses the critique’s historical data and does not rerun the original workbook or the authors’ revised series.</p>
<h2>Is 90% special?</h2>
<div><table><tr><th>Debt / GDP</th><th>Years above</th><th>Growth above</th><th>At or below</th></tr>{cutoff}</table></div>
<p>The same direction appears at all three cutoffs. Removing one high-debt country at a time gives {min(leave):.2f}% to {max(leave):.2f}% above 90%. These comparisons cannot locate a tipping point.</p>
<p>Our additional regression uses {ext['n']:,} observations from {ext['clusters']} countries over 1946–2009. With country and year fixed effects, high-debt years are associated with {abs(ext['beta']):.2f} percentage points lower growth (country-clustered standard error {ext['se']:.2f}). Slow growth itself can raise the debt ratio. With only 20 clusters, inference also warrants caution.</p>
<h2>Three monetary perspectives</h2><p>Both papers share a historical sample. Neither tests these mechanisms directly. The following hypotheses apply to both estimates.</p>
<section>{views}</section>
<h2>Where the claim travelled</h2>
<p>In <a href="https://www.govinfo.gov/content/pkg/CHRG-111shrg58153/html/CHRG-111shrg58153.htm#:~:text=gross%20debt%20above%2090%20percent">Senate Budget Committee testimony</a> on 9 February 2010, Carmen Reinhart described a broader debt-growth association above 90%. This predates the May publication. The testimony establishes discussion of the threshold. It does not establish reliance on this particular mean or an effect on a law.</p>
<h2>Evidence and limits</h2>
<p>Two linked studies, one processed dataset, one high-debt column. This retrospective exercise used known answers. It cannot validate automated discovery, assign intent, or settle the papers’ other findings. No independent human review has been completed.</p>
<p><a href="https://svmiller.com/blog/2020/04/reinhart-rogoff-ten-years-later-replication/">Data provenance</a> · <a href="results.json">Numerical ledger</a> · <a href="protocol.json">Frozen comparisons</a> · <a href="README.md">Methods and software</a></p></main>
<footer>REPRODUCTION PILOT / HUMAN REVIEW PENDING</footer></html>"""
if __name__=='__main__':
    Path('index.html').write_text(build(json.loads(Path('results.json').read_text())))
