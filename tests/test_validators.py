"""
Unit tests for the simulation parameter validator.
Run with: python -m pytest tests/ -v
"""

import os
import stat
import tempfile

import pytest

from simulation_app.validators import SimulationValidator, ValidationResult


@pytest.fixture
def validator() -> SimulationValidator:
    """Fresh validator instance for each test."""
    return SimulationValidator()


@pytest.fixture
def fake_executable() -> str:
    """Create a temporary file with execute permissions for testing."""
    fd, path = tempfile.mkstemp(suffix="_sim")
    os.close(fd)
    os.chmod(path, stat.S_IRWXU)
    yield path  # type: ignore[misc]
    os.unlink(path)


class TestTimeValidation:
    """Covers the 0 <= start < stop < 5 constraint."""

    def test_valid_range_zero_to_four(self, validator: SimulationValidator) -> None:
        result = validator.validate_times(0, 4)
        assert result.is_valid
        assert result.error_message == ""

    def test_valid_range_one_to_three(self, validator: SimulationValidator) -> None:
        result = validator.validate_times(1, 3)
        assert result.is_valid

    def test_start_equals_stop_rejected(self, validator: SimulationValidator) -> None:
        # start must be strictly less than stop
        result = validator.validate_times(2, 2)
        assert not result.is_valid
        assert "strictly less" in result.error_message

    def test_start_greater_than_stop_rejected(self, validator: SimulationValidator) -> None:
        result = validator.validate_times(3, 1)
        assert not result.is_valid

    def test_stop_at_boundary_five_rejected(self, validator: SimulationValidator) -> None:
        # stop must be < 5, not <= 5
        result = validator.validate_times(0, 5)
        assert not result.is_valid
        assert "< 5" in result.error_message

    def test_negative_start_rejected(self, validator: SimulationValidator) -> None:
        result = validator.validate_times(-1, 3)
        assert not result.is_valid
        assert ">= 0" in result.error_message

    def test_edge_case_zero_one(self, validator: SimulationValidator) -> None:
        # smallest valid window
        result = validator.validate_times(0, 1)
        assert result.is_valid

    def test_edge_case_three_four(self, validator: SimulationValidator) -> None:
        # largest start with valid stop
        result = validator.validate_times(3, 4)
        assert result.is_valid


class TestExecutableValidation:
    """Covers executable path checks."""

    def test_empty_path_rejected(self, validator: SimulationValidator) -> None:
        result = validator.validate_executable("")
        assert not result.is_valid
        assert "No executable" in result.error_message

    def test_nonexistent_path_rejected(self, validator: SimulationValidator) -> None:
        result = validator.validate_executable("/tmp/nonexistent_binary_xyz")
        assert not result.is_valid
        assert "not found" in result.error_message

    def test_valid_executable_accepted(
        self, validator: SimulationValidator, fake_executable: str
    ) -> None:
        result = validator.validate_executable(fake_executable)
        assert result.is_valid


class TestFullValidation:
    """Covers the validate_all orchestration method."""

    def test_all_valid(
        self, validator: SimulationValidator, fake_executable: str
    ) -> None:
        result = validator.validate_all(fake_executable, 0, 4)
        assert result.is_valid

    def test_bad_executable_fails_first(self, validator: SimulationValidator) -> None:
        # even with valid times, bad executable should fail
        result = validator.validate_all("", 0, 4)
        assert not result.is_valid
        assert "executable" in result.error_message.lower()

    def test_good_exe_bad_times(
        self, validator: SimulationValidator, fake_executable: str
    ) -> None:
        result = validator.validate_all(fake_executable, 4, 2)
        assert not result.is_valid
