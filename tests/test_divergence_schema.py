# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SNN-DIVERGENCE-HARNESS — divergence oracle and report wire schema validation
"""Exercise the two pinned divergence schemas and the validator's refusals."""

from __future__ import annotations

import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import pytest

from divergence_schema import (
    EXIT_INVALID,
    EXIT_UNAVAILABLE,
    EXIT_USAGE,
    EXIT_VALID,
    MAX_BYTES,
    MAX_DEPTH,
    ORACLE_SCHEMA_ID,
    REPORT_SCHEMA_ID,
    ROOT,
    SCHEMA_SHA256,
    SchemaIssue,
    SchemaUnavailableError,
    main,
    pinned_bytes,
    schema_relative,
    validate,
)

FIXTURES = Path(__file__).parent / "fixtures"
SCHEMA_IDS = (ORACLE_SCHEMA_ID, REPORT_SCHEMA_ID)
CASES = [
    (schema_id, case)
    for schema_id in SCHEMA_IDS
    for case in json.loads(
        (FIXTURES / f"{schema_id}.shape_cases.json").read_text(encoding="utf-8")
    )["shape_cases"]
]
_STATED = "does not meet {0} at schema {1}"
EXPECTED: dict[tuple[str, str], tuple[SchemaIssue, ...]] = {
    (ORACLE_SCHEMA_ID, "welch-and-dkw-endpoints"): (),
    (ORACLE_SCHEMA_ID, "paired-endpoint"): (),
    (ORACLE_SCHEMA_ID, "missing-owned-id"): (SchemaIssue("", "required", 'lacks "schema_id"'),),
    (ORACLE_SCHEMA_ID, "other-profile"): (
        SchemaIssue(
            "/profile_id", "const", "does not meet const at schema /properties/profile_id/const"
        ),
    ),
    (ORACLE_SCHEMA_ID, "unknown-top-member"): (
        SchemaIssue(
            "",
            "additionalProperties",
            "does not meet additionalProperties at schema /additionalProperties",
        ),
    ),
    (ORACLE_SCHEMA_ID, "loosened-alpha"): (
        SchemaIssue(
            "/alpha_total_agreement",
            "const",
            "does not meet const at schema /properties/alpha_total_agreement/const",
        ),
    ),
    (ORACLE_SCHEMA_ID, "one-backend"): (
        SchemaIssue(
            "/scopes/0/backend_pair",
            "minItems",
            "does not meet minItems at schema /properties/scopes/items/properties/backend_pair/minItems",
        ),
    ),
    (ORACLE_SCHEMA_ID, "optional-stopping"): (
        SchemaIssue(
            "/scopes/0/stopping_rule",
            "const",
            "does not meet const at schema /properties/scopes/items/properties/stopping_rule/const",
        ),
    ),
    (ORACLE_SCHEMA_ID, "distance-endpoint-with-margin"): (
        SchemaIssue(
            "/scopes/0/endpoints/1",
            "not",
            "does not meet not at schema /properties/scopes/items/properties/endpoints/items/allOf/0/then/not",
        ),
    ),
    (ORACLE_SCHEMA_ID, "equivalence-endpoint-without-upper-margin"): (
        SchemaIssue("/scopes/0/endpoints/0", "required", 'lacks "upper_margin"'),
    ),
    (ORACLE_SCHEMA_ID, "equivalence-endpoint-with-distance"): (
        SchemaIssue(
            "/scopes/0/endpoints/0",
            "not",
            "does not meet not at schema /properties/scopes/items/properties/endpoints/items/allOf/0/else/not",
        ),
    ),
    (ORACLE_SCHEMA_ID, "paired-endpoint-without-pairing"): (
        SchemaIssue("/scopes/0/endpoints/0", "required", 'lacks "pairing_ref"'),
    ),
    (ORACLE_SCHEMA_ID, "unpaired-endpoint-with-pairing"): (
        SchemaIssue(
            "/scopes/0/endpoints/0",
            "not",
            "does not meet not at schema /properties/scopes/items/properties/endpoints/items/allOf/1/else/not",
        ),
    ),
    (ORACLE_SCHEMA_ID, "one-replicate"): (
        SchemaIssue(
            "/scopes/0/endpoints/0/n_a",
            "minimum",
            "does not meet minimum at schema /properties/scopes/items/properties/endpoints/items/properties/n_a/minimum",
        ),
    ),
    (ORACLE_SCHEMA_ID, "non-decimal-margin"): (
        SchemaIssue(
            "/scopes/0/endpoints/0/lower_margin",
            "pattern",
            "does not meet pattern at schema /properties/scopes/items/properties/endpoints/items/properties/lower_margin/pattern",
        ),
    ),
    (ORACLE_SCHEMA_ID, "bad-reference-digest"): (
        SchemaIssue(
            "/numerical_method_ref/digest",
            "pattern",
            "does not meet pattern at schema /properties/numerical_method_ref/properties/digest/pattern",
        ),
    ),
    (REPORT_SCHEMA_ID, "inconclusive-scope"): (),
    (REPORT_SCHEMA_ID, "missing-owned-id"): (SchemaIssue("", "required", 'lacks "schema_id"'),),
    (REPORT_SCHEMA_ID, "oracle-identifier"): (
        SchemaIssue(
            "/schema_id", "const", "does not meet const at schema /properties/schema_id/const"
        ),
    ),
    (REPORT_SCHEMA_ID, "missing-limitations"): (
        SchemaIssue("", "required", 'lacks "limitations"'),
    ),
    (REPORT_SCHEMA_ID, "no-scope"): (
        SchemaIssue(
            "/scopes", "minItems", "does not meet minItems at schema /properties/scopes/minItems"
        ),
    ),
    (REPORT_SCHEMA_ID, "unknown-scope-verdict"): (
        SchemaIssue(
            "/scopes/0/verdict",
            "enum",
            "does not meet enum at schema /properties/scopes/items/properties/verdict/enum",
        ),
    ),
    (REPORT_SCHEMA_ID, "endpoint-without-reason"): (
        SchemaIssue("/scopes/0/endpoints/1", "required", 'lacks "reason"'),
    ),
    (REPORT_SCHEMA_ID, "unknown-endpoint-member"): (
        SchemaIssue(
            "/scopes/0/endpoints/1",
            "additionalProperties",
            "does not meet additionalProperties at schema /properties/scopes/items/properties/endpoints/items/additionalProperties",
        ),
    ),
    (REPORT_SCHEMA_ID, "zero-error-numerator"): (
        SchemaIssue(
            "/scopes/0/endpoints/0/equivalence_interval/error_fraction/numerator",
            "pattern",
            "does not meet pattern at schema /properties/scopes/items/properties/endpoints/items/properties/equivalence_interval/properties/error_fraction/properties/numerator/pattern",
        ),
    ),
    (REPORT_SCHEMA_ID, "non-decimal-estimate"): (
        SchemaIssue(
            "/scopes/0/endpoints/0/point_estimate",
            "pattern",
            "does not meet pattern at schema /properties/scopes/items/properties/endpoints/items/properties/point_estimate/pattern",
        ),
    ),
}


