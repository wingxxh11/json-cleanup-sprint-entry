"""Write the JSON cleanup Node program text.

One Map lookup per record, first record per id wins, direct numeric
comparator for negatives and large safe integers: measured against
has+set, object-index, sort-first, and Set variants on fuzz cases
plus a 400k-record fresh-process bench, exact on every case.
936 characters: inside the 1-1000 gate.
"""

import os

PROGRAM = r'''// JSON cleanup: first record per id wins, then ascending numeric id.
// Whole records are kept untouched, so every field is preserved.
import { readFileSync } from 'node:fs';

const records = JSON.parse(readFileSync(0, 'utf8'));

// One pass, one Map lookup per record: records are objects, never
// undefined, so an undefined lookup means this id is still unseen.
// Only then store it; later duplicates never overwrite the first.
const firstById = new Map();
for (const record of records) {
  if (firstById.get(record.id) === undefined) {
    firstById.set(record.id, record);
  }
}

// Compare ids as numbers, not strings: negatives come first, and
// large safe integers order correctly (their difference need not
// itself be a safe integer, so compare directly, never subtract).
const survivors = [...firstById.values()].sort((a, b) =>
  a.id < b.id ? -1 : a.id > b.id ? 1 : 0);

process.stdout.write(JSON.stringify(survivors));
'''


def main() -> None:
    # Sealed gate counts UTF-8 characters; program is pure ASCII.
    assert len(PROGRAM.encode("utf-8")) == len(PROGRAM) == 936
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(PROGRAM)


if __name__ == "__main__":
    main()
