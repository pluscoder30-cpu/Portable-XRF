"""T8 — the witness absence, asserted as spoken (P3, 2026-12-12).

RELEASE-COPY SCOPED — this test is this copy's, and says so: in this
release copy the Wi-Fi sniffer capture is absent by design
(SPOKEN_ABSENCES.md, item 1: 60 seconds of raw RF frames from the
operator's own air, deliberately not in the release). The absence
must be SPOKEN, as a property of the battery:

  - the capture stands absent at the path the code itself declares;
  - the three witness tests that need it skip, each with the
    declared string and no other — exercised here by running them;
  - the absence's own test passes (the absence is spoken, not a
    failure), and the spoken-absences document carries the declared
    string and this copy's spoken count form.

On the operator's tree, where the capture stands, the witness tests
run and this test's premise does not hold — the test is the release
copy's guard, at the light strength its design admitted (C ~ 0.66).

Registered falsifier (R4, in advance): a silent skip, a skip under
any other string, or the absence standing unspoken in the document.
"""
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DECLARED = "wifi sniffer capture not present on this machine"
WITNESS_TESTS = [
    "test_witness_channels_are_digit_tokens",
    "test_witness_shape",
    "test_witness_is_deterministic",
]


def test_t8_capture_absent_at_the_declared_path():
    from sniffer import session
    path = session.wifi_witness_expected_path()
    assert not os.path.exists(path), (
        f"the capture stands at {path}; this release-copy test's "
        "premise (its spoken absence) does not hold on this tree")


def test_t8_witness_tests_skip_with_the_declared_string():
    targets = [os.path.join("sniffer", "tests", "test_session.py") + "::" + t
               for t in WITNESS_TESTS]
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-rs", "-q", "--no-header",
         "-p", "no:cacheprovider"] + targets,
        cwd=ROOT, capture_output=True, text=True, timeout=600)
    out = proc.stdout + proc.stderr
    assert "3 skipped" in out
    # every skip carries the declared string, spoken in the summary
    assert out.count(DECLARED) >= 3


def test_t8_absence_is_spoken_in_the_document():
    with open(os.path.join(ROOT, "SPOKEN_ABSENCES.md"),
              encoding="utf-8") as fh:
        # whitespace-normalized: the document speaks the string across
        # a line wrap; the words stand, the wrap is typography
        doc = " ".join(fh.read().split())
    assert DECLARED in doc
    # this copy's spoken count form stands in the document
    assert "244 passed + 3 SKIPPED" in doc
    assert "never silent" in doc
