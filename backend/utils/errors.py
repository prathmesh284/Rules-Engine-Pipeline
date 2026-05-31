"""Custom exceptions for BRAHMO Rules Engine."""


class BrahmoException(Exception):
    """Base exception for BRAHMO Rules Engine."""
    pass


class UserNotFoundError(BrahmoException):
    """Raised when user is not found."""
    pass


class InvalidEntryPointError(BrahmoException):
    """Raised when entry point cannot be resolved."""
    pass


class DataValidationError(BrahmoException):
    """Raised when data validation fails."""
    pass


class DatabaseError(BrahmoException):
    """Raised when database operations fail."""
    pass


class PipelineExecutionError(BrahmoException):
    """Raised when pipeline execution fails."""
    pass
