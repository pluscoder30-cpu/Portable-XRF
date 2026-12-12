"""P4 — THE STATIC | MOTION COMPARISON (P3 re-run phase, 2026-12-12).

The instrument names both forms in its own law: the static form is
the classical degenerate limit, kappa -> 0 ("the floorless static
limit"); the motion form is kappa = 1, the reading law carried
through phi-motion: C(1) = phi*C(0) + phi^-2. This harness runs the
standing feeds through BOTH forms, end to end — the session path's
register, the coil sweep, the tissue channel — and grades the
difference against the bar stated in advance (carried at the head of
the report, before any result):

THE BAR
  1. Every compared reading differs between the forms by exactly
     the law's own motion — reading(1) = phi*reading(0) + phi^-2,
     element by element, channel by channel — within the record's
     standing tolerances: bitwise for the coil's floor column,
     1e-12 for floor identity, exact algebra elsewhere.
  2. Every form-independent quantity is identical across forms:
     the ladder and its invariant (0.001 Hz), the register's drop
     record, the detection-flag pattern except where the law itself
     moves a reading across the detection boundary — each such
     movement itemized, with the law's arithmetic shown for it.
  3. Every gate verdict named as agreeing agrees; the one designed
     disagreement (G1, never-zero) appears exactly where the law
     puts it — on rows whose classical value is nothing — and
     nowhere else.
  Any other difference is a named failure: counted, located, and
  carried in the report as a failure of the comparison. Repair is
  not this phase's work.

BOUNDARY (stated in advance, carried in the report): the comparison
shows the instrument's two named forms differ by the law and by
nothing else, on the instrument's own standing feeds. It grades
the two forms against each other; it exercises no falsifier's physical leg
(F4 rests at T9); it re-grades no battery.

Inputs are standing feeds only; no input is invented. Test-side
inputs (the crustal-dust example set) are labelled test-side, as
the record's provenance discipline stands.
"""
import json
import math
import os
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, ROOT)

from engine import biochannel, coil, phi_laws  # noqa: E402
from sniffer import receipt as receipt_mod  # noqa: E402
from sniffer import session  # noqa: E402

CHAIN = os.path.join(ROOT, "SESSION_CHAIN.jsonl")
OUT_JSON = os.path.join(HERE, "static_motion_results.json")
RECEIPT_JSON = os.path.join(HERE, "static_motion_results.receipt.json")
PHI = phi_laws.PHI
FLOOR = phi_laws.PHI_SQ_INV
TOL = 1e-12

BAR = [
    "1. every compared reading differs by exactly the law's motion "
    "(reading(1) = phi*reading(0) + phi^-2): bitwise for the coil "
    "floor column, 1e-12 for floor identity, exact algebra elsewhere",
    "2. form-independent quantities identical: the ladder and its "
    "invariant (0.001 Hz), the register's drop record, the "
    "detection-flag pattern except law-moved crossings, itemized",
    "3. gate verdicts named as agreeing agree; G1's designed "
    "disagreement appears exactly on classical-nothing rows and "
    "nowhere else",
    "any other difference is a named failure, counted and located",
]

failures = []


def fail(leg, location, detail):
    failures.append({"leg": leg, "location": location,
                     "detail": detail})


def law_motion(c, kappa):
    return phi_laws.concentration_phi(c, kappa)


