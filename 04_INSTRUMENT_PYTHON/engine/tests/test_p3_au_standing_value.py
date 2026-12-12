"""T4 — the Au standing value, pinned (P3, 2026-12-12).

Chris's ruling (2026-12-12): Au Lbeta1 stands at 11,443.2 eV — the law's
value. This test pins the ruling so it cannot silently drift:
  (a) the engine table carries 11443.2 exactly;
  (b) the Law-1347 edge-difference check's Au Lb1 deviation stands at
      exactly 0.2 eV — the classical edge arithmetic (L2 13734.0 -
      M4 2291.0 = 11443.0) standing against the law's value — pinned,
      not merely under the suite's < 1.0 assertion
      (test_lines.py::test_law_1347_every_line), which would pass at
      the old value too;
  (c) the F1 record seals at the table's value: the fresh deposit
      record's Au line reads 11443.2.

Registered falsifier (R4, in advance): the table at any value other
than 11443.2, or the deviation at any value other than 0.2 eV.
"""
import json
import os

from engine import lines

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LAW_VALUE_EV = 11443.2


def test_t4_table_carries_the_laws_value_exactly():
    ln = lines.line(79, "Lb1")
    assert ln.energy == LAW_VALUE_EV
    assert (ln.initial, ln.final) == ("L2", "M4")


def test_t4_law1347_deviation_pinned_at_0p2_ev():
    ln = lines.line(79, "Lb1")
    edge = lines.edge_difference_energy(79, ln.initial, ln.final)
    assert edge == 11443.0                      # L2 - M4, the classical sum
    deviation = abs(edge - ln.energy)
    assert abs(deviation - 0.2) < 1e-9          # pinned at exactly 0.2 eV
    res = lines.validate_edge_difference()
    assert res["max_abs_ev"] < 1.0              # the standing assertion holds


def test_t4_f1_record_seals_at_the_table_value():
    with open(os.path.join(ROOT, "PROOF", "proof_f1_deposit.json"),
              encoding="utf-8") as fh:
        rec = json.load(fh)
    payload = rec.get("payload", rec)
    census = payload.get("fleet_census") or payload.get("census") or {}
    au_ev = census.get("au_line_ev")
    if au_ev is None:
        # locate the census block wherever the runner's record carries it
        stack = [payload]
        while stack and au_ev is None:
            node = stack.pop()
            if isinstance(node, dict):
                if "au_line_ev" in node:
                    au_ev = node["au_line_ev"]
                stack.extend(node.values())
            elif isinstance(node, list):
                stack.extend(node)
    assert au_ev == LAW_VALUE_EV
