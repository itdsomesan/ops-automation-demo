"""Runs the whole demo from the made-up data. Needs Python 3 and nothing else.

    python3 demo.py        on Windows: python demo.py

It loads data/*.csv into a database in memory, runs every query in sql/, prints the
"money stuck" alert and writes the dashboard to docs/index.html.
"""
import csv
import html
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).parent
NUMBERS = {"Contract_Value_Annual", "SLA_Target_Pct", "Monthly_Capacity", "Hourly_Rate",
           "SLA_Hours", "Actual_Hours", "Invoice_Amount"}
esc = html.escape
STAGES = {"Logged": "Reported", "Scheduled": "Date booked", "In Progress": "Being done", "Awaiting Parts": "Waiting for parts",
          "Completed": "Finished, not billed", "Invoiced": "Billed"}


def load():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    for f in sorted((ROOT / "data").glob("*.csv")):
        with f.open(encoding="utf-8", newline="") as sheet:
            rows = list(csv.DictReader(sheet))
        cols = list(rows[0])
        db.execute(f"CREATE TABLE {f.stem} ({', '.join(c + (' REAL' if c in NUMBERS else ' TEXT') for c in cols)})")
        db.executemany(f"INSERT INTO {f.stem} VALUES ({','.join('?' * len(cols))})",
                       [[r[c] or None for c in cols] for r in rows])
    return db


def alert(k, stuck):
    value = k["blocked_jobs"] * k["average_invoice"]
    value = round(value, -2)     # an estimate, so no false precision
    lines = [f"{k['blocked_jobs']} finished jobs can't be invoiced: the PO number is missing.",
             f"Estimated value: about £{value:,.0f} (average invoice £{k['average_invoice']:,.0f})", ""]
    return "\n".join(lines + [f"- {r['job']}, {r['site']}, finished {r['completed'][:10]}" for r in stuck])


def bars(rows, label, value, colour, top=None, suffix="", prefix="", note=None):
    top = top or max(r[value] for r in rows)
    out = []
    for r in rows:
        extra = f"<small>{esc(note(r))}</small>" if note else ""
        out.append(f"<li><span class=l>{esc(str(r[label]))}{extra}</span><span class=t><i style='width:{100 * r[value] / top:.1f}%;"
                   f"background:{colour}'></i></span><b>{prefix}{r[value]:,.0f}{suffix}</b></li>")
    return "<ul class=bars>" + "".join(out) + "</ul>"


def month(m):
    return "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(m[5:]) - 1] + " " + m[:4]


def dashboard(q):
    k = q["kpis"][0]
    sla = [{**dict(r), "month": month(r["month"])} for r in q["sla_by_month"]]
    tiles = [("All jobs", f"{k['total_jobs']:,}", "over six months"), ("Still open", f"{k['unfinished_jobs']:,}", "not finished yet"),
             ("Billed so far", f"£{k['invoiced_total']:,.0f}", f"{k['bills']} bills sent"), ("Finished on time", f"{k['sla_met_pct']:.0f}%", f"of {k['total_jobs'] - k['unfinished_jobs']} finished, goal 95%"),
             ("Money stuck", f"{k['blocked_jobs']}", "finished jobs we can't bill")]
    dq = "".join(f"<tr><td>{esc(r['field'])}<td class=n>{r['missing']} of {r['checked']}<td class=n>{100 * r['missing'] / r['checked']:.0f}%<td>{esc(r['impact'])}"
                 for r in q["data_quality"])
    po = "".join(f"<tr><td>{esc(r['job'])}<td>{esc(r['site'])}<td class=n>{r['completed'][:10]}" for r in q["missing_po"])
    card = lambda title, sub, body, wide="": f"<section class='{wide}'><h2>{title}</h2><p>{sub}</p>{body}</section>"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Operations dashboard demo</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#07131a;color:#e8eef1;font:16px/1.45 system-ui,sans-serif}}