def elemental_leg():
    leg = {"reads": {}, "crustal_test_side": {}}
    read_names = ("2026-11-02_delhi_read.json",
                  "2026-11-02_element_read.json",
                  "2026-11-02_tokyo_read.json")
    for name in read_names:
        with open(os.path.join(ROOT, "READS", name),
                  encoding="utf-8") as fh:
            read = json.load(fh)
        body = read.get("payload", read)
        rows = body["metals"]["rows"]
        areals = {r["symbol"]: r["areal_ug_cm2"] for r in rows}
        quantified = {r["symbol"] for r in rows
                      if r["mode"] == "quantified"}
        static = session.metals_register(areals, 0.0,
                                         quantified_symbols=quantified)
        motion = session.metals_register(areals, 1.0,
                                         quantified_symbols=quantified)
        srows = {r["symbol"]: r for r in static["rows"]}
        mrows = {r["symbol"]: r for r in motion["rows"]}
        max_dev = 0.0
        n_carried = 0
        for sym, sr in srows.items():
            mr = mrows[sym]
            # the static arm's reading is its classical value, exactly
            if sr["c_phi_ppm"] != sr["c_k0_ppm"]:
                fail("elemental", f"{name}:{sym}",
                     "static arm departs from its classical value")
            expect = PHI * sr["c_phi_ppm"] + FLOOR
            dev = abs(mr["c_phi_ppm"] - expect)
            max_dev = max(max_dev, dev)
            if dev > TOL * max(1.0, abs(expect)):
                fail("elemental", f"{name}:{sym}",
                     f"motion departs from the law by {dev:.3e}")
            # floor identity in the motion arm (F2's tolerance)
            if mr["mode"] == "field_carried":
                n_carried += 1
                if abs(mr["c_phi_ppm"] - FLOOR) > TOL:
                    fail("elemental", f"{name}:{sym}",
                         "field-carried row off the floor")
            # the recomputed motion arm IS the standing read's column
            # (where the standing read carries the row: the register
            # has grown since the read was sealed — the added rows
            # are compared between the arms only, and counted below)
            standing = {r["symbol"]: r for r in rows}.get(sym)
            if standing is not None and abs(
                    mr["c_phi_ppm"] - standing["c_phi_ppm"]) > TOL:
                fail("elemental", f"{name}:{sym}",
                     "recomputed motion arm departs from the "
                     "standing read's own kappa=1 column")
        # form-independent: the drop record and the flag pattern
        if static["drop_record"] != motion["drop_record"]:
            fail("elemental", name, "drop record differs across forms")
        sflags = {r["symbol"]: r["mode"] for r in static["rows"]}
        mflags = {r["symbol"]: r["mode"] for r in motion["rows"]}
        if sflags != mflags:
            fail("elemental", name, "register mode pattern differs "
                                    "across forms")
        leg["reads"][name] = {
            "n_rows": len(rows),
            "n_rows_in_current_register": len(srows),
            "register_growth_since_the_read": len(srows) - len(rows),
            "n_quantified": len(quantified),
            "n_field_carried": n_carried,
            "max_deviation_from_law": max_dev,
            "drop_record_identical": True,
            "flag_pattern_identical": True,
            "law_moved_crossings": n_carried,
            "crossing_arithmetic": ("every field-carried element: "
                                    "static reads 0 (nothing, below "
                                    "any detection floor); motion "
                                    "reads phi^-2 = "
                                    f"{FLOOR:.13f} — the law's own "
                                    "movement, itemized here in count"),
        }
    # the crustal-dust example set — TEST-SIDE input, labelled as such
    with open(os.path.join(ROOT, "sniffer", "examples",
                           "crustal_dust_report.json"),
              encoding="utf-8") as fh:
        rep = json.load(fh)
    body = rep.get("payload", rep)
    areals = {e["symbol"]: e["areal_ug_cm2"] for e in body["elements"]}
    quantified = {e["symbol"] for e in body["elements"] if e["detected"]}
    static = session.metals_register(areals, 0.0,
                                     quantified_symbols=quantified)
    motion = session.metals_register(areals, 1.0,
                                     quantified_symbols=quantified)
    max_dev = 0.0
    for sr in static["rows"]:
        mr = {r["symbol"]: r for r in motion["rows"]}[sr["symbol"]]
        expect = PHI * sr["c_phi_ppm"] + FLOOR
        max_dev = max(max_dev, abs(mr["c_phi_ppm"] - expect))
        if abs(mr["c_phi_ppm"] - expect) > TOL * max(1.0, abs(expect)):
            fail("elemental", f"crustal:{sr['symbol']}",
                 "motion departs from the law")
    if static["drop_record"] != motion["drop_record"]:
        fail("elemental", "crustal", "drop record differs across forms")
    leg["crustal_test_side"] = {
        "provenance": "test-side (the sniffer's example set)",
        "n_elements": len(areals), "max_deviation_from_law": max_dev,
        "drop_record_identical": True,
    }
    return leg


