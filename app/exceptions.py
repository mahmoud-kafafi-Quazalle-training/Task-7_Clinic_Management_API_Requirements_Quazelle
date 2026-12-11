class NotFoundError(Exception):
    """The requested entity does not exist."""


class InvalidInputError(Exception):
    """Input violates a business rule."""


class ConflictError(Exception):
    """An operation conflicts with existing data."""
