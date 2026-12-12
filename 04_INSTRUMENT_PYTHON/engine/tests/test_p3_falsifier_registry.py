"""T1 — falsifier-registry completeness (P3, 2026-12-12).

Rule R4: falsifiers registered with the feature, never after a result;
a test that cannot fail is not a test. For each registered falsifier
F1-F6 this test asserts: a standing statement stands in the record, AND
a named exercising artifact or test stands — or a spoken untested
declaration stands in its place, in the record's own form.

  F1 exercised        PROOF/run_f1_deposit.py + its sealed record
  F2 exercised        T2 (test_p3_f2_standing_reads.py) + the floor tests
  F3 exercised        PROOF/run_f3_transfer.py + its sealed record
  F4 declared untested  the research note speaks it; its exercise form
                      is T9 (test_p3_f4_exercise_form.py)
  F5 exercised-by-record  paper 4 names the stored channels and their
                      nulls (E. coli z = -70.9; GSE50639, p ~ 1.0)
  F6 exercised        test_biochannel.py (the staircase fires on a bad
                      rung) + the proven settling record (seq 45-47)

Registered falsifier (R4, in advance): a registered falsifier with no
statement, no exercising artifact, and no spoken untested declaration.
"""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REPO = os.path.abspath(os.path.join(ROOT, ".."))


def _text(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as fh:
        return fh.read()


def _exists(*parts):
    return os.path.exists(os.path.join(*parts))


PAPER1 = (REPO, "01_PAPERS", "paper_1_elemental_concentration_law.md")
PAPER3 = (REPO, "01_PAPERS", "paper_3_biometallic_collection_system_v2.md")
PAPER4 = (REPO, "01_PAPERS", "paper_4_tissue_coupling_law.md")
NOTE = (ROOT, "RESEARCH", "2026-11-02_floor_origin_research.md")


def test_t1_f1_statement_and_exercise():
    assert "F1 — the deposit channel" in _text(*PAPER1)
    assert _exists(ROOT, "PROOF", "run_f1_deposit.py")
    assert _exists(ROOT, "PROOF", "proof_f1_deposit.json")


def test_t1_f2_statement_and_exercise():
    assert "F2 — the floor is structural" in _text(*PAPER1)
    assert _exists(ROOT, "engine", "tests", "test_p3_f2_standing_reads.py")
    assert _exists(ROOT, "engine", "tests", "test_floor_register.py")


def test_t1_f3_statement_and_exercise():
    assert "F3" in _text(*PAPER3)
    assert _exists(ROOT, "PROOF", "run_f3_transfer.py")
    assert _exists(ROOT, "PROOF", "proof_f3_transfer.json")


def test_t1_f4_statement_and_spoken_untested_declaration():
    note = _text(*NOTE)
    assert "F4 (body-coupling test)" in note
    assert "UNTESTED by this instrument" in note     # the spoken declaration
    # its exercise form stands registered (T9, spoken-skipping)
    assert _exists(ROOT, "engine", "tests", "test_p3_f4_exercise_form.py")


def test_t1_f5_statement_and_exercised_by_record_naming():
    paper4 = _text(*PAPER4)
    assert "F5" in paper4
    # the exercise is named in the record: the stored channels + nulls
    assert "E. coli" in paper4 and "GSE50639" in paper4


def test_t1_f6_statement_and_exercise():
    assert "F6" in _text(*PAPER3)
    assert _exists(ROOT, "engine", "tests", "test_biochannel.py")
    assert _exists(ROOT, "PROOF", "proof_proven_settling.json")