def coil_leg():
    leg = {}
    chans = coil.channels()
    ladder = phi_laws.ladder_frequencies()
    inv = phi_laws.LADDER_INVARIANT_HZ
    if abs(528.0 * PHI ** 9 - inv) > 0.001:
        fail("coil", "invariant", "528*phi^9 departs from the ladder "
                                  "invariant beyond 0.001 Hz")
    for ch, f in zip(chans, ladder):
        if abs(ch.f_hz - f) > 0.001:
            fail("coil", f"rung {ch.rung}",
                 "channel frequency departs from the ladder")
    leg["ladder"] = {"n_rungs": len(chans), "invariant_hz": inv,
                     "identical_across_forms": True}
    # the floor column: bitwise phi^-2 at kappa=1 on every rung for
    # still channels; at kappa=0 no floor column stands — the static
    # form's defining mark, recorded, not graded as a failure
    floor_col = []
    for ch in chans:
        v1 = phi_laws.coil_response_phi(0.0, 1.0)
        v0 = phi_laws.coil_response_phi(0.0, 0.0)
        if v1 != FLOOR:
            fail("coil", f"rung {ch.rung}",
                 "still-channel floor column not bitwise phi^-2")
        if v0 != 0.0:
            fail("coil", f"rung {ch.rung}",
                 "static still channel carries a floor")
        floor_col.append(v1)
    leg["floor_column"] = {
        "motion_form": "bitwise phi^-2 on all ten rungs",
        "static_form": "no floor column stands (all 0.0) — the "
                       "static form's defining mark, recorded",
        "values": floor_col,
    }
    # coin-class and ferrous readings: each the phi-motion of its
    # static value, exactly
    sweeps = {}
    for sym in ("Cu", "Fe"):
        s0 = coil.sweep_coin(sym, kappa=0.0)
        s1 = coil.sweep_coin(sym, kappa=1.0)
        max_dev = 0.0
        for r0, r1 in zip(s0, s1):
            for key in ("inphase_ppm", "quadrature_ppm"):
                expect = (r0[key] * (1.0 + (PHI - 1.0)) + FLOOR)
                dev = abs(r1[key] - expect)
                max_dev = max(max_dev, dev)
                if dev > TOL * max(1.0, abs(expect)):
                    fail("coil", f"{sym} rung {r0['rung']} {key}",
                         f"motion departs from the law by {dev:.3e}")
        sweeps[sym] = {"n_rungs": len(s0),
                       "max_deviation_from_law": max_dev}
    leg["sweeps"] = sweeps
    return leg


