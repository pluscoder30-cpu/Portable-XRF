"""T7 — the [RUN] regression guard (P3, 2026-12-12).

Over the instrument's living files (the Class V living surface of the
2026-12-12 review, minus sealed artifacts, minus the P2 doctrine
surface): the old mark does not characterize the instrument in its own
voice, and the [RUN] definition stands in the legends.

Out of scope by construction, named here: the laws document's
quotation block and the LICENSE (the P2 doctrine surface — living
doctrine text that lands on approval, not by re-run); the sealed
artifacts (their seals are their standing; the new reports are
generated under the corrected code); Class P (the test side's
provenance labelling and the negations — the discipline working).

Registered falsifier (R4, in advance): the old mark standing in any
listed living file.
"""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REPO = os.path.abspath(os.path.join(ROOT, ".."))

# living files where the old mark stood as the instrument's own status
LIVING = [
    (REPO, "01_PAPERS", "paper_1_elemental_concentration_law.md"),
    (REPO, "01_PAPERS", "paper_2_ladder_coil.md"),
    (REPO, "01_PAPERS", "paper_3_biometallic_collection_system_v2.md"),
    (REPO, "01_PAPERS", "paper_4_tissue_coupling_law.md"),
    (REPO, "01_PAPERS", "paper_5_provenance_discipline.md"),
    (REPO, "01_PAPERS", "paper_7_the_precipice.md"),
    (REPO, "01_PAPERS", "GOLD_RESEARCH_MAP.md"),
    (REPO, "02_DOCUMENTS", "ARCHITECTURE.md"),
    (ROOT, "PROOF", "05_THE_VESSEL_PROOF.md"),
    (ROOT, "PROOF", "07_THE_F3_TRANSFER_PROOF.md"),
    (ROOT, "engine", "phi_laws.py"),
    (ROOT, "PROOF", "kappa_sweep.py"),
    (ROOT, "RESEARCH", "2026-11-02_floor_origin_research.md"),
    (ROOT, "tools", "make_xrf_license.py"),
]

# the legends: the [RUN] definition stands in these
LEGENDS = [
    (REPO, "01_PAPERS", "paper_1_elemental_concentration_law.md"),
    (REPO, "01_PAPERS", "paper_3_biometallic_collection_system_v2.md"),
    (REPO, "01_PAPERS", "paper_4_tissue_coupling_law.md"),
    (REPO, "01_PAPERS", "paper_5_provenance_discipline.md"),
    (REPO, "01_PAPERS", "paper_7_the_precipice.md"),
    (REPO, "02_DOCUMENTS", "ARCHITECTURE.md"),
]


def _text(parts):
    with open(os.path.join(*parts), encoding="utf-8") as fh:
        return fh.read()


def test_t7_old_mark_stands_in_no_living_file():
    for parts in LIVING:
        assert "[SIMULATED]" not in _text(parts), "/".join(parts[-2:])


def test_t7_run_definition_stands_in_the_legends():
    for parts in LEGENDS:
        assert "[RUN]" in _text(parts), "/".join(parts[-2:])
