from pathlib import Path

path = Path("index.html")
source = path.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one match, found {count}")
    source = source.replace(old, new, 1)

old_analysis = """        const previousBalance = parseNum(attribution.previousYearEndBalance);
        const currentGain = parseNum(attribution.currentYearGain);
        const priorGains = priorGainMap(attribution);
        const gainYears = Object.keys(priorGains).map(Number)
          .filter(year => year < introducedYear && byYear.has(year));
        const basisYear = gainYears.length ? Math.min(...gainYears) : introducedYear - 1;
        const priorGainTotal = gainYears.reduce((sum, year) => sum + parseNum(priorGains[year]), 0);
        let syntheticBalance = previousBalance - priorGainTotal;

        rows.filter(row => row.year >= basisYear && row.year < introducedYear).forEach(row => {
          const gain = parseNum(priorGains[row.year]);
          const syntheticStart = syntheticBalance;
          if (row.year === basisYear) row.openingAdjustments += syntheticStart;
          syntheticBalance += gain;
          row.start += syntheticStart;
          row.ending += syntheticBalance;
          row.analysisAdjusted = true;
          row.adjustmentNotes.push({
            accountId: account.id,
            accountName: account.name,
            introducedYear,
            kind: 'prior',
            start: syntheticStart,
            gain,
            ending: syntheticBalance,
          });
        });

        const accountEnd = parseNum(currentEntry.end);
        const accountDeposits = parseNum(currentEntry.dep);
        const capitalAdjustment = accountEnd - previousBalance - accountDeposits - currentGain;
        introduced.start += previousBalance;
        introduced.deposits += capitalAdjustment;
        introduced.analysisAdjusted = true;
        introduced.adjustmentNotes.push({
          accountId: account.id,
          accountName: account.name,
          introducedYear,
          kind: 'introduced',
          previousBalance,
          currentGain,
          accountDeposits,
          capitalAdjustment,
          ending: accountEnd,
        });
"""
new_analysis = """        const priorYear = introducedYear - 1;
        const currentGain = parseNum(attribution.currentYearGain);
        const priorGains = priorGainMap(attribution);
        const priorYearGain = parseNum(priorGains[priorYear]);
        const priorYearStartingBalance = attribution.priorYearStartingBalance != null
          ? parseNum(attribution.priorYearStartingBalance)
          : parseNum(attribution.previousYearEndBalance) - priorYearGain;
        const gainYears = Object.keys(priorGains).map(Number)
          .filter(year => year <= priorYear && byYear.has(year));
        const earlierGainYears = gainYears.filter(year => year < priorYear);
        const basisYear = earlierGainYears.length ? Math.min(...earlierGainYears) : priorYear;
        const earlierGainTotal = earlierGainYears.reduce((sum, year) => sum + parseNum(priorGains[year]), 0);
        let syntheticBalance = priorYearStartingBalance - earlierGainTotal;

        rows.filter(row => row.year >= basisYear && row.year < introducedYear).forEach(row => {
          const gain = parseNum(priorGains[row.year]);
          const syntheticStart = syntheticBalance;
          if (row.year === basisYear) row.openingAdjustments += syntheticStart;
          syntheticBalance += gain;
          row.start += syntheticStart;
          row.ending += syntheticBalance;
          row.analysisAdjusted = true;
          row.adjustmentNotes.push({
            accountId: account.id,
            accountName: account.name,
            introducedYear,
            kind: 'prior',
            start: syntheticStart,
            gain,
            ending: syntheticBalance,
          });
        });

        const previousYearEndBalance = syntheticBalance;
        const accountEnd = parseNum(currentEntry.end);
        const accountDeposits = parseNum(currentEntry.dep);
        const capitalAdjustment = accountEnd - previousYearEndBalance - accountDeposits - currentGain;
        introduced.start += previousYearEndBalance;
        introduced.deposits += capitalAdjustment;
        introduced.analysisAdjusted = true;
        introduced.adjustmentNotes.push({
          accountId: account.id,
          accountName: account.name,
          introducedYear,
          kind: 'introduced',
          priorYear,
          priorYearStartingBalance,
          previousYearEndBalance,
          currentGain,
          accountDeposits,
          capitalAdjustment,
          ending: accountEnd,
        });
"""
replace_once(old_analysis, new_analysis, "portfolio attribution reconstruction")

