"""Puts the sample CSVs inside index.html, so the demo works from one page.
Run after generate_sample.py:  python src/embed_sample.py"""
import os, re
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
with open(os.path.join(root, "index.html")) as f: html = f.read()
for name in ("files", "applicants", "debts", "required_docs", "docs", "fields", "history"):
    with open(os.path.join(root, "sample", f"{name}.csv")) as f: csv = f.read().strip()
    html = re.sub(rf'(<script type="text/csv" id="csv-{name}">)[\s\S]*?(</script>)', lambda m: m.group(1) + "\n" + csv + "\n" + m.group(2), html)
with open(os.path.join(root, "index.html"), "w") as f: f.write(html)
print("embedded", os.path.getsize(os.path.join(root, "index.html")), "bytes")
