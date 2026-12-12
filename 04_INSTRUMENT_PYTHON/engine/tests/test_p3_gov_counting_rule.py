"""T6 — the GOV verdict's counting rule, pinned (P3, 2026-12-12).

The pair of figures in the summaries — 11/11 items, 10/10 REAL —
rests on one mechanism (govbattery.py, main()): the verdict counts
items whose class is exactly "REAL"; an item whose class is
annotated ("REAL (one [MODEL] note spoken)" — LG6) stands in the
list, passing, and is counted in NEITHER column (not REAL, not
SPOKEN).

This pin holds the mechanism at two strengths:
  (a) the rule's statement in the code — the selection in
      govbattery.main() is the exact-class selection, in the
      text-discipline form this suite already uses
      (test_honesty.py's precedent);
  (b) the rule as exercised — the standing fresh GOV report (the
      battery's own sealed run, chain seq 49) carries 11 items:
      10 exactly REAL, the one annotated item passing and
      uncounted, and a verdict string that reads 10/10 REAL.

Registered falsifier (R4, in advance): a verdict that counts an
annotated item in either column.
"""
import json
import os
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ANNOTATED = "REAL (one [MODEL] note spoken)"


def _gov_source():
    with open(os.path.join(ROOT, "sniffer", "govbattery.py"),
              encoding="utf-8") as fh:
        return fh.read()


def _fresh_report():
    with open(os.path.join(ROOT, "QCBATTERY", "gov_report.json"),
              encoding="utf-8") as fh:
        rec = json.load(fh)
    return rec.get("payload", rec)


def test_t6_selection_is_exact_class_in_the_code():
    src = _gov_source()
    # the verdict's REAL column is the exact-class selection
    assert 'it["class"] == "REAL"' in src
    # and the annotated class is an item class the battery issues,
    # standing in the list beside the exactly-REAL items
    assert f'"class": "{ANNOTATED}"' in src


def test_t6_fresh_report_counts_by_the_rule():
    payload = _fresh_report()
    items = payload["items"]
    counts = Counter(it["class"] for it in items)
    assert len(items) == 11
    assert counts["REAL"] == 10
    assert counts[ANNOTATED] == 1
    # the annotated item stands in the list, passing, uncounted
    annotated = [it for it in items if it["class"] == ANNOTATED]
    assert annotated[0]["ok"] is True
    real = [it for it in items if it["class"] == "REAL"]
    spoken = [it for it in items if it["class"] == "SPOKEN"]
    assert len(real) == 10 and len(spoken) == 0
    # the verdict the battery printed counts by the same rule
    assert "10/10 REAL items pass" in payload["verdict"]
    assert "ALL GREEN" in payload["verdict"]
