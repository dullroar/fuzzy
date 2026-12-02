# Acceptance agreement

### R1. Keep the original book
Use `6a497f1` as the source baseline. Preserve narrative, chapter identity, order, credits and illustrations. For each screenshot or saved display that teaches a result, give the reader a runnable replacement at that point, with an input to vary and an observable answer.

### R2. Make CSV the source of data
Ship the exercise inputs as documented, editable, UTF-8 CSVs. Preserve imperfect source values, significant zeros, keys and duplicates. Derived views and scores come from the SQL. Editing a copied CSV must predictably change a documented result on reload.

### R3. Teach portable DuckDB SQL
Use one set of lesson queries from the CLI and the existing notebooks. A new learner can recreate all tables and views from relative paths and local files. Give Windows, macOS and Linux readers the same query and expected result. Report platform verification individually. The teaching path requires no running database server, DSN, container, network service or companion checkout.

Docker, BusyBox and Windows Sandbox are optional environments for demos and exercises. Use the same CSVs, DuckDB queries and expected results in each environment selected.

### R4. Correct examples and verify the book
Reproduce and repair every confirmed defect in the reader examples, student exercises and solutions. Preserve intentionally dirty records and intentionally failing lessons with explicit assertions. Execute from empty state with strict error handling, reconcile every inventory item and build the whole book. Cached output cannot satisfy an execution check.

## Authority and evidence

The owner requested an interactive revision of this open-source edition. The directory names, exercise interface and step boundaries are implementation choices. Use the local edition as the editorial baseline. Preserve voice, sequence, attribution and licensing. Limit prose changes to exercise instructions, transitions, factual corrections and the setup they require. Review prose diffs against that baseline. Leave publisher material outside the source set.

The executor can repair examples, fixtures and reader instructions inside the step scope. Record each reproduced bug with its original location, failing input, expected behavior and passing check. If a fix belongs to a later step, hand it off by inventory ID. A final audit must account for every defect. A failing check needs a diagnosis or an explicit blocker. Keep evidence compact and keep machine-specific logs outside Git.
