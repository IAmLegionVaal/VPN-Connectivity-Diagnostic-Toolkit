# Split DNS comparison

Created by Dewald. Version 0.1.0-beta.1 — beta, offline evidence analysis.

This tool adds a reproducible review of normalized diagnostic evidence. It reads only the file you select, runs deterministic rules, and emits structured JSON. It does not connect to a device or tenant, execute repairs, collect credentials, or transfer data. It uses only the Python standard library; Python 3.11 or later is required.

## Quick start

Run from this directory after reviewing the source:

```console
python analyzer.py fixtures/synthetic.json --as-of 2030-01-01T00:00:00Z
python analyzer.py fixtures/synthetic.json --output review.json
python -m unittest discover -s tests -v
```

The fixture is entirely synthetic. A new output file is written only when requested. Existing output files are refused. Choose an unsynchronized local directory when handling sensitive evidence; the application does not control OS backup or cloud synchronization. No elevation is needed.

## Inputs and results

See [SCHEMA.md](SCHEMA.md) for the exact normalized input contract. Raw vendor exports require deliberate normalization; this is not a raw Graph/Partner Center/log importer. Unknown fields are rejected to prevent accidental use of unrelated records. Missing observations remain unknown. Results use record numbers rather than source identifiers and fixed explanation text.

`--as-of` accepts a timezone-qualified timestamp. `--warning-days` defaults to 30, allowed range 0–3650. Exit 0 means analysis completed, not that the environment is healthy. `--fail-on-findings` returns 1 for warning/high findings. Invalid input or unavailable output returns 2. Unknown findings still require review even if the process exits 0.

## Diagnostic workflow

Capture apex and www separately, on and off the authorized VPN, using the same DNS record type and a short capture window. Record resolver errors distinctly from NXDOMAIN. Review internal apex zone ownership, conditional forwarding, route selection and interface metrics. A different apex can be intentional; do not rewrite DNS or hosts entries based only on this report.

## Architecture and operational guidance

- [Architecture](ARCHITECTURE.md): validation, rules and report boundaries.
- [Runbook and troubleshooting](RUNBOOK.md): evidence collection and interpretation.
- [Security](SECURITY.md): least privilege, privacy and reporting.
- [Validation](VALIDATION.md): tested behavior and untested environments.
- [Contributing](CONTRIBUTING.md): changes and synthetic regression cases.

No result establishes a root cause by itself. This beta implements the documented offline rules only; live collection and full product/environment certification are outside this version's scope.

## Optional PowerShell collector

Review the included `Collect-*.ps1` helper and run `Get-Help` for parameters. Collection requires an explicit `-Collect` switch; DNS requests require `-Probe` plus the chosen name and both resolvers. These helpers print normalized JSON only and never save raw provider output. Redirect only to a suitable private local file. Use Windows PowerShell 5.1 or PowerShell 7 on Windows. Provider denial and ambiguous evidence remain unknown. Tests use fake providers and do not establish live hardware/provider compatibility.

## Detailed operating reference

[Operator guide](OPERATOR-GUIDE.md) includes evidence mappings, complete procedures, parameter and exit-code tables, the rule catalogue, troubleshooting and a real CLI-generated [synthetic result](examples/expected-report.json).
