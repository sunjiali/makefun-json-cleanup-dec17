#!/usr/bin/env python3
"""Emit the entry: a Node.js 22 stdlib program (source only) that
dedupes a JSON array by id (first record wins) and sorts by id."""
import os
from pathlib import Path

JS = r"""// Dedupe by id (first record wins), then sort by numeric id.
// One pass into a Map: O(n) average, no quadratic scans; the
// sort is the only super-linear step. Records are kept whole,
// so every field (and its order) survives untouched.
const fs = require('fs');
const text = fs.readFileSync(0, 'utf8').trim();
const rows = text ? JSON.parse(text) : [];
const first = new Map();
for (const r of rows) if (!first.has(r.id)) first.set(r.id, r);
const out = [...first.values()];
// Compare, never subtract: a.id - b.id can leave the safe-integer
// range for large ids, while > and < on safe integers are exact,
// so this comparator's sign is provably correct at any magnitude.
out.sort((a, b) => (a.id > b.id) - (a.id < b.id));
process.stdout.write(JSON.stringify(out));
"""


def main() -> None:
    assert 1 <= len(JS) <= 1000, f"entry must be 1-1000 chars, got {len(JS)}"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "entry.txt").write_text(JS, encoding="utf-8")
    print(f"wrote {out_dir / 'entry.txt'} ({len(JS)} chars)")


if __name__ == "__main__":
    main()