def _case(schema_id: str, case_id: str) -> bytes:
    """Return one shape case's input bytes.

    Parameters
    ----------
    schema_id : str
        The schema the case belongs to.
    case_id : str
        The case's identifier in its fixture.

    Returns
    -------
    bytes
        The case input.
    """
    case = next(c for s, c in CASES if s == schema_id and c["case_id"] == case_id)
    return json.dumps(case["input"]).encode()


@pytest.mark.parametrize("schema_id", SCHEMA_IDS)
def test_each_schema_file_is_its_pinned_bytes(schema_id: str) -> None:
    """Each hosted schema hashes to its pin, names itself and refers to nothing else.

    Parameters
    ----------
    schema_id : str
        The hosted schema.
    """
    data = (ROOT / schema_relative(schema_id)).read_bytes()
    assert hashlib.sha256(data).hexdigest() == SCHEMA_SHA256[schema_id]
    assert json.loads(data)["$id"] == f"urn:gotm:schema:{schema_id}"
    assert b'"$ref"' not in data


@pytest.mark.parametrize(
    ("schema_id", "design_sha256"),
    [
        (ORACLE_SCHEMA_ID, "c5471e09a1c8a9bbef5f9d2b156f2dbb7b83383b9f32f201c363d5db17afa219"),
        (REPORT_SCHEMA_ID, "2487b94ed0465e314b32e721ca3f2ee39ead263fae5daf9896518a787a4fdc5a"),
    ],
)
def test_each_hosted_schema_is_its_reviewed_design_under_the_schema_namespace(
    schema_id: str, design_sha256: str
) -> None:
    """Replacing the hosted identifier by the design identifier restores the reviewed bytes.

    Parameters
    ----------
    schema_id : str
        The hosted schema.
    design_sha256 : str
        The SHA-256 of its reviewed design draft.
    """
    hosted = (ROOT / schema_relative(schema_id)).read_bytes()
    design = hosted.replace(
        f'"urn:gotm:schema:{schema_id}"'.encode(), f'"urn:gotm:design:{schema_id}"'.encode(), 1
    )
    assert design != hosted
    assert hashlib.sha256(design).hexdigest() == design_sha256


