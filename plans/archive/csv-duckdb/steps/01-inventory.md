---
id: 01-inventory
status: done
depends_on: []
touches:
  - exercises/inventory.tsv
  - exercises/check_inventory.py
lane: none
gate: python3 exercises/check_inventory.py
requirements: [R1, R2, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:37:52Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Trace the book’s examples back to their inputs

Start at book commit `6a497f1`. Walk the 15 root notebooks in _toc.yml order. Record source/cell position, lesson, data objects, SQL dialect feature, output or instructional image, desired observable and owner. Include SQL embedded in Markdown, notebook attachments, charts and saved result displays. Identify intentional bad queries separately from bugs. Map Setup and Course SQL, student lab files, solutions and bundled copies to examples or explicitly marked historical setup. Confirm which files hold distinct input data. Work entirely within this checkout.

Write a checker that enumerates baseline cells, figures and course/setup files independently of the inventory. Fail on missing coverage, ambiguous ownership or duplicate IDs. Demonstrate it catches a removed row. Capture suspected bugs as hypotheses until reproduced.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
