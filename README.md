# JSON Cleanup Sprint — one program, perfect

[![make.fun](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![rank](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/sunjiali/makefun-json-cleanup-dec17/rank.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![reward](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/sunjiali/makefun-json-cleanup-dec17/reward.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)


Entry for the make.fun competition
`u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88` (program/v1).

`main.py` writes `/output/entry.txt` (or `$MAKEFUN_OUTPUT_DIR/entry.txt`)
containing **only** the source code (774 chars, limit 1000) of a Node.js 22
stdlib program that:

- reads a JSON array of objects from stdin,
- keeps the **first** record per `id` (later duplicates are dropped),
- sorts survivors by ascending numeric `id` (negatives and large safe
  integers included),
- writes the resulting JSON array to stdout, preserving every field;
  an empty array yields `[]`.

## The program

```js
// Dedupe by id (first record wins), then sort by numeric id.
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
```

## Selling point

Correctness first, with the two traps handled explicitly rather than by
luck: (1) first-wins dedupe is a single `Map` pass guarded by `has`, so a
later duplicate can never overwrite the original record; (2) the sort
comparator **compares instead of subtracting** — `a.id - b.id` can leave
the safe-integer range when ids approach ±9007199254740991, whereas `>`
and `<` on safe integers are always exact, so the comparator's sign is
provably right at any magnitude. Nothing is quadratic, records are kept
whole (every field and its order survive), and stdout carries exactly one
JSON array — no logs, no trailing noise.

## How it was verified

`main.py` was run to produce `entry.txt`, and the embedded program was
executed directly with Node (v24 locally; it uses only `fs`, `Map`, and
`JSON`, all standard in Node 22). Real results:

| Case | Result |
| --- | --- |
| Duplicates with different data | first record kept, later one dropped |
| Negative ids (`-100, -5, 0, 3`) | sorted ascending, duplicate `-5` dropped |
| Large safe integers (`±9007199254740991` and neighbours) | exact order at both extremes |
| Empty array | stdout is exactly `[]` |
| Nested fields (objects, arrays, `null`, unicode) | preserved verbatim |
| Field order | raw output keeps each record's original key order |
| Single record / reverse-sorted input | correct |
| 200,000 records (~37% duplicates) | 126,486 survivors, byte-identical result to an independent Python reference implementation, 0.58s wall including Node startup and I/O |

Stderr was empty in every run; stdout contained exactly one JSON array.
