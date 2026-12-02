# Operator records

The operator steps of this plan (`55-voice-review`, `57-print-review`, `59-ci-evidence`, `61-audit`) each write one record file here. The gate of the step reads the line `approved-on: <date>` in the record. Do not write a secret, an account name or a personal path in a record.
