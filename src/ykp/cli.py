"""Minimal command entrypoint for running Project YKP sample data."""

from __future__ import annotations

from pathlib import Path

from ykp.converters import DomainConverter
from ykp.io import CsvReader
from ykp.simulation import RaceSimulator
from ykp.tools import format_simulation_report
from ykp.validation import DataValidator


def run_sample(sample_dir: str | Path | None = None) -> tuple[str, ...]:
    """Run the sample CSV files through validation, conversion, and simulation."""

    resolved_sample_dir = Path(sample_dir) if sample_dir is not None else _default_sample_dir()
    reader = CsvReader()

    races = reader.read_races(resolved_sample_dir / "races.csv")
    entries = reader.read_entries(resolved_sample_dir / "entries.csv")

    validation_report = DataValidator().validate(
        races=races.data,
        entries=entries.data,
        results=None,
    )
    _print_validation_summary(validation_report.error_count, validation_report.warning_count)
    if not validation_report.is_valid:
        _print_validation_errors(validation_report.issues)
        raise SystemExit(1)

    domain_races = DomainConverter().convert_races(races.data, entries.data)
    simulator = RaceSimulator()

    reports: list[str] = []
    for race in domain_races:
        simulation_result = simulator.simulate(race)
        report = format_simulation_report(simulation_result)
        reports.append(report)
        print(report)

    return tuple(reports)


def _default_sample_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "data" / "sample"


def _print_validation_summary(error_count: int, warning_count: int) -> None:
    print(f"Validation: {error_count} error(s), {warning_count} warning(s)")


def _print_validation_errors(issues: object) -> None:
    for issue in issues:
        if getattr(issue, "severity", None) == "error":
            print(f"[{issue.code}] {issue.file_name}: {issue.message}")


if __name__ == "__main__":
    run_sample()
