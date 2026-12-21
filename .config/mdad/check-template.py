"""Check the Matrix template without evaluating it or printing any values."""
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parent / "matrix.cloudhub.social"
text = (root / "vars.yml").read_text()
keys = (root / "secret-keys.txt").read_text().split()
lookups = re.findall(r"lookup\('ansible\.builtin\.env', '(MDAD_[A-Z0-9_]+)', default=undef\(\)\)", text)
if len(keys) != len(set(keys)) or set(keys) != set(lookups):
    sys.exit("Matrix secret allowlist and required environment lookups differ")
for number, line in enumerate(text.splitlines(), 1):
    if line.lstrip().startswith("#"):
        continue
    if re.search(r"discord(?:app)?\.com/api/(?:v\d+/)?webhooks/|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----", line):
        sys.exit(f"Unexpected webhook or private key on line {number}")
    if re.match(r"^\w*(?:password|passphrase|bot_token|access_token|api_key|encryption_key|secret_key):", line):
        if "lookup('ansible.builtin.env'" not in line:
            sys.exit(f"Expected an environment lookup on line {number}")
print(f"Matrix template checked with {len(keys)} required keys")
