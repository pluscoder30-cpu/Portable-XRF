"""T2 — F2 exercised across the standing reads (P3, 2026-12-12).

F2 — the floor is structural: every floor-carried value in any
environment read equals phi^-2. The standing sealed reads are the test
corpus; the test reads the bodies, it does not remake them:
  - the three READS of 2026-11-02 (Delhi, the element read, Tokyo):
    every field-carried register row reads phi^-2;
  - the tissue channel's first reading: every row's kappa=1 reading
    carries the floor term exactly — reading - phi*classical == phi^-2.

Tolerance is F2's own: 1e-12.

Registered falsifier (R4, in advance): any sealed read whose
floor-carried value deviates from phi^-2 by more than 1e-12.

Named scope note: the crustal-dust example set's standing artifacts are
inversion reports (areal rows); they carry no register-form floor rows,
so the floor identity is exercised on them through the READS of the
same session form. The set itself is T3's and the comparison's input.
"""
import json
import os

from engine import phi_laws

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PHI = phi_laws.PHI
FLOOR = phi_laws.PHI_SQ_INV
TOL = 1e-12

READS = ("2026-11-02_delhi_read.json", "2026-11-02_element_read.json",
         "2026-11-02_tokyo_read.json")


def test_t2_every_field_carried_row_in_the_reads_reads_the_floor():
    total = 0
    for name in READS:
        with open(os.path.join(ROOT, "READS", name), encoding="utf-8") as fh:
            read = json.load(fh)
        rows = read.get("payload", read)["metals"]["rows"]
        carried = [r for r in rows if r["mode"] == "field_carried"]
        assert carried, f"{name}: no field-carried rows — corpus missing"
        for r in carried:
            assert abs(r["c_phi_ppm"] - FLOOR) <= TOL, (name, r["symbol"],
                                                        r["c_phi_ppm"])
        total += len(carried)
    assert total > 100        # the corpus is the whole sealed history


def test_t2_tissue_first_reading_carries_the_floor_term_exactly():
    with open(os.path.join(ROOT, "TISSUE_CHANNEL", "first_reading.json"),
              encoding="utf-8") as fh:
        first = json.load(fh)
    assert first["readings"], "the first reading carries no rows"
    for row in first["readings"]:
        term = row["kappa1_reading_ppm"] - PHI * row["classical_ppm"]
        assert abs(term - FLOOR) <= TOL, (row["tissue"], term)