def test_every_shape_case_has_its_expected_issues() -> None:
    """The expectations cover exactly the authored cases, with admissible records in both schemas."""
    assert sorted(EXPECTED) == sorted((s, c["case_id"]) for s, c in CASES)
    for schema_id in SCHEMA_IDS:
        accepted = [c for s, c in CASES if s == schema_id and c["expected_schema"] == "accept"]
        assert accepted


@pytest.mark.parametrize(
    ("schema_id", "case"), CASES, ids=[f"{s.split('.')[1]}-{c['case_id']}" for s, c in CASES]
)
def test_each_shape_case_yields_exactly_its_expected_issues(
    schema_id: str, case: dict[str, str]
) -> None:
    """An ``accept`` case gives no issue, and a ``refuse`` case gives exactly the issues it names.

    Parameters
    ----------
    schema_id : str
        The schema the case belongs to.
    case : dict[str, str]
        One shape case and its expected schema outcome.
    """
    issues = validate(schema_id, _case(schema_id, case["case_id"]))
    assert issues == EXPECTED[(schema_id, case["case_id"])]
    assert (issues == ()) is (case["expected_schema"] == "accept")


def test_an_oracle_is_not_a_report() -> None:
    """A record admitted by one schema is refused by the other."""
    assert validate(ORACLE_SCHEMA_ID, _case(ORACLE_SCHEMA_ID, "welch-and-dkw-endpoints")) == ()
    issues = validate(REPORT_SCHEMA_ID, _case(ORACLE_SCHEMA_ID, "welch-and-dkw-endpoints"))
    assert (
        SchemaIssue(
            "",
            "additionalProperties",
            _STATED.format("additionalProperties", "/additionalProperties"),
        )
        in issues
    )
    assert ("/schema_id", "const") in {(i.pointer, i.keyword) for i in issues}


def test_schema_issues_carry_no_text_from_the_record() -> None:
    """A refused member's name and value appear in the pointer at most, never in a message."""
    document = json.loads(_case(REPORT_SCHEMA_ID, "inconclusive-scope"))
    document["zz-record-member-zz"] = "zz-record-value-zz"
    document["schema_id"] = "zz-record-id-zz"
    issues = validate(REPORT_SCHEMA_ID, json.dumps(document).encode())
    assert {issue.keyword for issue in issues} == {"additionalProperties", "const"}
    assert all("zz-" not in issue.message for issue in issues)


_UNSAFE = "an integer outside the IEEE 754 safe range"


