"""
Custom Error Classes
"""


class AppError(Exception):
    """Base application error"""
    
    def __init__(self, code: str, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(AppError):
    """Resource not found error"""
    
    def __init__(self, resource: str, identifier: str = None):
        message = f"{resource} not found"
        if identifier:
            message = f"{resource} with id '{identifier}' not found"
        super().__init__("NOT_FOUND", message, 404)


class ValidationError(AppError):
    """Validation error"""
    
    def __init__(self, message: str):
        super().__init__("VALIDATION_ERROR", message, 422)


class DatabaseError(AppError):
    """Database error"""
    
    def __init__(self, message: str = "Database operation failed"):
        super().__init__("DATABASE_ERROR", message, 500)
