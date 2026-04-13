"""
Input validation for simulation parameters.
Keeps validation logic separate from UI so it can be unit-tested independently.
"""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class ValidationResult:
    """Immutable result of a validation check."""

    is_valid: bool
    error_message: str = ""


class SimulationValidator:
    """
    Validates the three user inputs before a simulation run.

    Rules (from the task spec):
        - executable must exist and be executable
        - 0 <= start_time < stop_time < 5
    """

    # upper exclusive bound for stop_time, per task requirement
    TIME_UPPER_BOUND = 5

    def validate_executable(self, path: str) -> ValidationResult:
        """Check that the selected file exists and has execute permission."""
        if not path.strip():
            return ValidationResult(False, "No executable selected.")

        if not os.path.isfile(path):
            return ValidationResult(False, f"file not found: {path}")

        # give a helpful error if they pick the source file instead of the binary
        if path.endswith(".mo"):
            return ValidationResult(
                False,
                f"you selected a modelica source file (.mo), not a compiled executable.\n"
                f"please compile it first using scripts/build_model.sh and select the resulting binary."
            )

        if not os.access(path, os.X_OK):
            return ValidationResult(
                False,
                f"file is not executable: {path}\n"
                f"try running: chmod +x {path}",
            )

        return ValidationResult(True)

    def validate_times(
        self, start_time: int, stop_time: int
    ) -> ValidationResult:
        """Enforce 0 <= start_time < stop_time < 5."""
        if start_time < 0:
            return ValidationResult(
                False, "Start time must be >= 0."
            )

        if start_time >= stop_time:
            return ValidationResult(
                False,
                f"Start time ({start_time}) must be strictly less "
                f"than stop time ({stop_time}).",
            )

        if stop_time >= self.TIME_UPPER_BOUND:
            return ValidationResult(
                False,
                f"Stop time must be < {self.TIME_UPPER_BOUND}. "
                f"Got: {stop_time}.",
            )

        return ValidationResult(True)

    def validate_all(
        self, executable_path: str, start_time: int, stop_time: int
    ) -> ValidationResult:
        """Run all validations in order; return first failure or success."""
        result = self.validate_executable(executable_path)
        if not result.is_valid:
            return result

        return self.validate_times(start_time, stop_time)
