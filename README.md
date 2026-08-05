# STET — Systemic Threat-Energy Transfer

**Author:** Jimmy W. Moore  
**Status:** Research architecture; unvalidated physical technology  
**Version:** 0.1.0-draft (2026-08-05)

---

## Purpose

STET (Systemic Threat-Energy Transfer) is a conceptual protective-system architecture whose
goal is to intercept, capture, and safely account for the kinetic, thermal, and pressure energy
delivered by external threats before that energy reaches a protected volume.  The system does
**not** discharge energy outward.  It does not exist as a fabricated prototype; no field tests
have been conducted; no certification has been awarded.

**STET is not certified, production-ready, or proven to stop any defined threat.**  
**No outward-discharge state exists in this design.**

---

## Governing Formulas

### STET Energy Law

```
E_T = E_C + E_D + E_H + E_R
E_R ≤ E_safe
```

| Symbol   | Meaning                                          |
|----------|--------------------------------------------------|
| E_T      | Total incoming threat energy (J) — UNVERIFIED–TEST REQUIRED |
| E_C      | Energy captured in sealed cassette (J)           |
| E_D      | Energy dissipated in passive stack (J)           |
| E_H      | Energy converted to heat, distributed (J)        |
| E_R      | Residual energy reaching protected volume (J)    |
| E_safe   | Maximum tolerable residual energy (J) — UNVERIFIED–TEST REQUIRED |

### MCRS Safety Law

```
A_M ≤ V_S          (movement only when verified safe)
E_out = 0          (no commanded outward discharge)
P = 0  ⇒  L = 1   (power loss engages mechanical lock)
```

| Symbol | Meaning                                        |
|--------|------------------------------------------------|
| A_M    | Actual cassette movement (permitted only when verified) |
| V_S    | Safety verification (deterministic gate)       |
| E_out  | Commanded outward-discharge energy             |
| P      | System power state                             |
| L      | Mechanical lock state (1 = locked)             |

---

## Current Evidence Status

All performance values, material grades, dimensions, field strengths, and system-level results
are **UNVERIFIED–TEST REQUIRED**.  No experimental data exist to validate the energy law
quantitatively.  The architecture is based on engineering inference from published literature
in ballistic protection, electromagnetic actuation, and structural composites.  Sources are
listed in `STET_BLUEPRINT.md § J`.

---

## Six-File Structure

```
stet/
├── README.md              # This file
├── STET_BLUEPRINT.md      # Complete system-level engineering blueprint
├── stet.py                # AssemblyPython deterministic research simulator
├── test_stet.py           # ≥15 deterministic unit tests
├── .github/
│   └── workflows/
│       └── ci.yml         # CI pipeline (Python 3.11+)
└── COMMERCIAL.md          # Acquisition notice
```

No license file exists.  No other files or directories are tracked.

---

## AssemblyPython (`stet.py`)

`stet.py` implements a **deterministic research simulator** called *AssemblyPython* for the
STET energy law and the Mechanical Cassette Routing System (MCRS) state machine.

Key properties:

- Standard library only (Python 3.11+)
- `decimal.Decimal` arithmetic throughout
- Immutable typed energy ledger (`EnergyLedger`)
- Energy-conservation validation with explicit uncertainty tolerance
- Residual-energy safety gate (refuses to proceed when `E_R > E_safe`)
- MCRS state machine with five states: `POWER_OFF`, `LOCKED`, `VERIFYING`, `MOVING`, `FAULT_LOCKED`
- No outward-release state
- Power-loss locking (any power-off transition → `POWER_OFF` → lock)
- Deterministic replay via seed-free, side-effect-free functions
- No network, hardware I/O, telemetry, randomness, or actuator drivers

---

## Running the Demonstration

```bash
python stet.py
```

## Running the Tests

```bash
python -m unittest -v
```

All tests must pass with zero failures.

---

## Public Verification Criteria

An independent reviewer can verify this repository by confirming:

1. `python -m unittest -v` exits 0 with ≥ 15 tests passed.
2. Every numeric value in `stet.py` has a corresponding `UNVERIFIED–TEST REQUIRED` annotation
   in `STET_BLUEPRINT.md` or in code comments where it is first introduced.
3. No file in the repository contains the words "force field," "bulletproof," "100% effective,"
   or "deployment-ready."
4. `grep -r "E_out" stet.py` shows `E_out = Decimal("0")` and no path sets it non-zero.
5. The MCRS state machine has no `EJECT`, `LAUNCH`, `FIRE`, or `RELEASE` state.
6. Exactly six files are tracked (`git ls-files | wc -l` returns 6).

---

## Acquisition

STET and all associated intellectual property are available for outright acquisition.  
See [COMMERCIAL.md](COMMERCIAL.md) for terms and contact information.
