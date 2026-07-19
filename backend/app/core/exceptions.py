class NeedMintError(Exception):
    status_code = 500
    
    def __init__(self, detail: str = "Internal server error"):
        self.detail = detail
        super().__init__(self.detail)


class ValidationError(NeedMintError):
    status_code = 400


class StorageError(NeedMintError):
    status_code = 500


class AnalysisError(NeedMintError):
    status_code = 500


class LLMError(NeedMintError):
    status_code = 502


class SecurityError(NeedMintError):
    status_code = 403


class NotFoundError(NeedMintError):
    status_code = 404


class RateLimitError(NeedMintError):
    status_code = 429
