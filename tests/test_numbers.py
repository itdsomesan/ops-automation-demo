"""Counts everything again straight from the job sheet, without the SQL, and compares it with what the page shows.

    python3 -m unittest discover tests
"""
import csv
import html
import json
import re
import sys
import unittest
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import demo


def rows(name):
    with open(ROOT / "data" / f"{name}.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def words(page):
    text = re.sub(r"<style.*?</style>", " ", page, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text)))


JOBS = rows("jobs")
DONE = [j for j in JOBS if j["Status"] in ("Completed", "Invoiced")]
STUCK = [j for j in JOBS if j["Status"] == "Completed" and not j["PO_Number"]]
NO_PO = Counter(j["Status"] for j in JOBS if not j["PO_Number"])
BILLS = [float(j["Invoice_Amount"]) for j in JOBS if j["Invoice_Amount"]]
WORTH = f"£{round(len(STUCK) * sum(BILLS) / len(BILLS), -2):,.0f}"


def on_time(jobs):
    return sum(j["SLA_Met"] == "Yes" for j in jobs)


class Numbers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db = demo.load()
        cls.q = {f.stem: db.execute(f.read_text(encoding="utf-8")).fetchall() for f in (ROOT / "sql").glob("*.sql")}
        cls.html = demo.dashboard(cls.q)
        cls.page = words(cls.html)

    def shows(self, text):
        self.assertIn(text, self.page)

    def test_the_saved_page_is_up_to_date(self):
        self.assertEqual((ROOT / "docs/index.html").read_text(encoding="utf-8"), self.html)

    def test_top_numbers(self):
        self.shows(f"All jobs {len(JOBS)} ")
        self.shows(f"Still open {len(JOBS) - len(DONE)} ")
        self.shows(f"Billed so far £{sum(BILLS):,.0f} {len(BILLS)} bills sent")
        self.shows(f"Finished on time {100 * on_time(DONE) / len(DONE):.0f}% of {len(DONE)} finished")
        self.shows(f"Money stuck {len(STUCK)} ")

    def test_months(self):
        total = 0
        for m in sorted({j["Date_Logged"][:7] for j in JOBS}):
            jobs = [j for j in DONE if j["Date_Logged"].startswith(m)]
            total += len(jobs)
            self.shows(f"{demo.month(m)} {on_time(jobs)} of {len(jobs)} jobs {int(100 * on_time(jobs) / len(jobs) + 0.5)}%")
        self.assertEqual(total, len(DONE))

    def test_stages_add_up_to_all_jobs(self):
        stages = Counter(j["Status"] for j in JOBS)
        for status, n in stages.items():
            self.shows(f"{demo.STAGES[status]} {n} ")
        self.assertEqual(sum(stages.values()), len(JOBS))

    def test_clients_and_engineers(self):
        for c in rows("clients"):
            jobs = [j for j in DONE if j["Client_ID"] == c["Client_ID"]]
            still = sum(j["Client_ID"] == c["Client_ID"] for j in JOBS) - len(jobs)
            self.shows(f"{c['Client_Name']} {int(100 * on_time(jobs) / len(jobs) + 0.5)}% on time, {still} open £{int(c['Contract_Value_Annual']):,}")
        room = {int(e["Monthly_Capacity"]) * 6 for e in rows("engineers")}
        self.assertEqual(len(room), 1, "the page says every engineer has the same room")
        self.shows(f"Each can do about {room.pop()}.")
        for e in rows("engineers"):
            n, room = sum(j["Engineer_ID"] == e["Engineer_ID"] for j in JOBS), int(e["Monthly_Capacity"]) * 6
            self.shows(f"{e['Engineer_Name']} {e['Region']}, {int(100 * n / room + 0.5)}% full {n} ")

    def test_blank_boxes(self):
        for name, jobs, blank in (("Client's order number", JOBS, lambda j: not j["PO_Number"]), ("Which device was repaired", JOBS, lambda j: not j["Asset_ID"]),
                                  ("Type of job", JOBS, lambda j: not j["Job_Category"]), ("Engineer's signature", DONE, lambda j: not j["Sign_Off_Time"]),
                                  ("Photo of the work", DONE, lambda j: j["Photo_Uploaded"] == "No"), ("Parts used", DONE, lambda j: not j["Parts_Used"])):
            n = sum(map(blank, jobs))
            self.shows(f"{name} {n} of {len(jobs)} {100 * n / len(jobs):.0f}%")

    def test_money_stuck_is_explained(self):
        waiting = sum(NO_PO.values()) - NO_PO["Completed"] - NO_PO["Invoiced"]
        self.shows(f"Worth about {WORTH}")
        self.shows(f"In total {sum(NO_PO.values())} jobs have no order number: {len(STUCK)} are finished and stuck, {waiting} aren't finished yet, and {NO_PO['Invoiced']} were billed")
        for j in STUCK:
            self.shows(f"{j['Job_ID']} {j['Site_Address']} {j['Date_Completed'][:10]}")
        self.assertIn(f"about {WORTH}", demo.alert(self.q["kpis"][0], self.q["missing_po"]))

    def test_the_readme_says_the_same(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for part in (f"can't be billed?** {len(STUCK)}", f"about {WORTH}", f"{sum(NO_PO.values())} jobs have no order number", "£391,499"):
            self.assertIn(part, text)

    def test_the_data_does_not_contradict_itself(self):
        when = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M")
        self.assertEqual(len({j["Job_ID"] for j in JOBS}), len(JOBS))
        for j in JOBS:
            self.assertEqual(bool(j["Date_Completed"]), j in DONE, j["Job_ID"])
            self.assertEqual(bool(j["Invoice_Amount"]), j["Status"] == "Invoiced", j["Job_ID"])
        for j in DONE:
            hours = float(j["Actual_Hours"])
            self.assertEqual(hours <= float(j["SLA_Hours"]), j["SLA_Met"] == "Yes", j["Job_ID"])
            self.assertEqual(when(j["Date_Completed"]) - when(j["Date_Scheduled"]), timedelta(minutes=round(hours * 60)), j["Job_ID"])
            self.assertLessEqual(j["Date_Logged"], j["Date_Scheduled"][:10], j["Job_ID"])

    def test_the_workflow_uses_the_same_rule(self):
        nodes = {n["name"]: n for n in json.loads((ROOT / "n8n/money-stuck-alert.json").read_text(encoding="utf-8"))["nodes"]}
        rule = json.dumps(nodes["Filter"]["parameters"])
        self.assertIn('"Completed"', rule)
        self.assertIn("PO_Number", rule)


if __name__ == "__main__":
    unittest.main()
