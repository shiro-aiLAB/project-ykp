"""Validation report objects for YKP data quality checks."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ValidationIssue:
    """A single validation issue found in an input data set."""

    severity: str
    code: str
    file_name: str
    message: str
    row_index: int | None = None
    column: str | None = None
    race_id: str | None = None
    player_id: str | None = None


@dataclass
class ValidationReport:
    """Validation result with issues and per-file summary."""

    issues: list[ValidationIssue] = field(default_factory=list)
    summary: dict[str, dict[str, Any]] = field(default_factory=dict)

    @property
    def is_valid(self) -> bool:
        """Return True when there are no validation errors."""
        return self.error_count == 0

    @property
    def error_count(self) -> int:
        """Return the number of error issues."""
        return sum(1 for issue in self.issues if issue.severity == "error")

    @property
    def warning_count(self) -> int:
        """Return the number of warning issues."""
        return sum(1 for issue in self.issues if issue.severity == "warning")

    def add_issue(
        self,
        *,
        severity: str,
        code: str,
        file_name: str,
        message: str,
        row_index: int | None = None,
        column: str | None = None,
        race_id: str | None = None,
        player_id: str | None = None,
    ) -> None:
        """Add an issue and update the matching summary counters."""
        issue = ValidationIssue(
            severity=severity,
            code=code,
            file_name=file_name,
            message=message,
            row_index=row_index,
            column=column,
            race_id=race_id,
            player_id=player_id,
        )
        self.issues.append(issue)

        self.ensure_summary(file_name)
        if severity == "error":
            self.summary[file_name]["errors"] += 1
        elif severity == "warning":
            self.summary[file_name]["warnings"] += 1

    def set_rows(self, file_name: str, rows: int) -> None:
        """Set row count for a file in the summary."""
        self.ensure_summary(file_name)
        self.summary[file_name]["rows"] = rows

    def ensure_summary(self, file_name: str) -> None:
        """Create a summary entry when it does not exist."""
        if file_name not in self.summary:
            self.summary[file_name] = {"rows": 0, "errors": 0, "warnings": 0}

