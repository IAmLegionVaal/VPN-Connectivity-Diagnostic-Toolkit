"""Offline evidence analysis. Created by Dewald. MIT license.

No network calls, subprocesses, credentials, or automatic repair operations.
"""
import argparse
import json
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

VERSION = "0.1.0-beta.1"
MAX_BYTES = 2 * 1024 * 1024

class InputError(ValueError):
    """Invalid or incomplete evidence envelope."""

def obj(value, allowed, required=()):
    if not isinstance(value, dict) or set(value) - set(allowed) or set(required) - set(value):
        raise InputError("Object has missing or unsupported fields; see SCHEMA.md.")
    return value

def enum(value, choices):
    if value not in choices or not isinstance(value, str):
        raise InputError("Unsupported state value; see SCHEMA.md.")
    return value

def tri(value):
    if value is not None and type(value) is not bool:
        raise InputError("Evidence states must be true, false or null.")
    return value

def count(value):
    if type(value) is not int or not 0 <= value <= 1000000:
        raise InputError("Count must be an integer from zero to one million.")
    return value

def timestamp(value):
    if not isinstance(value, str) or len(value) > 40:
        raise InputError("Expected an ISO 8601 timestamp with timezone.")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise InputError("Expected an ISO 8601 timestamp with timezone.") from None
    if result.tzinfo is None:
        raise InputError("Timestamp must include timezone.")
    return result.astimezone(timezone.utc)

def finding(code, severity, explanation):
    return {"code": code, "severity": severity, "explanation": explanation}

def envelope(data):
    obj(data, ("schema_version", "records"), ("schema_version", "records"))
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise InputError("Unsupported schema version.")
    records = data["records"]
    if not isinstance(records, list) or not 1 <= len(records) <= 10000:
        raise InputError("Provide between one and ten thousand records.")
    return records

def analyze(data, *, as_of=None, warning_days=30):
    if type(warning_days) is not int or not 0 <= warning_days <= 3650:
        raise InputError("Warning days must be between zero and 3650.")
    now = timestamp(as_of) if as_of else datetime.now(timezone.utc)
    records = envelope(data)
    results = [evaluate(record, now, warning_days) for record in records]
    return {"schema_version": 1, "tool_version": VERSION,
            "mode": "offline-evidence", "as_of": now.isoformat(),
            "results": [{"record_number": i + 1, **result} for i, result in enumerate(results)],
            "limitations": "Evidence review only; no live validation or root-cause proof."}

def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError("Duplicate JSON object key.")
        result[key] = value
    return result

def read_input(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise InputError("Input exceeds the two MiB limit.")
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object,
                      parse_constant=lambda _: (_ for _ in ()).throw(InputError("Invalid JSON constant.")))

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Local normalized JSON evidence; never raw production logs")
    parser.add_argument("--output", help="Optional new local report file; existing files are never overwritten")
    parser.add_argument("--as-of", help="ISO 8601 timestamp with timezone for reproducible results")
    parser.add_argument("--warning-days", type=int, default=30)
    parser.add_argument("--fail-on-findings", action="store_true", help="Exit 1 for warning/high findings")
    parser.add_argument("--version", action="version", version=VERSION)
    args = parser.parse_args(argv)
    try:
        result = analyze(read_input(args.input), as_of=args.as_of, warning_days=args.warning_days)
        encoded = json.dumps(result, indent=2, allow_nan=False) + "\n"
        if args.output:
            with Path(args.output).open("x", encoding="utf-8") as stream:
                stream.write(encoded)
        else:
            print(encoded, end="")
        flagged = any(f["severity"] in ("warning", "high") for r in result["results"] for f in r["findings"])
        return 1 if args.fail_on_findings and flagged else 0
    except (OSError, UnicodeError, ValueError, TypeError, RecursionError):
        # Do not echo input values, local paths, provider errors or identifiers.
        print("Input or output unavailable/invalid. Check schema, size, permissions and output existence.", file=sys.stderr)
        return 2


def evaluate(record, now, warning_days):
    names = ('apex_internal','apex_external','www_internal','www_external')
    obj(record, (*names,'apex_answers_equal','www_answers_equal','vpn_connected'))
    states = {k: enum(record.get(k,'unavailable'), ('answer','nxdomain','timeout','unavailable')) for k in names}
    tri(record.get('vpn_connected'))
    findings = []
    for label in ('apex','www'):
        equal = tri(record.get(label + '_answers_equal'))
        both = all(states[label + '_' + resolver] == 'answer' for resolver in ('internal','external'))
        if not both and equal is not None:
            raise InputError('Equality requires two successful answers.')
        if both and equal is False:
            findings.append(finding(label + '_split_answer','warning','Different resolver answers observed; split DNS can be intentional and is not itself a fault.'))
        elif not both or equal is None:
            findings.append(finding(label + '_comparison_unknown','unknown','Insufficient successful answers for a comparable observation.'))
    if record.get('apex_answers_equal') is False and record.get('www_answers_equal') is True:
        findings.append(finding('apex_www_divergence','info','Apex differs while www agrees; validate internal zone ownership and intended web destination.'))
    return {'dns_states': states, 'findings': findings}

if __name__ == "__main__":
    sys.exit(main())
