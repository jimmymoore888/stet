"""
test_stet.py — Deterministic unit tests for AssemblyPython (stet.py).

Author : Jimmy W. Moore
Version: 0.1.0-draft (2026-08-05)

Run with:  python -m unittest -v

All tests are deterministic and require no network, hardware, or external
dependencies.  Every test covers exactly the scenario documented in the
problem statement.
"""

import unittest
from decimal import Decimal

from stet import (
    ConservationError,
    EnergyLedger,
    MCRSMachine,
    MCRSState,
    MCRSTransitionError,
    ResidualEnergyUnsafeError,
    run_stet_event,
    validate_conservation,
    validate_residual,
    DEFAULT_TOLERANCE,
    DEFAULT_E_SAFE,
)


class TestExactConservation(unittest.TestCase):
    """T01 — Exact energy conservation is accepted."""

    def test_exact_conservation(self) -> None:
        ledger = run_stet_event(
            E_T=Decimal("1000"),
            E_C=Decimal("600"),
            E_D=Decimal("300"),
            E_H=Decimal("100"),
            E_R=Decimal("0"),
        )
        self.assertEqual(ledger.E_T, Decimal("1000"))
        self.assertEqual(ledger.rhs_sum(), Decimal("1000"))


class TestConservationTolerance(unittest.TestCase):
    """T02 — A small imbalance within tolerance is accepted."""

    def test_within_tolerance(self) -> None:
        tolerance = Decimal("1E-6")
        ledger = EnergyLedger(
            E_T=Decimal("1000"),
            E_C=Decimal("600"),
            E_D=Decimal("300"),
            E_H=Decimal("100"),
            E_R=Decimal("1E-9"),   # tiny positive residual within tolerance
        )
        # Should not raise
        validate_conservation(ledger, tolerance)


class TestConservationFailure(unittest.TestCase):
    """T03 — An imbalance exceeding tolerance raises ConservationError."""

    def test_conservation_failure(self) -> None:
        with self.assertRaises(ConservationError):
            run_stet_event(
                E_T=Decimal("1000"),
                E_C=Decimal("500"),   # 100 J missing
                E_D=Decimal("300"),
                E_H=Decimal("100"),
                E_R=Decimal("0"),
            )


class TestNegativeInput(unittest.TestCase):
    """T04 — Negative energy values are rejected."""

    def test_negative_E_T(self) -> None:
        with self.assertRaises(ValueError):
            EnergyLedger(
                E_T=Decimal("-1"),
                E_C=Decimal("0"),
                E_D=Decimal("0"),
                E_H=Decimal("0"),
                E_R=Decimal("0"),
            )

    def test_negative_E_C(self) -> None:
        with self.assertRaises(ValueError):
            EnergyLedger(
                E_T=Decimal("1"),
                E_C=Decimal("-1"),
                E_D=Decimal("0"),
                E_H=Decimal("0"),
                E_R=Decimal("0"),
            )


class TestNonfiniteInput(unittest.TestCase):
    """T05 — Non-finite (Inf, NaN) energy values are rejected."""

    def test_inf_E_T(self) -> None:
        with self.assertRaises(ValueError):
            EnergyLedger(
                E_T=Decimal("Infinity"),
                E_C=Decimal("0"),
                E_D=Decimal("0"),
                E_H=Decimal("0"),
                E_R=Decimal("0"),
            )

    def test_nan_E_R(self) -> None:
        with self.assertRaises(ValueError):
            EnergyLedger(
                E_T=Decimal("1"),
                E_C=Decimal("1"),
                E_D=Decimal("0"),
                E_H=Decimal("0"),
                E_R=Decimal("NaN"),
            )


class TestUnsafeResidualEnergy(unittest.TestCase):
    """T06 — E_R > E_safe raises ResidualEnergyUnsafeError."""

    def test_unsafe_residual(self) -> None:
        with self.assertRaises(ResidualEnergyUnsafeError):
            run_stet_event(
                E_T=Decimal("1000"),
                E_C=Decimal("599"),
                E_D=Decimal("300"),
                E_H=Decimal("100"),
                E_R=Decimal("1"),
                e_safe=Decimal("0"),
            )


class TestSafeStateVerification(unittest.TestCase):
    """T07 — E_R ≤ E_safe passes the residual gate."""

    def test_safe_residual(self) -> None:
        ledger = EnergyLedger(
            E_T=Decimal("1000"),
            E_C=Decimal("600"),
            E_D=Decimal("300"),
            E_H=Decimal("100"),
            E_R=Decimal("0"),
        )
        # Should not raise
        validate_residual(ledger, e_safe=Decimal("0"))

    def test_residual_exactly_at_limit(self) -> None:
        ledger = EnergyLedger(
            E_T=Decimal("1001"),
            E_C=Decimal("600"),
            E_D=Decimal("300"),
            E_H=Decimal("100"),
            E_R=Decimal("1"),
        )
        # E_R == E_safe should pass
        validate_residual(ledger, e_safe=Decimal("1"))


class TestSensorUncertaintyRejection(unittest.TestCase):
    """T08 — A conservation delta larger than tolerance is rejected."""

    def test_uncertainty_beyond_tolerance(self) -> None:
        ledger = EnergyLedger(
            E_T=Decimal("1000"),
            E_C=Decimal("600"),
            E_D=Decimal("300"),
            E_H=Decimal("100"),
            E_R=Decimal("1"),  # 1 J imbalance
        )
        tight_tolerance = Decimal("1E-6")
        with self.assertRaises(ConservationError):
            validate_conservation(ledger, tight_tolerance)


