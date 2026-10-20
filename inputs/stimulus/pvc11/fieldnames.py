"""pvc-11: list the top-level variable and struct field names of each spike .mat WITHOUT decompressing the field
data (timing fields only, never spikes; Will 2026-10-20). MAT v5: each variable is one miCOMPRESSED zlib stream whose
first bytes hold the miMATRIX header, the array name and, for a struct, the field-name block. Only the first 8 KiB
of decompressed output are produced (zlib max_length), which ends before any field's data."""
import json
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path("/home/combust/fmexplorer/criticality_tool/data/pvc-11/data_and_scripts")


def elements(raw):
    """Yield (name, class, dims, fieldnames) for each top-level variable."""
    off = 128
    while off + 8 <= len(raw):
        typ, size = struct.unpack("<II", raw[off:off + 8])
        body = raw[off + 8:off + 8 + size]
        off += 8 + size + ((8 - size % 8) % 8 if typ != 15 else 0)
        if typ != 15:
            continue
        d = zlib.decompressobj().decompress(body, 8192)     # header + name + field names only
        t, s = struct.unpack("<II", d[0:8])                  # miMATRIX
        p = 8
        _, _ = struct.unpack("<II", d[p:p + 8]); flags = struct.unpack("<II", d[p + 8:p + 16]); p += 16
        cls = flags[0] & 0xFF
        dt, ds = struct.unpack("<II", d[p:p + 8]); dims = struct.unpack("<" + "i" * (ds // 4), d[p + 8:p + 8 + ds])
        p += 8 + ds + ((8 - ds % 8) % 8)
        nt, ns = struct.unpack("<II", d[p:p + 8])
        if nt >> 16:                                         # small data element
            ns = nt >> 16
            name = d[p + 4:p + 4 + ns].decode(); p += 8
        else:
            name = d[p + 8:p + 8 + ns].decode(); p += 8 + ns + ((8 - ns % 8) % 8)
        fields = None
        if cls == 2:                                         # mxSTRUCT_CLASS
            # field-name length: a small data element (miINT32, 4 bytes) -> value in the next 4 bytes
            fl = struct.unpack("<i", d[p + 4:p + 8])[0]
            q = p + 8
            nt2, ns2 = struct.unpack("<II", d[q:q + 8])
            blk = d[q + 8:q + 8 + ns2]
            fields = [blk[i:i + fl].split(b"\0")[0].decode() for i in range(0, ns2, fl)]
        yield name, cls, dims, fields


out = {}
for sub in ("spikes_gratings", "spikes_movies", "spikes_spontaneous"):
    for f in sorted((ROOT / sub).glob("*.mat")):
        out[f"{sub}/{f.name}"] = [dict(name=n, cls=c, dims=list(dm), fields=fl) for n, c, dm, fl in elements(f.read_bytes())]
print(json.dumps(out, indent=1))
(Path(__file__).parent / "fieldnames.json").write_text(json.dumps(out, indent=1) + "\n")
