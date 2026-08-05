"""
stet.py — AssemblyPython
Deterministic research simulator for STET (Systemic Threat-Energy Transfer).

Author : Jimmy W. Moore
Version: 0.1.0-draft (2026-08-05)
Status : Research architecture; unvalidated physical technology.

ALL numeric parameters herein are UNVERIFIED–TEST REQUIRED.
No experimental data back any quantitative claim in this file.

This module is a pure-Python, side-effect-free simulation of the STET
energy law and the Mechanical Cassette Routing System (MCRS) state machine.
It performs no network I/O, no hardware I/O, no telemetry, no randomness,
and no actuator driving.  It is suitable only for research and education.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from enum import Enum, auto
from typing import Final

# ---------------------------------------------------------------------------
# Constants  (all UNVERIFIED–TEST REQUIRED)
# ---------------------------------------------------------------------------

# Default tolerance for energy-conservation checks (joules).
# Represents acceptable numerical rounding in the ledger model.
DEFAULT_TOLERANCE: Final[Decimal] = Decimal("1E-9")

# Default maximum residual energy considered safe.  (UNVERIFIED–TEST REQUIRED)
DEFAULT_E_SAFE: Final[Decimal] = Decimal("0")


# ---------------------------------------------------------------------------
# Energy ledger
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class EnergyLedger:
    """
    Immutable record of a single energy-transfer event.

    STET energy law:
        E_T = E_C + E_D + E_H + E_R
        E_R ≤ E_safe

    All fields are Decimal for deterministic arithmetic.
    """

    E_T: Decimal   # Total incoming threat energy (J) — UNVERIFIED–TEST REQUIRED
    E_C: Decimal   # Energy captured in sealed cassette (J)
    E_D: Decimal   # Energy dissipated in passive stack (J)
    E_H: Decimal   # Energy converted to heat, distributed (J)
    E_R: Decimal   # Residual energy reaching protected volume (J)
    E_out: Decimal = Decimal("0")  # Commanded outward-discharge energy — always 0

    def __post_init__(self) -> None:
        # E_out must always be exactly zero; no outward discharge state exists.
        if self.E_out != Decimal("0"):
            raise ValueError(
                "E_out must be zero. No outward-discharge state is permitted."
            )
        for name, val in (
            ("E_T", self.E_T),
            ("E_C", self.E_C),
            ("E_D", self.E_D),
            ("E_H", self.E_H),
            ("E_R", self.E_R),
        ):
            if not val.is_finite():
                raise ValueError(f"{name} must be a finite Decimal, got {val!r}.")
            if val < Decimal("0"):
                raise ValueError(f"{name} must be ≥ 0, got {val!r}.")

    def rhs_sum(self) -> Decimal:
        """Return E_C + E_D + E_H + E_R."""
        return self.E_C + self.E_D + self.E_H + self.E_R


# ---------------------------------------------------------------------------
# Energy-conservation validator
# ---------------------------------------------------------------------------

class ConservationError(Exception):
    """Raised when the energy ledger violates conservation."""


def validate_conservation(
    ledger: EnergyLedger,
    tolerance: Decimal = DEFAULT_TOLERANCE,
) -> None:
    """
    Assert that |E_T - (E_C + E_D + E_H + E_R)| ≤ tolerance.

    Raises ConservationError on failure.
    """
    delta = abs(ledger.E_T - ledger.rhs_sum())
    if delta > tolerance:
        raise ConservationError(
            f"Energy conservation violated: |E_T - RHS| = {delta} > {tolerance}."
        )


# ---------------------------------------------------------------------------
# Residual-energy safety gate
# ---------------------------------------------------------------------------

class ResidualEnergyUnsafeError(Exception):
    """Raised when E_R exceeds E_safe."""


def validate_residual(
    ledger: EnergyLedger,
    e_safe: Decimal = DEFAULT_E_SAFE,
) -> None:
    """
    Assert that E_R ≤ e_safe.

    Raises ResidualEnergyUnsafeError on failure.
    """
    if ledger.E_R > e_safe:
        raise ResidualEnergyUnsafeError(
            f"Residual energy E_R={ledger.E_R} exceeds E_safe={e_safe}."
        )


# ---------------------------------------------------------------------------
# MCRS state machine
# ---------------------------------------------------------------------------

class MCRSState(Enum):
    """
    States of the Mechanical Cassette Routing System.

    Legal transitions
    -----------------
    POWER_OFF   → LOCKED        (power restored)
    LOCKED      → VERIFYING     (move requested with power on)
    LOCKED      → POWER_OFF     (power lost)
    VERIFYING   → MOVING        (verification passed)
    VERIFYING   → FAULT_LOCKED  (verification failed)
    VERIFYING   → POWER_OFF     (power lost)
    MOVING      → LOCKED        (move completed)
    MOVING      → FAULT_LOCKED  (fault during move)
    MOVING      → POWER_OFF     (power lost — lock engages)
    FAULT_LOCKED → LOCKED       (explicit reset by operator)
    FAULT_LOCKED → POWER_OFF    (power lost)

    There is no EJECT, LAUNCH, FIRE, RELEASE, or outward-discharge state.
    """

    POWER_OFF = auto()
    LOCKED = auto()
    VERIFYING = auto()
    MOVING = auto()
    FAULT_LOCKED = auto()


class MCRSTransitionError(Exception):
    """Raised when an illegal state transition is attempted."""


_MCRS_TRANSITIONS: Final = {
    MCRSState.POWER_OFF: {
        "power_on": MCRSState.LOCKED,
    },
    MCRSState.LOCKED: {
        "request_move": MCRSState.VERIFYING,
        "power_off": MCRSState.POWER_OFF,
    },
    MCRSState.VERIFYING: {
        "verification_pass": MCRSState.MOVING,
        "verification_fail": MCRSState.FAULT_LOCKED,
        "power_off": MCRSState.POWER_OFF,
    },
    MCRSState.MOVING: {
        "move_complete": MCRSState.LOCKED,
        "fault": MCRSState.FAULT_LOCKED,
        "power_off": MCRSState.POWER_OFF,
    },
    MCRSState.FAULT_LOCKED: {
        "operator_reset": MCRSState.LOCKED,
        "power_off": MCRSState.POWER_OFF,
    },
}


@dataclass
class MCRSMachine:
    """
    Deterministic MCRS state machine.

    Power loss always results in the mechanical lock engaging (POWER_OFF).
    The machine never reaches an outward-release state.
    """

    state: MCRSState = MCRSState.POWER_OFF
    _power_on: bool = False

    def send(self, event: str) -> MCRSState:
        """
        Apply *event* to the current state.

        Returns the new state.  Raises MCRSTransitionError for illegal events.
        Power-off events always succeed regardless of current state.
        """
        allowed = _MCRS_TRANSITIONS.get(self.state, {})
        if event == "power_off":
            self._power_on = False
            self.state = MCRSState.POWER_OFF
            return self.state
        if event == "power_on":
            if self.state != MCRSState.POWER_OFF:
                raise MCRSTransitionError(
                    f"Cannot power_on from state {self.state.name}."
                )
            self._power_on = True
            self.state = MCRSState.LOCKED
            return self.state
        if event not in allowed:
            raise MCRSTransitionError(
                f"Event '{event}' is not permitted in state {self.state.name}. "
                f"Allowed: {list(allowed.keys())}."
            )
        # Require power for non-power events
        if not self._power_on and event not in ("power_off",):
            raise MCRSTransitionError(
                f"Event '{event}' requires power, but power is off."
            )
        self.state = allowed[event]
        return self.state


# ---------------------------------------------------------------------------
# High-level workflow helper
# ---------------------------------------------------------------------------

def run_stet_event(
    E_T: Decimal,
    E_C: Decimal,
    E_D: Decimal,
    E_H: Decimal,
    E_R: Decimal,
    e_safe: Decimal = DEFAULT_E_SAFE,
    tolerance: Decimal = DEFAULT_TOLERANCE,
) -> EnergyLedger:
    """
    Validate a single STET energy event and return the ledger.

    Raises ConservationError if energy is not conserved within tolerance.
    Raises ResidualEnergyUnsafeError if E_R > e_safe.
    Raises ValueError for invalid (negative or non-finite) inputs.
    """
    ledger = EnergyLedger(
        E_T=E_T, E_C=E_C, E_D=E_D, E_H=E_H, E_R=E_R
    )
    validate_conservation(ledger, tolerance)
    validate_residual(ledger, e_safe)
    return ledger


# ---------------------------------------------------------------------------
# Command-line demonstration (safe, deterministic, no I/O side-effects)
# ---------------------------------------------------------------------------

def _demo() -> None:
    """Run a deterministic demonstration of AssemblyPython."""
    print("=" * 60)
    print("AssemblyPython — STET Research Simulator")
    print("Status: UNVERIFIED — research architecture only")
    print("=" * 60)

    # --- Energy ledger demo ---
    print("\n[1] Energy-conservation validation")
    E_T = Decimal("1000")
    E_C = Decimal("600")
    E_D = Decimal("300")
    E_H = Decimal("100")
    E_R = Decimal("0")
    try:
        ledger = run_stet_event(E_T, E_C, E_D, E_H, E_R)
        print(f"  E_T={ledger.E_T}  E_C={ledger.E_C}  E_D={ledger.E_D}"
              f"  E_H={ledger.E_H}  E_R={ledger.E_R}  E_out={ledger.E_out}")
        print("  → Conservation: PASS  |  Residual safe: PASS")
    except (ConservationError, ResidualEnergyUnsafeError) as exc:
        print(f"  → FAIL: {exc}")

    print("\n[2] Conservation failure demo")
    try:
        run_stet_event(
            Decimal("1000"), Decimal("500"), Decimal("300"),
            Decimal("100"), Decimal("0"),
        )
    except ConservationError as exc:
        print(f"  → ConservationError (expected): {exc}")

    print("\n[3] Unsafe residual energy demo")
    try:
        run_stet_event(
            Decimal("1000"), Decimal("599"), Decimal("300"),
            Decimal("100"), Decimal("1"),
            e_safe=Decimal("0"),
        )
    except ResidualEnergyUnsafeError as exc:
        print(f"  → ResidualEnergyUnsafeError (expected): {exc}")

    # --- MCRS state machine demo ---
    print("\n[4] MCRS state machine walkthrough")
    m = MCRSMachine()
    events = [
        "power_on",
        "request_move",
        "verification_pass",
        "move_complete",
        "power_off",
    ]
    for ev in events:
        new_state = m.send(ev)
        print(f"  event='{ev}' → state={new_state.name}")

    print("\n[5] Power-loss locking demo")
    m2 = MCRSMachine()
    m2.send("power_on")
    m2.send("request_move")
    m2.send("power_off")
    print(f"  After power_off during VERIFYING → state={m2.state.name}")

    print("\n[6] No outward-discharge state verification")
    try:
        EnergyLedger(
            E_T=Decimal("100"), E_C=Decimal("100"),
            E_D=Decimal("0"), E_H=Decimal("0"),
            E_R=Decimal("0"), E_out=Decimal("50"),
        )
        print("  → ERROR: E_out non-zero was accepted (should not happen)")
    except ValueError as exc:
        print(f"  → ValueError (expected): {exc}")

    print("\n" + "=" * 60)
    print("Demonstration complete.  All values UNVERIFIED–TEST REQUIRED.")
    print("=" * 60)


if __name__ == "__main__":
    _demo()
    sys.exit(0)
