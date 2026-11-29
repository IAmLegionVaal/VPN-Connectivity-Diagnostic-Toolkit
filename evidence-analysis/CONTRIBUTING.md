# Contributing

Created by Dewald.

Use synthetic inputs only. Add a behavioral regression test for a changed rule, document its evidence limits, and run `python -m unittest discover -s tests -v`. Do not add telemetry, credentials, automatic repairs or network requests to the offline engine. Review documentation, fixtures, file names, commit messages and metadata for identifying information. Use personal attribution and preserve the existing repository history. Changes to live collectors require separate environment validation; mocks do not establish hardware correctness.
