from fastapi import HTTPException, status
class CitizenIDExistanceError(HTTPException):
    def __init__(self):
        super().__init__(status_code = status.HTTP_409_CONFLICT,
                         detail = "❌ Citizen ID Card already existed!")

class AccessKeyExistanceError(HTTPException):
    def __init__(self):
        super().__init__(status_code = status.HTTP_404_NOT_FOUND,
                         detail = "❌ Access Key is invalid!")

class PostgresConnectionError(HTTPException):
    def __init__(self):
        super().__init__(status_code = status.HTTP_503_SERVICE_UNAVAILABLE,
                         detail = "❌ Cannot connect to Postgres")
