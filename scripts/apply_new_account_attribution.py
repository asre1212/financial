from pathlib import Path
import base64, gzip
parts = sorted(Path("scripts").glob("new_account_payload_*.txt"))
if not parts:
    raise SystemExit("No payload chunks found")
payload = "".join(part.read_text(encoding="utf-8").strip() for part in parts)
source = gzip.decompress(base64.b64decode(payload))
exec(compile(source, "apply_new_account_attribution.py", "exec"))
