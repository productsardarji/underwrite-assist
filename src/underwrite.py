"""Runs Underwrite Assist's intake, affordability and value checks in Python with the exact SQL the demo uses
(read straight out of index.html).
Run: python src/underwrite.py      Needs: pip install duckdb
"""
import os, re
import duckdb

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
POLICY = dict(MIN_CONF=0.85, GDS_MAX=0.39, TDS_MAX=0.44, RATE=55, AI_COST=1.80)

def sql(name):
    with open(os.path.join(ROOT, "index.html")) as f: html = f.read()
    return re.search(rf'<script type="text/x-sql" id="sql-{name}">([\s\S]*?)</script>', html).group(1)

def strip(s): return "\n".join(l for l in s.split("\n") if not l.strip().startswith("--")).strip().rstrip(";")
def action(name):
    part = [p for p in sql("actions").split("-- name: ") if p.startswith(name + "\n")][0]
    return part[len(name) + 1:].strip()

class Lender:
    def __init__(self, **policy):
        self.p = {**POLICY, **policy}; self.con = duckdb.connect()
        self.script(sql("load"), DIR=os.path.join(ROOT, "sample") + os.sep); self.script(sql("reset"))
    def fill(self, s, **k): return re.sub(r"\{\{(\w+)\}\}", lambda m: str({**self.p, **k}[m.group(1)]), s)
    def script(self, s, **k):
        for part in re.split(r";\s*\n", self.fill(s, **k)):
            part = strip(part)
            if part: self.con.execute(part)
    def rows(self, q):
        cur = self.con.execute(q); cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]
    def do(self, name, **k): self.script(action(name), **k)
    def income_sql(self): return strip(self.fill(sql("income")))
    def ratios_sql(self): return strip(self.fill(sql("ratios"), INCOME_SQL=self.income_sql()))
    def intake(self): return {r["app_id"]: r for r in self.rows(strip(self.fill(sql("intake"))))}
    def income(self): return self.rows(self.income_sql())
    def ratios(self): return {r["app_id"]: r for r in self.rows(self.ratios_sql())}
    def routing(self): return {r["app_id"]: r for r in self.rows(strip(self.fill(sql("routing"), RATIOS_SQL=self.ratios_sql())))}
    def value(self): return {r["grp"]: r for r in self.rows(strip(self.fill(sql("value"))))}

def main():
    u = Lender()
    print("Intake")
    for a, r in u.intake().items(): print(f"  {a}  {r['status']:18} missing: {r['missing_list'] or 'none'}  numbers to check: {r['low_n']}")
    print("\nAffordability (documented income)")
    rt = u.routing()
    for a, r in u.ratios().items():
        if r["income_used"] is None: print(f"  {a}  waiting for documents"); continue
        print(f"  {a}  LTV {r['ltv']:.0%}  qualifying {r['qualifying_rate']:.2f}%  GDS {r['gds']:.1%}  TDS {r['tds']:.1%}  {r['breaches'] or 'within policy'}  -> {rt[a]['approval_level']}")
    v = u.value(); p, c = v["pilot"], v["control"]
    print(f"\nPilot vs control: touch {p['touch_min']:.0f} vs {c['touch_min']:.0f} min, cycle {p['cycle_hours']:.0f} vs {c['cycle_hours']:.0f} h, "
          f"rework {p['rework_rate']:.0%} vs {c['rework_rate']:.0%}, QA defects {p['qa_defect_rate']:.1%} vs {c['qa_defect_rate']:.1%}, cost ${p['cost_per_file']:.0f} vs ${c['cost_per_file']:.0f}")

if __name__ == "__main__":
    main()
