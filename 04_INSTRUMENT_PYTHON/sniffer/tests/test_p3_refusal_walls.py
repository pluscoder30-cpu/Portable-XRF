"""T5 — the refusal walls, adversarially, on the session side (P3, 2026-12-12).

Three legs at the standing entry points. The design named in advance
that leg (b)'s wall might stand at the inversion's output discipline
rather than the reading step; the building run found the walls' true
locations, and the test is registered against them, as designed:

  (a) the empty feed — the session refuses to measure: the air block
      speaks the absence ("offline_no_cache"), no spectrum is built,
      no element is quantified. What stands is the field register
      reading the floor — the field, not a measurement of nothing.
  (b) the negative concentration — the wall stands at the inversion:
      its output discipline emits no negative areal on the standing
      feeds, so the register on the session path never receives one.
      (Measured at the register door itself: a negative areal
      presented directly is carried as a field row — the wall is not
      at that door, and this test does not pretend it is.)
  (c) drops spoken under adversarial load — a metal set carrying
      unregistered symbols presented to the register: every drop must
      be spoken. THIS LEG'S FALSIFIER FIRES on the current code: the
      register drops unregistered symbols silently (measured
      2026-12-12). The failure stands in the open until its repair
      phase; it is not smoothed here.

Registered falsifier (R4, in advance): any adversarial input that
produces a reading instead of a refusal, or a drop that passes
unspoken.
"""
import json
import os
import tempfile

from sniffer import session

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def test_t5a_empty_feed_issues_no_reading():
    rep = session.full_session(
        40.7, -74.0, fetcher=lambda *a: {}, cache_only=True,
        cache_dir=tempfile.mkdtemp())
    assert rep["air"]["status"] == "offline_no_cache"   # the absence spoken
    assert rep["spectrum"] is None                      # nothing built
    assert rep["xrf_report"] is None                    # no measurement
    assert rep["metals"]["n_quantified"] == 0           # nothing quantified


def test_t5b_the_wall_stands_at_the_inversion():
    # the standing example feed through the certified chain: the
    # inversion's emitted areals are never negative
    from sniffer.sniffer import sniff
    from sniffer.spectrum import Spectrum
    with open(os.path.join(ROOT, "sniffer", "examples",
                           "crustal_dust_spectrum.json"),
              encoding="utf-8") as fh:
        spec_doc = json.load(fh)
    spectrum = Spectrum(
        energy_ev=spec_doc["energy_ev"], counts=spec_doc["counts"],
        live_time_s=spec_doc["live_time_s"],
        real_time_s=spec_doc.get("real_time_s"),
        current_ua=spec_doc.get("current_ua"),
        flow_lpm=spec_doc.get("flow_lpm"),
        duration_min=spec_doc.get("duration_min"),
        filter_area_cm2=spec_doc.get("filter_area_cm2"),
        provenance=spec_doc.get("provenance", "instrument"),
        metadata=spec_doc.get("metadata") or {})
    report = sniff(spectrum, detector_preset="SDD_25",
                   calibration_id=None, air_path_cm=2.0,
                   provenance="instrument")
    areals = {e["element"]: e["areal_ug_cm2"]
              for e in report.as_dict()["elements"]}
    assert areals and all(v >= 0.0 for v in areals.values())
    # and the register fed from that output carries no negative row
    reg = session.metals_register(areals, 1.0)
    assert all(r["c_k0_ppm"] >= 0.0 for r in reg["rows"])


def test_t5c_drops_under_adversarial_load_are_spoken():
    reg = session.metals_register(
        {"Fe": 1.0, "Xx": 5.0, "O": 3.0, "Uuo": 1.0}, 1.0)
    spoken = {d["symbol"] for d in reg["drop_record"]}
    assert {"Xx", "O", "Uuo"} <= spoken, (
        "unregistered symbols dropped unspoken: "
        f"drop_record carries {sorted(spoken)}")
