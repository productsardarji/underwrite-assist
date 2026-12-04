"""Builds the made-up sample data for Underwrite Assist.

Fictional lender: Maple Ridge Lending, a Canadian mortgage lender that takes applications through brokers.
Today's queue has 6 files. The history has 8 weeks of files split into a pilot group (with AI help) and a control group.
Run: python src/generate_sample.py   (writes the CSVs in sample/). Same seed, same data, every time.
"""
import csv, os, random

random.seed(11)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sample")

FILES = [  # app_id, broker, purpose, price, down, contract_rate, amort_years, tax_m, heat_m, condo_m, credit
    ("APP-1041", "Raj Malhotra", "purchase", 640000, 128000, 4.39, 25, 310, 110, 0, 762),
    ("APP-1042", "Raj Malhotra", "purchase", 780000, 78000, 4.49, 25, 380, 120, 0, 781),
    ("APP-1043", "Raj Malhotra", "purchase", 455000, 45500, 4.59, 25, 240, 90, 410, 724),
    ("APP-1044", "Dana Brooks", "purchase", 520000, 104000, 4.39, 25, 275, 100, 0, 748),
    ("APP-1045", "Dana Brooks", "purchase", 910000, 227500, 4.29, 30, 460, 140, 0, 802),
    ("APP-1046", "Dana Brooks", "purchase", 395000, 39500, 4.69, 25, 210, 85, 360, 688),
]
APPLICANTS = [  # app_id, applicant, name, employment, stated_income, years_employed
    ("APP-1041", "A", "Priya Shah", "salaried", 152000, 6),
    ("APP-1042", "A", "Tom Becker", "salaried", 95000, 9),     # stated includes a bonus the documents don't show
    ("APP-1042", "B", "Ana Becker", "salaried", 98000, 4),
    ("APP-1043", "A", "Leo Martins", "salaried", 108000, 3),
    ("APP-1044", "A", "Grace Okafor", "self_employed", 118000, 7),
    ("APP-1045", "A", "Sam Lee", "salaried", 168000, 11),
    ("APP-1045", "B", "Jun Lee", "salaried", 92000, 5),
    ("APP-1046", "A", "Maya Roy", "salaried", 99000, 2),
]
DEBTS = [  # app_id, debt, monthly, balance
    ("APP-1041", "Car loan", 480, 14800),
    ("APP-1042", "Car loan", 620, 4200), ("APP-1042", "Student loan", 410, 18900), ("APP-1042", "Credit cards (3% of balance)", 428, 14270),
    ("APP-1043", "Credit cards (3% of balance)", 210, 7000),
    ("APP-1044", "Line of credit", 350, 22000),
    ("APP-1045", "Car loan", 700, 26000),
    ("APP-1046", "Student loan", 300, 12500),
]
REQUIRED = [  # employment, doc_type, level
    ("any", "application", "file"), ("any", "id", "applicant"), ("any", "bank_statement", "file"), ("any", "purchase_agreement", "file"),
    ("salaried", "paystub", "applicant"), ("salaried", "employment_letter", "applicant"), ("salaried", "t4", "applicant"),
    ("self_employed", "noa_2025", "applicant"), ("self_employed", "noa_2024", "applicant"),
]

def docs_and_fields():
    docs, fields = [], []
    n = 0
    def doc(app, applicant, dtype, arrives="initial", **f):
        nonlocal n
        n += 1; did = f"D{n:03d}"
        docs.append((did, app, applicant or "", dtype, arrives))
        for k, (v, c) in f.items(): fields.append((did, k, v, c))
    documented = {("APP-1042", "A"): 82400}   # the one mismatch
    savings = {"APP-1041": 41000, "APP-1042": 38000, "APP-1043": 16500, "APP-1044": 52000, "APP-1045": 61000, "APP-1046": 9800}
    for (app, broker, purpose, price, down, *_r) in FILES:
        doc(app, None, "application")
        doc(app, None, "purchase_agreement", purchase_price=(price, 0.98))
        if app == "APP-1043":
            doc(app, None, "bank_statement", "broker_upload", savings_after_down=(savings[app], 0.95))
        else:
            doc(app, None, "bank_statement", savings_after_down=(savings[app], round(random.uniform(0.9, 0.99), 2)))
        for (a2, who, name, emp, stated, yrs) in APPLICANTS:
            if a2 != app: continue
            inc = documented.get((app, who), stated)
            doc(app, who, "id")
            if emp == "salaried":
                doc(app, who, "paystub", annual_income=(inc, round(random.uniform(0.9, 0.98), 2)))
                if app == "APP-1043":
                    doc(app, who, "employment_letter", "broker_upload", annual_income=(inc, 0.97), years_employed=(yrs, 0.97))
                else:
                    doc(app, who, "employment_letter", annual_income=(inc, round(random.uniform(0.92, 0.99), 2)), years_employed=(yrs, 0.97))
                doc(app, who, "t4", annual_income=(inc, round(random.uniform(0.9, 0.97), 2)))
            else:
                doc(app, who, "noa_2025", annual_income=(71200, 0.62))     # a smudged scan: the true figure is 117,200
                doc(app, who, "noa_2024", annual_income=(114800, 0.94))
    return docs, fields

def history():
    rows = []
    fid = 0
    for week in range(1, 9):
        for grp in ("pilot", "control"):
            for _ in range(30):
                fid += 1
                ai_used = grp == "pilot" and random.random() < min(0.92, 0.42 + 0.07 * week)
                touch = random.gauss(68 if ai_used else 104, 14)
                rounds = max(0, round(random.gauss(1.1 if ai_used else 2.0, 0.6)))
                cycle = max(6, random.gauss(30 if ai_used else 50, 9) + 8 * rounds)
                flags = random.randint(0, 3) if ai_used else 0
                overridden = sum(random.random() < 0.18 for _ in range(flags))
                qa = random.random() < (0.035 if ai_used else 0.040)
                exc = random.random() < 0.12
                rows.append((f"H{fid:04d}", week, grp, int(ai_used), round(touch, 1), round(cycle, 1), rounds, flags, overridden, int(qa), int(exc), 0))
    return rows

def main():
    os.makedirs(OUT, exist_ok=True)
    def write(name, head, rows):
        with open(os.path.join(OUT, name), "w", newline="") as f:
            w = csv.writer(f); w.writerow(head); w.writerows(rows)
    write("files.csv", ["app_id", "broker", "purpose", "price", "down_payment", "contract_rate", "amort_years", "tax_m", "heat_m", "condo_m", "credit_score"], FILES)
    write("applicants.csv", ["app_id", "applicant", "name", "employment", "stated_income", "years_employed"], APPLICANTS)
    write("debts.csv", ["app_id", "debt", "monthly", "balance"], DEBTS)
    write("required_docs.csv", ["employment", "doc_type", "level"], REQUIRED)
    d, f = docs_and_fields()
    write("docs.csv", ["doc_id", "app_id", "applicant", "doc_type", "arrives"], d)
    write("fields.csv", ["doc_id", "field", "value", "confidence"], f)
    write("history.csv", ["file_id", "week", "grp", "ai_used", "touch_min", "cycle_hours", "broker_rounds", "flags", "flags_overridden", "qa_defect", "exception", "exception_outside_policy"], history())
    print(len(d), "docs,", len(f), "fields")

if __name__ == "__main__":
    main()
