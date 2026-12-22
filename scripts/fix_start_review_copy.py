from pathlib import Path

path = Path("index.html")
source = path.read_text(encoding="utf-8")

old = """    const review = issues.length
      ? '<div class=\"lock-banner\"><span><b>Historical attribution required:</b> ' + issues.map(issue => esc(issue.account.name) + ' (' + issue.year + ')').join(', ') + '. These balances are excluded from gain/loss and IRR until reviewed.</span>' +
        '<button class=\"btn btn-sm\" onclick=\"App.reviewNextStart()\">Review now</button></div>'
      : '';
"""
new = """    const review = issues.length
      ? '<div class=\"lock-banner\"><span><b>January 1 starting-balance review required:</b> ' + issues.map(issue => esc(issue.account.name) + ' (' + issue.year + ')').join(', ') + '. Confirm or edit the italic estimates before gain/loss and IRR are calculated.</span>' +
        '<button class=\"btn btn-sm\" onclick=\"App.reviewNextStart()\">Review now</button></div>'
      : '';
"""

if source.count(old) != 1:
    raise RuntimeError(f"Expected one stale review banner, found {source.count(old)}")

source = source.replace(old, new, 1)
path.write_text(source, encoding="utf-8")