@pytest.mark.parametrize(
    ("data", "keyword", "message"),
    [
        (b"\xff", "json", "the bytes are not UTF-8"),
        (b"\xed\xa0\x80", "json", "the bytes are not UTF-8"),
        (b"{", "json", "the bytes are not exactly one JSON value"),
        (b"\xef\xbb\xbf{}", "json", "the bytes are not exactly one JSON value"),
        (b"{}{}", "json", "the bytes are not exactly one JSON value"),
        (b'{"a": 1, "a": 2}', "json", "an object member name repeats"),
        (b'{"a": NaN}', "json", "NaN and Infinity are not JSON"),
        (b'{"a": -Infinity}', "json", "NaN and Infinity are not JSON"),
        (b'{"a": "\\ud800"}', "json", "a string holds a lone surrogate"),
        (b'{"\\udc00": 1}', "json", "a string holds a lone surrogate"),
        (b'{"a": 9007199254740992}', "limit", _UNSAFE),
        (b'{"a": -9007199254740992}', "limit", _UNSAFE),
        (b"1" + b"0" * 5000, "limit", _UNSAFE),
        (b'{"a": 1e400}', "limit", "a number outside the binary64 range"),
        (b"[" * 70 + b"]" * 70, "limit", "nesting deeper than 64"),
        (b'{"a":' * 995 + b"1" + b"}" * 995, "limit", "nesting deeper than 64"),
        (b"[" * 100_000, "limit", "nesting too deep to parse"),
    ],
    ids=[
        "not-utf8",
        "encoded-surrogate",
        "truncated",
        "byte-order-mark",
        "two-values",
        "repeated-member",
        "nan",
        "negative-infinity",
        "lone-surrogate-value",
        "lone-surrogate-name",
        "above-safe",
        "below-safe",
        "beyond-conversion",
        "overflow",
        "too-deep",
        "near-parser-depth",
        "beyond-parser-depth",
    ],
)
@pytest.mark.parametrize("schema_id", SCHEMA_IDS)
def test_input_the_schema_cannot_see_is_one_authored_root_issue(
    schema_id: str, data: bytes, keyword: str, message: str
) -> None:
    """Input that is not strict, bounded JSON is one root issue in authored words; nothing raises.

    Parameters
    ----------
    schema_id : str
        The schema selected.
    data : bytes
        The refused input.
    keyword : str
        The expected keyword, ``json`` or ``limit``.
    message : str
        The expected authored message.
    """
    assert validate(schema_id, data) == (SchemaIssue("", keyword, message),)


def test_values_within_the_bounds_reach_schema_validation() -> None:
    """Booleans, null, the safe integer limits and finite numbers raise no json or limit issue."""
    data = b'{"a": true, "b": 9007199254740991, "c": -9007199254740991, "d": 1.5e300, "e": null}'
    issues = validate(ORACLE_SCHEMA_ID, data)
    assert issues
    assert all(issue.keyword not in ("json", "limit") for issue in issues)


@pytest.mark.parametrize(
    ("max_bytes", "max_depth"),
    [(0, 1), (MAX_BYTES + 1, 1), (1, 0), (1, MAX_DEPTH + 1), (True, 1), (1, True)],
    ids=["no-bytes", "more-bytes", "no-depth", "more-depth", "boolean-bytes", "boolean-depth"],
)
def test_the_bounds_may_only_be_tightened(max_bytes: int, max_depth: int) -> None:
    """A boolean bound, or one that is not positive or loosens the default, is a programming error.

    Parameters
    ----------
    max_bytes : int
        The byte bound passed.
    max_depth : int
        The depth bound passed.
    """
    with pytest.raises(ValueError, match="only be tightened"):
        validate(ORACLE_SCHEMA_ID, b"{}", max_bytes=max_bytes, max_depth=max_depth)


def test_an_unknown_schema_id_is_a_programming_error() -> None:
    """Only the two hosted schema ids can be selected."""
    with pytest.raises(ValueError, match="unknown schema id"):
        validate("snn_divergence_harness.plan.v1", b"{}")


def test_a_tightened_depth_applies() -> None:
    """A caller may lower the depth bound."""
    assert validate(REPORT_SCHEMA_ID, b"[[1]]", max_depth=2) == (
        SchemaIssue("", "limit", "nesting deeper than 2"),
    )


def test_an_oversized_record_is_refused_before_parsing() -> None:
    """A record above the byte bound is refused without being parsed."""
    assert validate(ORACLE_SCHEMA_ID, b"{}", max_bytes=1) == (
        SchemaIssue("", "limit", "more than 1 bytes"),
    )


def _copied_root(tmp_path: Path) -> Path:
    """Copy the two pinned schema files into a private repository root.

    Parameters
    ----------
    tmp_path : Path
        The private directory.

    Returns
    -------
    Path
        The copied root.
    """
    root = tmp_path / "root"
    for schema_id in SCHEMA_IDS:
        target = root / schema_relative(schema_id)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / schema_relative(schema_id), target)
    return root


