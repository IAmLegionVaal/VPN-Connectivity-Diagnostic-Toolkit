# Validation

Created by Dewald.

The test suite exercises deterministic analysis, input validation, no-overwrite behavior, CLI output, size bounds and rule changes using synthetic fixtures. See the associated CI run for the platform matrix result of a specific commit. Do not infer a successful run merely from this workflow's existence.

No live tenant, SQL login, domain cancellation, permission mutation, PIN re-enrollment or physical-device test has been performed by these synthetic tests. This is a beta release, not production certification.

## Local execution record — 2026-11-29

Python unit tests were run successfully on Windows using Python 3.15. Synthetic adapter tests were included where supplied. All 25 PowerShell files across the portfolio additions and existing toolkits parsed successfully. The collector tests passed with mocked providers under Windows PowerShell 5.1 and PowerShell 7. No live provider or network probe was executed. The published CI workflow separately tests Python 3.11 and 3.13 on Windows and Linux. Its result must be verified for the published commit.
