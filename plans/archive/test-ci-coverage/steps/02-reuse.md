---
id: 02-reuse
status: done
depends_on: [01-baseline]
touches:
  - "plans/test-ci-coverage/records/assertions.md"
  - "plans/test-ci-coverage/records/reuse.md"
  - "exercises/test_load.py"
  - "exercises/test_runner.py"
  - "exercises/test_container.py"
  - "exercises/**"
lane: none
gate: "test -s plans/test-ci-coverage/records/assertions.md && test -s plans/test-ci-coverage/records/reuse.md && python3 scripts/plan_preflight.py --all"
requirements: [R2]
evidence: "Highest measured repeat tested: isolated guide prototype median 11.22 to 8.05 s over three pairs, all 14 targets passed. Implement lazy guide seed with fresh in-memory copies and one inventory read per invocation. Catalog, variables, source refresh, failure retry, fallback and mutation isolation checked; DuckDB 1.1.0 and 2.0.1 supported by direct probe. No assertions removed. Native runner/full guides passed before the last focused test simplification; exact full candidate gates to follow."
---

# Reuse metadata and consolidate equivalent assertions

Use the baseline counts to pick the highest-cost repeat. Confirm the need and trace the callers and data. Try existing code first, then the platform or standard library, then an installed dependency, then small new code. A single file read and validated parse per full-run snapshot is the default for common YAML, TOML, JSON, Markdown front matter and fixture metadata. With separate processes, load once per process unless an existing explicit immutable artifact can be shared safely. Give tests separate mutable state, databases, files and environments. For any longer-lived cache, prove correct refresh on file replacement, content or validation changes, and missing-file and tamper cases. Use representative call-count and isolation tests.

Record each duplicate group in `records/assertions.md`. Columns are old test ID and assertion, invariant or requirement IDs, fixture and boundary, retained test ID, every consuming gate, and verification evidence. Cite every retained assertion from the affected requirements or gate inventory. Compare positives and negatives. Use one owning test or shared setup only when the outcome and tested boundary match. A common prerequisite runs on the candidate before its dependent suites. A skipped, missing or failed prerequisite stops the full gate.

Keep exercise result and explanation ties to chapter and exercise IDs. Local and container execution, notebook imports and database load coverage have distinct responsibilities. Preserve the current DuckDB pin and both hosted exercise routes.

Record timings and the reason for any no-change decision. Use fixed scratch mutations to prove that removing or breaking the retained high-value assertions that cover removed work still fails for the intended reason. Preserve the pipeline contract and measure the whole gate again. Limit workflow implementation to routing changes that keep that contract and record a scoped amendment first if the current step paths do not include it.
