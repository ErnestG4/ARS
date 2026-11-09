# SPDX-License-Identifier: AGPL-3.0-or-later
"""pvc-11: the trial structure (num_neurons x num_gratings x num_trials) of each spike .mat, from the dimensions of
`data.EVENTS` only (Will 2026-11-09: "trial structure and readme metadata only. No spike reads").

MAT v5: each variable is one miCOMPRESSED zlib stream. Its decompressed output starts with the struct's miMATRIX
header, name and field-name block (as fieldnames.py reads), followed by the first field's value: EVENTS, a cell array,
whose own miMATRIX header carries its dims. This reader decompresses only up to the end of that dims element
(zlib max_length) and stops there. It decodes no cell element, so no spike time is read. The sha256 of each file is
recorded.

  python inputs/stimulus/pvc11/trial_structure.py        -> trial_structure.json next to this file
"""
import hashlib
import json
import struct
import zlib
from pathlib import Path

ROOT = Path("/home/combust/fmexplorer/criticality_tool/data/pvc-11/data_and_scripts")


def pad(n):
    return (8 - n % 8) % 8


def element_header(d, p):
    """(type, size, header_len) of the data element at p (small-element format aware)."""
    t, s = struct.unpack("<II", d[p:p + 8])
    if t >> 16:
        return t & 0xFFFF, t >> 16, 4
    return t, s, 8


def first_field_dims(raw):
    off = 128
    typ, size = struct.unpack("<II", raw[off:off + 8])
    if typ != 15:
        raise ValueError("first variable is not miCOMPRESSED")
    z = zlib.decompressobj()
    d = z.decompress(raw[off + 8:off + 8 + size], 4096)
    p = 8                                                     # struct miMATRIX tag
    p += 16                                                   # array flags
    _, ds, h = element_header(d, p); sdims = struct.unpack("<" + "i" * (ds // 4), d[p + h:p + h + ds]); p += h + ds + pad(ds)
    _, ns, h = element_header(d, p); name = d[p + h:p + h + ns].decode(); p += h + ns + (pad(ns) if h == 8 else 4 - ns)
    fl = struct.unpack("<i", d[p + 4:p + 8])[0]; p += 8      # field-name length (small element)
    _, nb, h = element_header(d, p); fields = [d[p + h + i:p + h + i + fl].split(b"\0")[0].decode() for i in range(0, nb, fl)]
    p += h + nb + pad(nb)
    # first field value: miMATRIX tag, array flags, dims. Stop after the dims.
    t, _, _ = element_header(d, p)
    if t != 14:
        raise ValueError(f"first field is not miMATRIX (type {t})")
    q = p + 8
    cls = struct.unpack("<II", d[q + 8:q + 16])[0] & 0xFF
    q += 16
    _, ds2, h2 = element_header(d, q)
    dims = list(struct.unpack("<" + "i" * (ds2 // 4), d[q + h2:q + h2 + ds2]))
    return dict(variable=name, struct_dims=list(sdims), fields=fields, first_field=fields[0], first_field_class=cls,
                first_field_dims=dims, decompressed_bytes_used=q + h2 + ds2)


out = {}
for sub in ("spikes_gratings", "spikes_spontaneous"):
    for f in sorted((ROOT / sub).glob("*.mat")):
        raw = f.read_bytes()
        out[f"{sub}/{f.name}"] = dict(sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), **first_field_dims(raw))
print(json.dumps(out, indent=1))
(Path(__file__).parent / "trial_structure.json").write_text(json.dumps(out, indent=1) + "\n")
