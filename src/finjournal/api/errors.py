from fastapi.responses import JSONResponse

ERRORS = {
    "invalid": (422, "Проверьте поля"),
    "auth": (401, "Проверьте данные для входа"),
    "duplicate": (409, "Имя уже занято"),
    "missing": (404, "Запись не найдена"),
    "already-void": (409, "Запись уже отменена"),
    "key-reused": (422, "Для другого набора данных нужен новый ключ"),
    "rate": (429, "Слишком много попыток"),
    "large": (413, "Тело запроса слишком велико"),
    "database": (503, "Хранилище недоступно"),
    "internal": (500, "Ошибка сервиса"),
}


def problem(req, code, fields=None, status=None):
    number, title = ERRORS.get(code, (status or 500, "Ошибка запроса"))
    return JSONResponse(
        dict(
            type="urn:finjournal:" + code,
            title=title,
            status=number,
            request_id=req.state.rid,
            fields=fields or [],
        ),
        status_code=number,
        media_type="application/problem+json",
        headers={"Retry-After": "60"} if number == 429 else {},
    )