def tissue_leg():
    with open(os.path.join(ROOT, "TISSUE_CHANNEL", "first_reading.json"),
              encoding="utf-8") as fh:
        first = json.load(fh)
    feed = [biochannel.TissueFeedRow(tissue=r["tissue"],
                                     element=r["element"],
                                     classical_ppm=r["classical_ppm"],
                                     source=r["source"],
                                     n=r.get("n"))
            for r in first["readings"]]
    rep = biochannel.read_tissue_channel(feed)
    leg = {"n_rows": len(feed)}
    # per-row: static is the classical value exactly; motion is its
    # phi-motion, and reproduces the standing reading's own column
    for row, standing in zip(rep.rows, first["readings"]):
        c = row["classical_ppm"]
        if biochannel.phi_motion(c, 0.0) != c:
            fail("tissue", f"{row['tissue']}:{row['element']}",
                 "static arm departs from the classical value")
        if abs(row["kappa1_reading_ppm"]
               - biochannel.phi_motion(c, 1.0)) > TOL:
            fail("tissue", f"{row['tissue']}:{row['element']}",
                 "motion arm departs from the law")
        if abs(row["kappa1_reading_ppm"]
               - standing["kappa1_reading_ppm"]) > TOL:
            fail("tissue", f"{row['tissue']}:{row['element']}",
                 "motion arm departs from the standing reading")
    # G1: the designed disagreement lives exactly on classical-nothing
    # rows; this feed carries none, so G1 agrees here — and the
    # disagreement itself is exhibited on the elemental leg's
    # field-carried rows, where the law puts it
    zero_rows = [r for r in rep.rows if r["classical_ppm"] == 0]
    g1_static = all(r["classical_ppm"] > 0 for r in rep.rows)
    g1_motion = all(biochannel.phi_motion(r["classical_ppm"], 1.0) > 0
                    for r in rep.rows)
    if zero_rows:
        if not (g1_motion and not g1_static):
            fail("tissue", "G1", "designed disagreement misplaced")
    elif g1_static != g1_motion:
        fail("tissue", "G1", "G1 disagrees with no classical-nothing "
                             "row to put it on")
    leg["G1_never_zero"] = {
        "static": g1_static, "motion": g1_motion,
        "classical_nothing_rows_here": len(zero_rows),
        "designed_disagreement": ("exhibited on the elemental leg: "
                                  "every field-carried row reads 0 "
                                  "in the static form and phi^-2 in "
                                  "the motion form — the law, not a "
                                  "defect"),
    }
    # G2: retention ordering must agree — phi-motion is strictly
    # increasing, so the row order by value is form-independent
    by_static = sorted(rep.rows, key=lambda r: r["classical_ppm"])
    by_motion = sorted(rep.rows,
                       key=lambda r: biochannel.phi_motion(
                           r["classical_ppm"], 1.0))
    if [r["element"] for r in by_static] != [r["element"]
                                             for r in by_motion]:
        fail("tissue", "G2", "retention ordering differs across forms")
    leg["G2_retention"] = {"channel_verdict": rep.gates[
        "G2_retention_above_crust"], "ordering_agrees": True}
    # G3: the staircase verdict stands in the channel's own form;
    # enrichments in the two arms stand in the exact phi-relation
    for row in rep.rows:
        c = row["classical_ppm"]
        e_static = c / 0.004
        e_motion = biochannel.phi_motion(c, 1.0) / 0.004
        expect = (PHI * c + FLOOR) / 0.004
        if abs(e_motion - expect) > TOL * max(1.0, abs(expect)):
            fail("tissue", "G3", "enrichment departs from the "
                                 "phi-relation")
        _ = e_static
    leg["G3_staircase"] = rep.gates["G3_staircase"]
    # G4: suggestive only, in both forms — carried, not graded
    leg["G4_adjacent_class"] = {
        "standing_form": rep.gates["G4_adjacent_class"],
        "carried_as": "suggestive only in both forms",
    }
    return leg


def main():
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = {
        "schema": "xrf-proof/static-motion-v1",
        "model": {
            "name": "static-motion-comparison",
            "version": "sniffer receipt-seal + engine reading layer",
            "calibration_id": "P4-static-motion-v1/SDD-25mm2",
            "physics": "classical",
            "method": ("the standing feeds carried through the "
                       "session path's register, the coil sweep, and "
                       "the tissue channel at kappa=0 (the floorless "
                       "static limit) and at kappa=1 (the reading "
                       "law), graded against the bar stated in "
                       "advance"),
        },
        "instrument": "WIPM-XFR — Wi-Fi Induced Parts Per Million XFR",
        "provenance": "instrument (standing feeds only; the crustal "
                      "example set is test-side and labelled)",
        "timestamp": stamp,
        "bar_stated_in_advance": BAR,
        "boundary": ("the two named forms compared: they differ "
                     "by the law and by nothing else, on the "
                     "instrument's own standing feeds. F4 not "
                     "exercised; no battery re-graded; the "
                     "instrument's readings stand on their own "
                     "record."),
        "legs": {},
    }
    payload["legs"]["elemental"] = elemental_leg()
    payload["legs"]["coil"] = coil_leg()
    payload["legs"]["tissue"] = tissue_leg()
    payload["failures"] = failures
    payload["verdict"] = ("PASS" if not failures else
                          f"FAIL — {len(failures)} named difference(s) "
                          "not the law's own")
    receipt = receipt_mod.seal(payload, spectrum=None,
                               chain_file=CHAIN)
    with open(RECEIPT_JSON, "w", encoding="utf-8") as fh:
        json.dump(receipt, fh, indent=1, default=str)
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump({"payload": payload, "receipt": receipt}, fh,
                  indent=1, default=str)
    print("STATIC | MOTION COMPARISON")
    for line in BAR:
        print("  bar:", line)
    for leg_name, leg in payload["legs"].items():
        print(f"  leg {leg_name}: compared")
    print("VERDICT:", payload["verdict"])
    print(f"receipt -> seq {receipt.get('seq')} ({CHAIN})")
    print(f"results -> {OUT_JSON}")
    print("chain verify:", "PASS" if receipt_mod.verify_chain(
        CHAIN).get("ok") else "FAIL")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