a{{color:#8fd6d6}}main{{max-width:1120px;margin:auto;padding:28px 20px 48px}}h1{{font-size:26px;margin:0}}h2{{font-size:17px;margin:0}}
p{{margin:4px 0 14px;color:#a9bac3;font-size:14px}}.grid{{display:grid;gap:14px;grid-template-columns:repeat(2,minmax(0,1fr))}}
section,.tile{{background:#0c1d26;border:1px solid #1d3540;border-radius:10px;padding:18px;min-width:0}}.wide{{grid-column:1/-1}}
.tiles{{display:grid;gap:14px;grid-template-columns:repeat(5,minmax(0,1fr));margin:20px 0 14px}}.tile span,.tile small{{color:#a9bac3;font-size:13px;display:block}}
.tile b{{font-size:27px;display:block}}.warn b{{color:#ffb454}}.bars{{list-style:none;margin:0;padding:0}}
.bars li{{display:grid;grid-template-columns:minmax(0,14em) minmax(0,1fr) 5em;gap:10px;align-items:center;margin:9px 0;font-size:14px}}
.bars small{{display:block;color:#a9bac3;font-size:12px}}.t{{background:#12303d;border-radius:4px;height:16px;overflow:hidden}}.t i{{display:block;height:100%}}
.bars b,.n{{text-align:right;font-variant-numeric:tabular-nums}}.scroll{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;font-size:14px}}
td,th{{padding:7px 8px;border-top:1px solid #1d3540;text-align:left}}td.n{{text-align:right;white-space:nowrap}}
@media(max-width:760px){{.grid{{grid-template-columns:minmax(0,1fr)}}.tiles{{grid-template-columns:repeat(2,minmax(0,1fr))}}.bars li{{grid-template-columns:minmax(0,9.5em) minmax(0,1fr) 5em}}}}
</style></head><body><main>
<h1>Operations dashboard</h1><p>A demo for a company that fits fire and security alarms. All the data is made up. <a href="https://github.com/itdsomesan/ops-automation-demo">See the whole project</a></p>
<div class=tiles>{''.join(f"<div class='tile{' warn' if i > 2 else ''}'><span>{t}</span><b>{v}</b><small>{n or '&nbsp;'}</small></div>" for i, (t, v, n) in enumerate(tiles))}</div>
<div class=grid>
{card("Finished on time, month by month", "Finished jobs done within the time promised, by the month they were reported. The goal is 95%.", bars(sla, "month", "sla_pct", "#8fd6d6", 100, "%", note=lambda r: f"{r['on_time']} of {r['finished_jobs']} jobs"))}
{card("Where the jobs are now", "From the first call to the bill.", bars([{**dict(r), "status": STAGES[r["status"]]} for r in q["pipeline"]], "status", "jobs", "#4b9fe3"))}
{card("Biggest clients", "What each client pays a year. A big client with few jobs on time might leave.", bars(q["clients"], "client", "contract_value", "#a585c4", prefix="£", note=lambda r: f"{r['sla_pct']:.0f}% on time, {r['unfinished']} open"))}
{card("Who has the most work", f"Jobs given to each engineer in six months. Each can do about {q['engineers'][0]['capacity']:.0f}.", bars(q["engineers"], "engineer", "jobs", "#86bf55", note=lambda r: f"{r['region']}, {r['utilisation_pct']:.0f}% full"))}
{card("What people forget to fill in", "Blank boxes on the job sheets, and why each one matters.", f"<div class=scroll><table>{dq}</table></div>", "wide")}
{card("Money stuck", f"These {k['blocked_jobs']} jobs are finished, but the client's order number is missing, so the bill can't go out. Worth about £{round(k['blocked_jobs'] * k['average_invoice'], -2):,.0f}, at the average bill of £{k['average_invoice']:,.0f}. In total {k['no_po']} jobs have no order number: {k['blocked_jobs']} are finished and stuck, {k['no_po_unfinished']} aren't finished yet, and {k['no_po_billed']} were billed without one.", f"<div class=scroll><table>{po}</table></div>", "wide")}
</div></main></body></html>
"""


def main():
    db = load()
    q = {f.stem: db.execute(f.read_text(encoding="utf-8")).fetchall() for f in sorted((ROOT / "sql").glob("*.sql"))}
    print(alert(q["kpis"][0], q["missing_po"]))
    out = ROOT / "docs" / "index.html"
    out.write_text(dashboard(q), encoding="utf-8")
    print(f"\nDashboard written to {out.relative_to(ROOT)}")
    return q


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # so the pound sign works on Windows
    main()