class TestMovementWithoutVerification(unittest.TestCase):
    """T09 — Attempting to move without passing verification raises an error."""

    def test_no_move_without_verify(self) -> None:
        m = MCRSMachine()
        m.send("power_on")
        m.send("request_move")
        # State is now VERIFYING; move_complete not yet allowed
        # Trying to jump to LOCKED without passing verification:
        with self.assertRaises(MCRSTransitionError):
            m.send("move_complete")  # only legal from MOVING, not VERIFYING


class TestMovementWithoutPower(unittest.TestCase):
    """T10 — Attempting a move while power is off raises an error."""

    def test_no_move_without_power(self) -> None:
        m = MCRSMachine()
        # Still in POWER_OFF — request_move should fail
        with self.assertRaises(MCRSTransitionError):
            m.send("request_move")


class TestMovementWithoutRequest(unittest.TestCase):
    """T11 — A move_complete event from LOCKED state raises an error."""

    def test_no_move_complete_without_request(self) -> None:
        m = MCRSMachine()
        m.send("power_on")
        # LOCKED — move_complete not yet legal
        with self.assertRaises(MCRSTransitionError):
            m.send("move_complete")


class TestValidInternalMovement(unittest.TestCase):
    """T12 — A full valid move cycle completes and returns to LOCKED."""

    def test_full_move_cycle(self) -> None:
        m = MCRSMachine()
        self.assertEqual(m.send("power_on"), MCRSState.LOCKED)
        self.assertEqual(m.send("request_move"), MCRSState.VERIFYING)
        self.assertEqual(m.send("verification_pass"), MCRSState.MOVING)
        self.assertEqual(m.send("move_complete"), MCRSState.LOCKED)


class TestOutwardReleaseImpossible(unittest.TestCase):
    """T13 — No outward-discharge state exists; E_out must always be zero."""

    def test_E_out_nonzero_rejected(self) -> None:
        with self.assertRaises(ValueError):
            EnergyLedger(
                E_T=Decimal("100"),
                E_C=Decimal("100"),
                E_D=Decimal("0"),
                E_H=Decimal("0"),
                E_R=Decimal("0"),
                E_out=Decimal("1"),
            )

    def test_E_out_always_zero(self) -> None:
        ledger = EnergyLedger(
            E_T=Decimal("100"),
            E_C=Decimal("100"),
            E_D=Decimal("0"),
            E_H=Decimal("0"),
            E_R=Decimal("0"),
        )
        self.assertEqual(ledger.E_out, Decimal("0"))


class TestPowerLossEngagesLock(unittest.TestCase):
    """T14 — Power loss from any active state transitions to POWER_OFF (lock)."""

    def test_power_loss_from_verifying(self) -> None:
        m = MCRSMachine()
        m.send("power_on")
        m.send("request_move")
        self.assertEqual(m.state, MCRSState.VERIFYING)
        m.send("power_off")
        self.assertEqual(m.state, MCRSState.POWER_OFF)

    def test_power_loss_from_moving(self) -> None:
        m = MCRSMachine()
        m.send("power_on")
        m.send("request_move")
        m.send("verification_pass")
        self.assertEqual(m.state, MCRSState.MOVING)
        m.send("power_off")
        self.assertEqual(m.state, MCRSState.POWER_OFF)

    def test_power_loss_from_locked(self) -> None:
        m = MCRSMachine()
        m.send("power_on")
        m.send("power_off")
        self.assertEqual(m.state, MCRSState.POWER_OFF)


class TestInvalidTransitionRejection(unittest.TestCase):
    """T15 — Unknown or illegal events raise MCRSTransitionError."""

    def test_unknown_event(self) -> None:
        m = MCRSMachine()
        m.send("power_on")
        with self.assertRaises(MCRSTransitionError):
            m.send("eject")  # No such state/event

    def test_fault_recovery_requires_operator_reset(self) -> None:
        m = MCRSMachine()
        m.send("power_on")
        m.send("request_move")
        m.send("verification_fail")
        self.assertEqual(m.state, MCRSState.FAULT_LOCKED)
        # Cannot request_move from FAULT_LOCKED without operator reset
        with self.assertRaises(MCRSTransitionError):
            m.send("request_move")


class TestDeterministicReplay(unittest.TestCase):
    """T16 — Running the same sequence twice yields identical results."""

    def _run_sequence(self) -> list[MCRSState]:
        m = MCRSMachine()
        states: list[MCRSState] = []
        for ev in ["power_on", "request_move", "verification_pass",
                   "move_complete", "power_off"]:
            states.append(m.send(ev))
        return states

    def test_replay_identical(self) -> None:
        run1 = self._run_sequence()
        run2 = self._run_sequence()
        self.assertEqual(run1, run2)

    def test_energy_replay_identical(self) -> None:
        kwargs = dict(
            E_T=Decimal("500"),
            E_C=Decimal("300"),
            E_D=Decimal("150"),
            E_H=Decimal("50"),
            E_R=Decimal("0"),
        )
        ledger1 = run_stet_event(**kwargs)
        ledger2 = run_stet_event(**kwargs)
        self.assertEqual(ledger1, ledger2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