def test_an_exact_copy_of_the_schemas_validates_the_same(tmp_path: Path) -> None:
    """A root holding byte-identical copies admits the same records.

    Parameters
    ----------
    tmp_path : Path
        Holds the copied root.
    """
    root = _copied_root(tmp_path)
    assert validate(ORACLE_SCHEMA_ID, _case(ORACLE_SCHEMA_ID, "paired-endpoint"), root=root) == ()
    assert (
        validate(REPORT_SCHEMA_ID, _case(REPORT_SCHEMA_ID, "inconclusive-scope"), root=root) == ()
    )


@pytest.mark.parametrize("schema_id", SCHEMA_IDS)
def test_a_changed_pinned_schema_is_unavailable(schema_id: str, tmp_path: Path) -> None:
    """A copy of a schema with one changed byte is refused before any record is read.

    Parameters
    ----------
    schema_id : str
        The schema changed and selected.
    tmp_path : Path
        Holds the copied root with the changed schema.
    """
    root = _copied_root(tmp_path)
    (root / schema_relative(schema_id)).write_bytes(
        (ROOT / schema_relative(schema_id)).read_bytes() + b"\n"
    )
    with pytest.raises(SchemaUnavailableError, match="differs from its pinned digest"):
        validate(schema_id, b"{}", root=root)


def test_a_missing_pinned_schema_is_unavailable(tmp_path: Path) -> None:
    """A schema file that cannot be read is unavailable.

    Parameters
    ----------
    tmp_path : Path
        A directory without the file.
    """
    with pytest.raises(SchemaUnavailableError, match="cannot be read"):
        pinned_bytes(tmp_path / "absent.json", SCHEMA_SHA256[ORACLE_SCHEMA_ID])


def _run(arguments: list[str], root: Path | None = None) -> tuple[int, str]:
    """Run the command line and capture its single canonical output line.

    Parameters
    ----------
    arguments : list[str]
        The command-line arguments.
    root : Path | None
        Another repository root, or None for this repository.

    Returns
    -------
    tuple[int, str]
        The exit status and the printed output.
    """
    out = io.StringIO()
    status = main(arguments, stdout=out) if root is None else main(arguments, stdout=out, root=root)
    printed = out.getvalue()
    assert printed.endswith("\n") and printed.count("\n") == 1
    canonical = json.dumps(json.loads(printed), sort_keys=True, separators=(",", ":"))
    assert printed == canonical + "\n"
    return status, printed


@pytest.mark.parametrize(
    ("schema_id", "case_id"),
    [(ORACLE_SCHEMA_ID, "welch-and-dkw-endpoints"), (REPORT_SCHEMA_ID, "inconclusive-scope")],
)
def test_the_command_line_reports_a_valid_record(
    schema_id: str, case_id: str, tmp_path: Path
) -> None:
    """A valid record exits 0 with canonical JSON naming no issue.

    Parameters
    ----------
    schema_id : str
        The schema selected.
    case_id : str
        An admissible case of that schema.
    tmp_path : Path
        Holds the record file.
    """
    record = tmp_path / "record.json"
    record.write_bytes(_case(schema_id, case_id))
    status, output = _run([schema_id, str(record)])
    assert status == EXIT_VALID
    assert json.loads(output) == {"issues": [], "schema_id": schema_id, "valid": True}


def test_the_command_line_reports_an_invalid_record(tmp_path: Path) -> None:
    """An invalid record exits 1 and lists its located issues.

    Parameters
    ----------
    tmp_path : Path
        Holds the record file.
    """
    record = tmp_path / "record.json"
    record.write_bytes(_case(REPORT_SCHEMA_ID, "missing-limitations"))
    status, output = _run([REPORT_SCHEMA_ID, str(record)])
    assert status == EXIT_INVALID
    assert json.loads(output)["issues"] == [
        {"keyword": "required", "message": 'lacks "limitations"', "pointer": ""}
    ]


