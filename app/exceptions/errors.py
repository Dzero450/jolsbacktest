class AppError(Exception):
    status_code = 400
    code = "app_error"
    message = "Application error"

    def __init__(self, message: str | None = None, details: dict | None = None) -> None:
        super().__init__(message or self.message)
        self.message = message or self.message
        self.details = details


class UserNotFoundError(AppError):
    status_code = 404
    code = "user_not_found"
    message = "User not found."


class InvalidCredentialsError(AppError):
    status_code = 401
    code = "invalid_credentials"
    message = "Invalid credentials."


class TokenExpiredError(AppError):
    status_code = 401
    code = "token_expired"
    message = "Token expired."


class SessionNotFoundError(AppError):
    status_code = 401
    code = "session_not_found"
    message = "Session not found."


class EmailAlreadyExistsError(AppError):
    status_code = 409
    code = "email_already_exists"
    message = "Email already exists."


class ForbiddenError(AppError):
    status_code = 403
    code = "forbidden"
    message = "Access forbidden."
