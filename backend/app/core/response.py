from fastapi.responses import JSONResponse


def ok(data=None, message: str = "操作成功") -> JSONResponse:
    return JSONResponse({"code": 200, "message": message, "data": data or {}}, status_code=200)


def fail(message: str, code: int = 400, status_code: int | None = None) -> JSONResponse:
    return JSONResponse({"code": code, "message": message, "data": {}}, status_code=status_code or 200)

