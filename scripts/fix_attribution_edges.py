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
    "    if (previous.entries[account.id]) return false;\n",
    "    const previousEntry = previous.entries[account.id];\n"
    "    if (previousEntry && (Math.abs(parseNum(previousEntry.end)) > 0.005 || Math.abs(parseNum(previousEntry.dep)) > 0.005)) return false;\n",
    "zero-value prior-year placeholder detection",
)

replace_once(
    "        if (previous.entries && previous.entries[account.id]) return;\n",
    "        const previousEntry = previous.entries && previous.entries[account.id];\n"
    "        if (previousEntry && (Math.abs(parseNum(previousEntry.end)) > 0.005 || Math.abs(parseNum(previousEntry.dep)) > 0.005)) return;\n",
    "zero-value prior-year placeholder adjustment",
)

replace_once(
    "        '<input class=\"modal-input\" id=\"m-input\" type=\"' + (o.password ? 'password' : 'text') + '\" placeholder=\"' + esc(o.placeholder || '') + '\">' +\n",
    "        '<input class=\"modal-input\" id=\"m-input\" type=\"' + (o.password ? 'password' : 'text') + '\" placeholder=\"' + esc(o.placeholder || '') + '\" value=\"' + esc(o.value == null ? '' : o.value) + '\">' +\n",
    "prefill prompt values",
)

path.write_text(source, encoding="utf-8")
