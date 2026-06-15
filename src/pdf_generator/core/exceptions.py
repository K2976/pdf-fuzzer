"""Core domain exceptions for the PDF Generator."""


class PDFGeneratorError(Exception):
    """Base exception for all PDF Generator errors."""


class ContentError(PDFGeneratorError):
    """Raised when content loading or selection fails."""


class DatasetNotFoundError(ContentError):
    """Raised when a requested dataset does not exist."""

    def __init__(self, subject: str) -> None:
        self.subject = subject
        super().__init__(f"Dataset not found for subject: '{subject}'")


class DatasetValidationError(ContentError):
    """Raised when a dataset fails schema validation."""

    def __init__(self, dataset_name: str, errors: list[str]) -> None:
        self.dataset_name = dataset_name
        self.errors = errors
        super().__init__(
            f"Dataset '{dataset_name}' failed validation: {'; '.join(errors)}"
        )


class InsufficientContentError(ContentError):
    """Raised when there isn't enough content to fill the requested pages."""

    def __init__(self, subject: str, requested_pages: int, available_items: int) -> None:
        self.subject = subject
        self.requested_pages = requested_pages
        self.available_items = available_items
        super().__init__(
            f"Insufficient content in '{subject}' for {requested_pages} pages "
            f"(only {available_items} items available)"
        )


class DuplicateDocumentError(PDFGeneratorError):
    """Raised when a duplicate document is detected after max retries."""

    def __init__(self, content_hash: str, retries: int) -> None:
        self.content_hash = content_hash
        self.retries = retries
        super().__init__(
            f"Could not generate unique document after {retries} retries "
            f"(hash: {content_hash[:16]}…)"
        )


class RenderingError(PDFGeneratorError):
    """Raised when PDF rendering fails."""


class ValidationError(PDFGeneratorError):
    """Raised when PDF validation fails."""

    def __init__(self, failures: list[str]) -> None:
        self.failures = failures
        super().__init__(f"PDF validation failed: {'; '.join(failures)}")


class DatabaseError(PDFGeneratorError):
    """Raised when a database operation fails."""
