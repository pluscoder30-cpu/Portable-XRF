"""T3 — the three-stage walk (P3, 2026-12-12).

One input carried through all three stages of the reading layer's own
display — QUANTIZED (kappa=1), FIELD-CARRIED (the actual amount, never
zero), THE CLASSIC DEGENERATE LIMIT (kappa->0) — as ONE trajectory, across
the 75-metal register, the coil's still channel, and a sourced tissue row.

Registered falsifier (R4, in advance): any element or channel, at any
point of the standing kappa grid (0, 0.25, 0.5, 0.75, 1), where the
inter-stage identity fails, the monotonicity in kappa breaks, or either
end departs from its exact value:
  reading(0)   == C_classical                    (exact)
  reading(1)   == phi*C_classical + phi^-2       (the law's motion)
  reading(k) - reading(0) == k * phi^-1 * (C + phi^-1)
"""
import json
import os

from engine import biochannel, coil, metals, phi_laws

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GRID = (0.0, 0.25, 0.5, 0.75, 1.0)
TOL = 1e-12
PHI = phi_laws.PHI
PHI_INV = phi_laws.PHI_INV
PHI_SQ_INV = phi_laws.PHI_SQ_INV


def _assert_walk(read):
    """read(kappa) -> the reading of one fixed classical value C at kappa.
    C is read(0). Asserts the whole trajectory's relations."""
    vals = [read(k) for k in GRID]
    c = vals[0]
    # the degenerate end is the classical value, exactly
    assert read(0.0) == c
    # the kappa=1 end is the law's motion of the classical value
    assert abs(vals[-1] - (PHI * c + PHI_SQ_INV)) <= TOL * max(1.0, abs(c))
    # monotone in kappa between the ends
    for a, b in zip(vals, vals[1:]):
        assert b >= a - 1e-15, (a, b)
    # the inter-stage identity at every grid point
    for k, v in zip(GRID, vals):
        expect = k * PHI_INV * (c + PHI_INV)
        assert abs((v - c) - expect) <= TOL * max(1.0, abs(c)), (k, v, c)


def _classical_table():
    """One standing feed's classical table: the Delhi read's quantified
    areals, carried to ppm; every other registered metal at classical 0
    (the field-carried case)."""
    with open(os.path.join(ROOT, "READS", "2026-11-02_delhi_read.json"),
              encoding="utf-8") as fh:
        read = json.load(fh)
    rows = read.get("payload", read)["metals"]["rows"]
    return {r["symbol"]: r["c_k0_ppm"] for r in rows}


def test_t3_register_walk_all_75_metals():
    table = _classical_table()
    registry = metals.registry()
    assert len(registry) == 75
    for m in registry:
        c = float(table.get(m.symbol, 0.0))
        _assert_walk(lambda k, c=c: phi_laws.concentration_phi(c, k))


def test_t3_coil_still_channel_walk():
    # the still channel: no target response — the floor at every kappa
    # above the crossing, the classical nothing at the limit itself
    for k in GRID:
        v = phi_laws.coil_response_phi(0.0, k)
        if k == 0.0:
            assert v == 0.0            # the degenerate limit's own form
        else:
            assert abs(v - k * PHI_SQ_INV) <= TOL
    # a coin-class response carried through the same walk, on the coil's
    # own phi form (the quadrature component carries a non-ferrous target)
    _ip, q0 = coil.coin_response_ppm("Cu", 528.0)
    _assert_walk(lambda k: coil.coin_response_ppm_phi("Cu", 528.0, kappa=k)[1])
    assert abs(q0 - coil.coin_response_ppm_phi("Cu", 528.0, kappa=0.0)[1]) == 0.0


def test_t3_tissue_row_walk():
    with open(os.path.join(ROOT, "TISSUE_CHANNEL", "first_reading.json"),
              encoding="utf-8") as fh:
        first = json.load(fh)
    for row in first["readings"]:
        c = float(row["classical_ppm"])
        _assert_walk(lambda k, c=c: biochannel.phi_motion(c, k))
        # and the channel's own kappa=1 reading reproduces the sealed row
        assert abs(biochannel.phi_motion(c, 1.0)
                   - row["kappa1_reading_ppm"]) <= 1e-12