def test_the_command_line_stops_reading_one_byte_beyond_the_bound(tmp_path: Path) -> None:
    """The command line reads at most one byte beyond the bound and does not wait for the end.

    A writer sends one byte more than the bound through a named pipe and keeps it open; a reader
    that waits for the end of the stream would block until the writer is released.

    Parameters
    ----------
    tmp_path : Path
        Holds the named pipe.
    """
    pipe = tmp_path / "record.json"
    os.mkfifo(pipe)
    release = threading.Event()

    def write_and_hold() -> None:
        """Write one byte beyond the bound, then hold the pipe open until released."""
        with pipe.open("wb") as stream:
            stream.write(b" " * (MAX_BYTES + 1))
            stream.flush()
            release.wait(60)

    writer = threading.Thread(target=write_and_hold)
    writer.start()
    out = io.StringIO()
    statuses: list[int] = []
    reader = threading.Thread(
        target=lambda: statuses.append(main([ORACLE_SCHEMA_ID, str(pipe)], stdout=out))
    )
    reader.start()
    reader.join(30)
    stopped_reading = not reader.is_alive()
    release.set()
    reader.join()
    writer.join()
    assert stopped_reading
    assert statuses == [EXIT_INVALID]
    assert json.loads(out.getvalue())["issues"] == [
        {"keyword": "limit", "message": f"more than {MAX_BYTES} bytes", "pointer": ""}
    ]


def test_the_command_line_refuses_nesting_beyond_the_parser_as_invalid(tmp_path: Path) -> None:
    """Input nested beyond what the parser can follow exits 1 with one limit issue, not a crash.

    Parameters
    ----------
    tmp_path : Path
        Holds the record file.
    """
    record = tmp_path / "record.json"
    record.write_bytes(b"[" * 100_000)
    status, output = _run([ORACLE_SCHEMA_ID, str(record)])
    assert status == EXIT_INVALID
    assert json.loads(output)["issues"] == [
        {"keyword": "limit", "message": "nesting too deep to parse", "pointer": ""}
    ]


@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["-h"],
        [ORACLE_SCHEMA_ID, "record.json", "extra"],
        ["snn_divergence_harness.plan.v1", "record.json"],
        [ORACLE_SCHEMA_ID, "absent.json"],
    ],
    ids=["no-arguments", "no-help", "extra-argument", "unknown-schema", "unreadable-file"],
)
def test_the_command_line_refuses_a_usage_error(arguments: list[str], tmp_path: Path) -> None:
    """Missing or extra arguments, a help request, another schema id or an unreadable file exit 2.

    Parameters
    ----------
    arguments : list[str]
        The arguments, relative to a private directory.
    tmp_path : Path
        The private directory.
    """
    located = [str(tmp_path / a) if a.endswith(".json") else a for a in arguments]
    status, output = _run(located)
    assert status == EXIT_USAGE
    assert json.loads(output)["error"] in {
        "usage: divergence_schema.py SCHEMA_ID FILE",
        "unknown schema id",
        "the record file cannot be read",
    }


def test_the_command_line_reports_an_unavailable_schema(tmp_path: Path) -> None:
    """A changed schema copy exits 3.

    Parameters
    ----------
    tmp_path : Path
        Holds the copied root with the changed schema, and the record.
    """
    root = _copied_root(tmp_path)
    changed = root / schema_relative(REPORT_SCHEMA_ID)
    changed.write_bytes(changed.read_bytes().replace(b"limitations", b"limitationz", 1))
    record = tmp_path / "record.json"
    record.write_bytes(_case(REPORT_SCHEMA_ID, "inconclusive-scope"))
    status, output = _run([REPORT_SCHEMA_ID, str(record)], root=root)
    assert status == EXIT_UNAVAILABLE
    assert "pinned digest" in json.loads(output)["error"]


def test_the_tool_runs_as_a_program(tmp_path: Path) -> None:
    """Run as a program, the tool validates a record file and exits with its status.

    Parameters
    ----------
    tmp_path : Path
        Holds the record file.
    """
    record = tmp_path / "record.json"
    record.write_bytes(_case(ORACLE_SCHEMA_ID, "paired-endpoint"))
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "coverage",
            "run",
            "--branch",
            "--parallel-mode",
            "--source=tools",
            str(ROOT / "tools" / "divergence_schema.py"),
            ORACLE_SCHEMA_ID,
            str(record),
        ],
        cwd=ROOT,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == EXIT_VALID, result.stderr
    assert json.loads(result.stdout)["valid"] is True
