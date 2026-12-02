---
id: 01-hygiene
status: done
depends_on: []
touches:
  - .vs/*
  - Course/.vs/*
  - Setup/.ipynb_checkpoints/*
  - _static/.ipynb_checkpoints/*
  - .gitignore
  - exercises/inventory.tsv
  - exercises/check_inventory.py
lane: none
gate: test -z "$(git ls-files .vs Course/.vs Setup/.ipynb_checkpoints _static/.ipynb_checkpoints)" && python3 exercises/check_inventory.py && python3 exercises/check_book.py --static
requirements: [R7]
claimed_by: claude sonnet
claimed_at: "2026-12-02T00:36:38Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Stop tracking editor and checkpoint files

## Change

- Remove these tracked files from Git with `git rm`: all files under `.vs/`, `Course/.vs/`, `Setup/.ipynb_checkpoints/` and `_static/.ipynb_checkpoints/`. They are editor state and notebook checkpoints from the original repository. No reader needs them.
- `.gitignore`: add rules that keep `.vs/` and `.ipynb_checkpoints/` out at any depth. Keep the rules that are there.
- `exercises/check_inventory.py` reads the baseline commit, so the removed files stay in the baseline list. If the check needs a change to accept that a baseline file is now absent on purpose, mark those rows in `exercises/inventory.tsv` with a reason (`removed: editor state, R7c`) and make the check accept only that marked case. Do not make the check accept any other missing file.

## Do not change

- Any other file. The gate.

## Done when

- `git ls-files` shows no file under the four folders, and the inventory check and the static book check pass.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

(none)
