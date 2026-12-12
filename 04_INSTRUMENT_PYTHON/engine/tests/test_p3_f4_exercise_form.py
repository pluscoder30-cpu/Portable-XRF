"""T9 — F4's exercise form, registered (P3, 2026-12-12). ITS RUN RESTS.

F4 (the body-coupling test): a kappa=1 tissue read against a classical
assay — one non-flat element residual kills the transistor. F4 stands
declared UNTESTED by this instrument: no sourced, measured tissue assay
feed stands at the channel's declared intake in this tree.

This test is the witness pattern applied to F4: registered now, in
executable form; while no such feed stands, it skips SPOKEN — the same
form as the Wi-Fi capture's absence. When a sourced measured assay feed
stands at the intake (a JSON of rows at TISSUE_CHANNEL/assay_feed.json,
each row carrying tissue, element, classical_ppm, assay_ppm, source),
the test carries it through the tissue channel at kappa=1 and asserts
every element's residual against the classical assay is flat — the
phi-motion of the assay value, within the channel's standing
tolerances.

No desk-side substitute feed is constructed: a constructed feed would
test the channel against its own construction, which the record's
provenance discipline refuses.

Registered falsifier (R4, in advance): a clean assay whose kappa=1
tissue read leaves a non-flat residual on any element.
"""
import json
import os

import pytest

from engine import biochannel

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSAY_FEED = os.path.join(ROOT, "TISSUE_CHANNEL", "assay_feed.json")
SPOKEN = ("no sourced measured tissue assay feed at the channel's "
          "declared intake (spoken)")


def test_t9_f4_exercise_form():
    if not os.path.exists(ASSAY_FEED):
        pytest.skip(SPOKEN)
    with open(ASSAY_FEED, encoding="utf-8") as fh:
        rows = json.load(fh)
    feed = [biochannel.TissueFeedRow(tissue=r["tissue"],
                                     element=r["element"],
                                     classical_ppm=r["classical_ppm"],
                                     source=r["source"])
            for r in rows]
    rep = biochannel.read_tissue_channel(feed)
    assay = {(r["tissue"], r["element"]): r["assay_ppm"] for r in rows}
    for row in rep.rows:
        expect = biochannel.phi_motion(assay[(row["tissue"], row["element"])])
        residual = abs(row["kappa1_reading_ppm"] - expect)
        assert residual <= 1e-9 * max(1.0, abs(expect)), row["tissue"]
