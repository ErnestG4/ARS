# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18f relaunch check BEFORE anything is opened (Will, 2026-11-06): "cmp the relaunch's −7 output against the stopped
record (sha256 05d47895), neither viewed. They must be byte-identical, or report."
Prints no c(k) value. Reports:
1. file-level cmp of the two records (expected to differ by construction: the stopped record has status STOPPED, price
   0.55 and one field; the relaunch has status DONE, price 0.84 and nine);
2. the −7 field object of each, serialized canonically (json.dumps, sort_keys, no whitespace): byte-identical or not,
   with the sha256 and length of each serialization;
3. which top-level keys differ (names only).
Run with python -I. Exit 0 iff the −7 serializations are byte-identical.
    python -I cmp_l18f_minus7.py STOPPED_JSON RELAUNCH_JSON
"""
import hashlib, json, sys

a_path, b_path = sys.argv[1], sys.argv[2]
ra, rb = open(a_path, "rb").read(), open(b_path, "rb").read()
print("stopped record sha256", hashlib.sha256(ra).hexdigest())
print("relaunch record sha256", hashlib.sha256(rb).hexdigest())
print("file-level cmp:", "IDENTICAL" if ra == rb else "DIFFER")
A, B = json.loads(ra), json.loads(rb)
print("top-level keys differing:", sorted(k for k in set(A) | set(B) if A.get(k) != B.get(k)))
print("fields present: stopped", sorted(A["fields"]), "| relaunch count", len(B["fields"]))
sa = json.dumps(A["fields"]["-7"], sort_keys=True, separators=(",", ":")).encode()
sb = json.dumps(B["fields"]["-7"], sort_keys=True, separators=(",", ":")).encode()
print("-7 stopped  : len %d sha256 %s" % (len(sa), hashlib.sha256(sa).hexdigest()))
print("-7 relaunch : len %d sha256 %s" % (len(sb), hashlib.sha256(sb).hexdigest()))
same = sa == sb
print("-7 field object:", "BYTE-IDENTICAL" if same else "DIFFER")
sys.exit(0 if same else 1)
