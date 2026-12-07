from typing import Any


class AppError(Exception):
    """Excepción base de dominio con contrato de error uniforme para la API."""

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = 400,
        details: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or []


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Credenciales inválidas o sesión expirada.") -> None:
        super().__init__(code="UNAUTHORIZED", message=message, status_code=401)


class ForbiddenError(AppError):
    def __init__(self, message: str = "No tienes permisos para realizar esta acción.") -> None:
        super().__init__(code="FORBIDDEN", message=message, status_code=403)


class NotFoundError(AppError):
    def __init__(self, message: str = "Recurso no encontrado.") -> None:
        super().__init__(code="NOT_FOUND", message=message, status_code=404)


class ConflictError(AppError):
    def __init__(self, message: str = "El recurso ya existe.", details: list[dict[str, Any]] | None = None) -> None:
        super().__init__(code="CONFLICT", message=message, status_code=409, details=details)


class BusinessRuleError(AppError):
    def __init__(self, message: str, details: list[dict[str, Any]] | None = None) -> None:
        super().__init__(
            code="BUSINESS_RULE_VIOLATION",
            message=message,
            status_code=422,
            details=details,
        )


class RateLimitExceededError(AppError):
    def __init__(
        self,
        message: str = "Has superado el límite temporal de consultas al asistente. Intenta en un minuto.",
    ) -> None:
        super().__init__(code="RATE_LIMIT_EXCEEDED", message=message, status_code=429)
