"""
Custom exception classes for the application.
"""


class AnomalyPipelineException(Exception):
    """Base exception for the pipeline."""

    def __init__(self, message: str, error_code: str = "INTERNAL_ERROR"):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class DataProcessingException(AnomalyPipelineException):
    """Raised when data processing fails."""

    def __init__(self, message: str):
        super().__init__(message, "DATA_PROCESSING_ERROR")


class ModelException(AnomalyPipelineException):
    """Raised when model operations fail."""

    def __init__(self, message: str):
        super().__init__(message, "MODEL_ERROR")


class InferenceException(AnomalyPipelineException):
    """Raised when inference fails."""

    def __init__(self, message: str):
        super().__init__(message, "INFERENCE_ERROR")


class DatabaseException(AnomalyPipelineException):
    """Raised when database operations fail."""

    def __init__(self, message: str):
        super().__init__(message, "DATABASE_ERROR")


class ConfigurationException(AnomalyPipelineException):
    """Raised when configuration is invalid."""

    def __init__(self, message: str):
        super().__init__(message, "CONFIGURATION_ERROR")


class StreamingException(AnomalyPipelineException):
    """Raised when streaming operations fail."""

    def __init__(self, message: str):
        super().__init__(message, "STREAMING_ERROR")
