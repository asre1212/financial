from __future__ import annotations

import base64
import gzip
import hashlib
from pathlib import Path

parts = sorted(Path("scripts").glob("irr_patch_payload_*.txt"))
if len(parts) != 4:
    raise RuntimeError(f"Expected 4 payload parts, found {len(parts)}")

payload = "".join(part.read_text(encoding="utf-8").strip() for part in parts)
expected_sha256 = "a735c38d63ca2cbf61cab516c4a9a65867bc368602374c962fb6f09077c870e8"
actual_sha256 = hashlib.sha256(payload.encode("ascii")).hexdigest()
if actual_sha256 != expected_sha256:
    raise RuntimeError(f"Patch payload checksum mismatch: {actual_sha256}")

source = gzip.decompress(base64.b64decode(payload)).decode("utf-8")
exec(compile(source, "apply_irr_entry_workflow.py", "exec"))
