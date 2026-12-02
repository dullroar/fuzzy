# Defects found in the capstone course section

The capstone is new text, so it has no ported defect. Each row is a defect found while the section was made, with the
outcome. Case IDs start with the tag (see `coverage.md`).

| Location | Failing input | Expected behavior | Outcome | Passing case |
| --- | --- | --- | --- | --- |
| `18b` street macro | A map lookup with the arrow lambda `w -> ...` | DuckDB 2 fails the statement and asks for the new syntax, unless a setting is changed. | Repaired: the macro uses `lambda w: ...`. | `B18-04` |
