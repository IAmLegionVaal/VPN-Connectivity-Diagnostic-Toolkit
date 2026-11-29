# Architecture

Created by Dewald.

```text
Authorized evidence -> local normalization -> bounded JSON reader
                    -> strict schema checks -> pure evaluate function
                    -> numbered findings -> console or opt-in new file
```

The rule engine has no operating-system collection or network dependencies. `analyze` accepts a supplied time for deterministic replay; `evaluate` interprets one record. Validation rejects unsupported types rather than coercing strings to booleans. The CLI translates safe failures into exit 2 without exposing raw exception details. A partial output can remain after a filesystem write failure; delete or relocate it before retrying. Never assume a zero exit code certifies operational health.

Rules deliberately separate unavailable evidence from negative observations. This reduces false certainty but cannot detect falsified input. Local file permissions, provenance, evidence collection completeness and retention remain operator responsibilities. The rule set is intentionally small and auditable. Version changes require compatibility notes and tests; schema-breaking changes require a new schema version.
