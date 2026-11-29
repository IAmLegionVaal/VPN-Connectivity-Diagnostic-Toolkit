# Runbook and troubleshooting

Created by Dewald.

1. Establish authorized scope and intended configuration. Start without elevation.
2. Capture only the required evidence. Keep raw evidence private and preserve collection context.
3. Normalize states using SCHEMA.md; explicitly leave unverified facts unknown.
4. Run the synthetic fixture first, then the selected normalized file.
5. Investigate warning/high and unknown findings. Compare against intended behavior.
6. Record any separately approved intervention and repeat the same observations afterward.
7. Publish only a reconstructed case; keep original reports outside source control.

Capture apex and www separately, on and off the authorized VPN, using the same DNS record type and a short capture window. Record resolver errors distinctly from NXDOMAIN. Review internal apex zone ownership, conditional forwarding, route selection and interface metrics. A different apex can be intentional; do not rewrite DNS or hosts entries based only on this report.

## Failure handling

| Symptom | Check |
| --- | --- |
| Exit 2 | JSON syntax/types, duplicate keys, timezone, two MiB size limit, path permissions, existing output |
| Unknown findings | Missing evidence, collection context, denied providers, incomplete exports |
| No warnings | Does not prove safety; review scope and unknown findings |
| Different time-based results | Supply the same --as-of timestamp and review window |
| Cannot run PowerShell helper | Follow organizational signing policy; do not weaken execution policy |

## Evidence limitations

Unit tests use synthetic data. Neither tenant access, production remediation nor physical hardware acceptance is asserted. A before/after improvement is a verified symptom observation only when actually recorded; hypotheses remain unconfirmed until supported by independent causal evidence.

## Technical references

