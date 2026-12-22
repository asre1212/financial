from pathlib import Path

path = Path("index.html")
text = path.read_text(encoding="utf-8")

old_version = "const APP_VERSION = '2.7.0'"
new_version = "const APP_VERSION = '2.7.1'"
if old_version not in text:
    raise RuntimeError("Expected v2.7.0 before account-analytics fix")
text = text.replace(old_version, new_version, 1)

start_marker = "  function accountStats() {\n"
end_marker = "\n  function renderAccountsCard() {"
start = text.find(start_marker)
end = text.find(end_marker, start)
if start < 0 or end < 0:
    raise RuntimeError("Could not locate accountStats block")

replacement = r'''  function accountStats() {
    const rows = sortedRows().filter(r => r.entries && Object.keys(r.entries).length);
    if (!rows.length) return null;
    const latest = rows[rows.length - 1];
    const previous = rows.find(r => r.year === latest.year - 1) || null;
    const cutoff = latest.year - 1;
    const stats = state.accounts.map(a => {
      const yrs = rows.filter(r => r.entries[a.id]);
      if (!yrs.length) return null;
      const lastForAccount = yrs[yrs.length - 1];
      const cur = parseNum(lastForAccount.entries[a.id].end);
      const currentEntry = latest.entries && latest.entries[a.id];
      const previousEntry = previous && previous.entries && previous.entries[a.id];
      const review = accountNeedsFundingReview(a, rows);
      const recentRows = yrs.filter(r => r.year >= cutoff);
      const explicitFunding = fundingHistory(a).filter(f => parseNum(f.amount) > 0 && !f.appliedToEntry)
        .reduce((sum, f) => sum + parseNum(f.amount), 0);
      const recentDeposits = recentRows.reduce((sum, r) => sum + parseNum(r.entries[a.id].dep), 0);
      const historicalTotalsOnly = yrs.some(r => r.year < cutoff);
      let irr = null, gain = null;

      if (!review && currentEntry) {
        const ending = parseNum(currentEntry.end);
        const currentDeposits = parseNum(currentEntry.dep);
        if (previousEntry) {
          const previousBalance = parseNum(previousEntry.end);
          gain = ending - previousBalance - currentDeposits;
          irr = yearIRR(previousBalance, currentDeposits, ending);
        } else {
          const basis = currentDeposits + explicitFunding;
          if (basis > 0) {
            gain = ending - basis;
            irr = accountCashFlowIRR(a, [latest]);
          }
        }
      }

      return {
        a, group: accountGroup(a), cur, dep: recentDeposits + explicitFunding, irr, gain, review,
        first: yrs[0].year, recentFirst: !historicalTotalsOnly,
        series: yrs.map(r => ({ x: r.year, y: parseNum(r.entries[a.id].end) })),
      };
    }).filter(Boolean);
    return { stats, years: rows.length, latestYear: latest.year, cutoff };
  }
'''

text = text[:start] + replacement + text[end:]
path.write_text(text, encoding="utf-8")