replace_once(
    "            return '<div><b>' + esc(note.accountName) + ':</b> ' + fmtMoney(note.previousBalance) + ' carried in, ' + fmtMoneySigned(note.currentGain) + ' attributed to ' + row.year + ', and ' + fmtMoneySigned(note.capitalAdjustment) + ' treated as other capital.</div>';\n",
    "            return '<div><b>' + esc(note.accountName) + ':</b> started ' + note.priorYear + ' at ' + fmtMoney(note.priorYearStartingBalance) + '; ' + fmtMoney(note.previousYearEndBalance) + ' carried into ' + row.year + ', ' + fmtMoneySigned(note.currentGain) + ' attributed to ' + row.year + ', and ' + fmtMoneySigned(note.capitalAdjustment) + ' treated as other capital.</div>';\n",
    "year detail attribution note",
)

old_start_prompt = """      const existing = attributionFor(account, introducedYear);
      const previousBalanceText = await promptDialog({
        title: account.name + ': balance entering ' + introducedYear,
        message: 'Enter the balance on <b>December 31, ' + previousYear + '</b>—the starting balance carried into ' + introducedYear + '. This prevents the existing account value from being treated as a new gain.',
        placeholder: '0', value: existing ? fmtMoneyInput(existing.previousYearEndBalance) : '', confirmText: 'Next',
      });
      if (previousBalanceText === null) return false;
      const previousBalance = parseNum(previousBalanceText);
      if (previousBalance < 0) { toast('Starting balance cannot be negative'); return false; }

      const defaultCurrentGain = existing ? parseNum(existing.currentYearGain)
        : parseNum(currentEntry.end) - previousBalance - parseNum(currentEntry.dep);
"""
new_start_prompt = """      const existing = attributionFor(account, introducedYear);
      const existingPriorForDefault = priorGainMap(existing);
      const existingPriorYearGain = parseNum(existingPriorForDefault[previousYear]);
      const priorYearStartDefault = existing
        ? (existing.priorYearStartingBalance != null
          ? parseNum(existing.priorYearStartingBalance)
          : parseNum(existing.previousYearEndBalance) - existingPriorYearGain)
        : 0;
      const priorYearStartText = await promptDialog({
        title: account.name + ': starting balance for ' + previousYear,
        message: 'Enter the account balance on <b>January 1, ' + previousYear + '</b>—the starting balance for ' + previousYear + '. The next step will allocate gains or losses to ' + previousYear + ' and earlier tracked years.',
        placeholder: '0', value: existing ? fmtMoneyInput(priorYearStartDefault) : '', confirmText: 'Next',
      });
      if (priorYearStartText === null) return false;
      const priorYearStartingBalance = parseNum(priorYearStartText);
      if (priorYearStartingBalance < 0) { toast('Starting balance cannot be negative'); return false; }

      const defaultCurrentGain = existing ? parseNum(existing.currentYearGain) : 0;
"""
replace_once(old_start_prompt, new_start_prompt, "prior-year start prompt")

replace_once(
    "        message: 'Enter one row per tracked prior year as <b>Year, gain/loss</b> (for example, <b>' + previousYear + ', 5,000</b>). Leave blank if none. The part of the ' + previousYear + ' balance not assigned as gain is treated as contributed capital at the start of the earliest listed year. Available years: ' + (priorYears.length ? priorYears.join(', ') : 'none') + '.',\n",
    "        message: 'Enter one row per tracked prior year as <b>Year, gain/loss</b> (for example, <b>' + previousYear + ', 5,000</b>). Include ' + previousYear + ' to determine the balance carried into ' + introducedYear + '. Earlier-year allocations explain how the January 1, ' + previousYear + ' starting balance accumulated; the remainder is treated as historical contributed capital. Leave blank if none. Available years: ' + (priorYears.length ? priorYears.join(', ') : 'none') + '.',\n",
    "prior-gain prompt wording",
)

