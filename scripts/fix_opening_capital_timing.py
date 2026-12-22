from pathlib import Path

path = Path("index.html")
source = path.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one match, found {count}")
    source = source.replace(old, new, 1)

replace_once(
    "        introduced.start += previousYearEndBalance;\n        introduced.deposits += capitalAdjustment;\n",
    "        introduced.start += previousYearEndBalance + capitalAdjustment;\n        introduced.openingAdjustments += capitalAdjustment;\n",
    "opening capital timing",
)

replace_once(
    "            return '<div><b>' + esc(note.accountName) + ':</b> started ' + note.priorYear + ' at ' + fmtMoney(note.priorYearStartingBalance) + '; ' + fmtMoney(note.previousYearEndBalance) + ' carried into ' + row.year + ', ' + fmtMoneySigned(note.currentGain) + ' attributed to ' + row.year + ', and ' + fmtMoneySigned(note.capitalAdjustment) + ' treated as other capital.</div>';\n",
    "            return '<div><b>' + esc(note.accountName) + ':</b> started ' + note.priorYear + ' at ' + fmtMoney(note.priorYearStartingBalance) + '; ' + fmtMoney(note.previousYearEndBalance) + ' carried into ' + row.year + ', ' + fmtMoneySigned(note.currentGain) + ' attributed to ' + row.year + ', and ' + fmtMoneySigned(note.capitalAdjustment) + ' treated as a January 1 opening-capital adjustment.</div>';\n",
    "year-detail opening capital wording",
)

replace_once(
    "        message: 'Enter only the gain or loss to attribute to <b>' + introducedYear + '</b>. Use a negative number for a loss. The app will treat any remaining difference as capital added or removed—not investment gain.',\n",
    "        message: 'Enter only the gain or loss to attribute to <b>' + introducedYear + '</b>. Use a negative number for a loss. Any remaining difference is treated as a January 1 opening-capital adjustment—not a deposit or investment gain.',\n",
    "current gain prompt wording",
)

replace_once(
    "          '<tr><td>Other capital added/removed in ' + introducedYear + '</td><td>' + fmtMoneySigned(otherCapital) + '</td></tr>' +\n",
    "          '<tr><td>Opening capital adjustment (Jan 1, ' + introducedYear + ')</td><td>' + fmtMoneySigned(otherCapital) + '</td></tr>' +\n",
    "review-table opening capital wording",
)

path.write_text(source, encoding="utf-8")