old_review = """      const priorGainTotal = Object.values(priorGains).reduce((sum, value) => sum + parseNum(value), 0);
      const historicalCapital = previousBalance - priorGainTotal;
      const accountEnd = parseNum(currentEntry.end);
      const accountDeposits = parseNum(currentEntry.dep);
      const otherCapital = accountEnd - previousBalance - accountDeposits - currentGain;
      const choice = await choiceDialog({
        title: 'Review historical attribution',
        message: 'These values adjust portfolio-level yearly gain/loss and IRR. They do not add account-level performance columns.',
        body: '<div class="review-table"><table class="data"><tbody>' +
          '<tr><td>Account balance (' + introducedYear + ')</td><td>' + fmtMoney(accountEnd) + '</td></tr>' +
          '<tr><td>Balance entering ' + introducedYear + '</td><td>' + fmtMoney(previousBalance) + '</td></tr>' +
          '<tr><td>Deposits already entered (' + introducedYear + ')</td><td>' + fmtMoney(accountDeposits) + '</td></tr>' +
          '<tr><td>Gain/loss attributed to ' + introducedYear + '</td><td>' + fmtMoneySigned(currentGain) + '</td></tr>' +
          '<tr><td>Other capital added/removed in ' + introducedYear + '</td><td>' + fmtMoneySigned(otherCapital) + '</td></tr>' +
          '<tr><td>Prior-year gains allocated</td><td>' + fmtMoneySigned(priorGainTotal) + '</td></tr>' +
          '<tr><td>Historical contributed capital</td><td>' + fmtMoney(historicalCapital) + '</td></tr>' +
          '</tbody></table></div>',
        buttons: [{ id: 'cancel', label: 'Cancel' }, { id: 'save', label: 'Save attribution', cls: 'btn-primary' }],
      });
"""
new_review = """      const priorYearGain = parseNum(priorGains[previousYear]);
      const earlierGainTotal = Object.entries(priorGains)
        .filter(([year]) => Number(year) < previousYear)
        .reduce((sum, [, value]) => sum + parseNum(value), 0);
      const priorGainTotal = earlierGainTotal + priorYearGain;
      const previousYearEndBalance = priorYearStartingBalance + priorYearGain;
      const historicalCapital = priorYearStartingBalance - earlierGainTotal;
      const accountEnd = parseNum(currentEntry.end);
      const accountDeposits = parseNum(currentEntry.dep);
      const otherCapital = accountEnd - previousYearEndBalance - accountDeposits - currentGain;
      const choice = await choiceDialog({
        title: 'Review historical attribution',
        message: 'These values adjust portfolio-level yearly gain/loss and IRR. They do not add account-level performance columns.',
        body: '<div class="review-table"><table class="data"><tbody>' +
          '<tr><td>Account balance (' + introducedYear + ')</td><td>' + fmtMoney(accountEnd) + '</td></tr>' +
          '<tr><td>Starting balance (Jan 1, ' + previousYear + ')</td><td>' + fmtMoney(priorYearStartingBalance) + '</td></tr>' +
          '<tr><td>Gain/loss allocated to ' + previousYear + '</td><td>' + fmtMoneySigned(priorYearGain) + '</td></tr>' +
          '<tr><td>Balance entering ' + introducedYear + '</td><td>' + fmtMoney(previousYearEndBalance) + '</td></tr>' +
          '<tr><td>Deposits already entered (' + introducedYear + ')</td><td>' + fmtMoney(accountDeposits) + '</td></tr>' +
          '<tr><td>Gain/loss attributed to ' + introducedYear + '</td><td>' + fmtMoneySigned(currentGain) + '</td></tr>' +
          '<tr><td>Other capital added/removed in ' + introducedYear + '</td><td>' + fmtMoneySigned(otherCapital) + '</td></tr>' +
          '<tr><td>Earlier-year gains allocated</td><td>' + fmtMoneySigned(earlierGainTotal) + '</td></tr>' +
          '<tr><td>Historical contributed capital</td><td>' + fmtMoney(historicalCapital) + '</td></tr>' +
          '</tbody></table></div>',
        buttons: [{ id: 'cancel', label: 'Cancel' }, { id: 'save', label: 'Save attribution', cls: 'btn-primary' }],
      });
"""
replace_once(old_review, new_review, "attribution review calculation")

replace_once(
    "        previousYearEndBalance: previousBalance,\n        currentYearGain: currentGain,\n",
    "        priorYearStartingBalance,\n        previousYearEndBalance,\n        currentYearGain: currentGain,\n",
    "saved attribution fields",
)

path.write_text(source, encoding="utf-8")
