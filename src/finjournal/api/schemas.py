from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Month = Annotated[str, Field(pattern=r"^(19|20)[0-9]{2}-(0[1-9]|1[0-2])$")]
Amount = Annotated[int, Field(strict=True, ge=1, le=99999999999)]
Category = Literal["Продукты", "Транспорт", "Дом", "Досуг", "Здоровье", "Другое"]


class DTO(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Credentials(DTO):
    login: str = Field(pattern="^[a-z0-9_]{3,32}$")
    password: str = Field(min_length=10, max_length=128)


class Refresh(DTO):
    refresh: str


class Tokens(Refresh):
    access: str


class Create(DTO):
    kind: Literal["income", "expense"]
    amount: Amount
    category: Category
    day: date = Field(ge=date(1900, 1, 1), le=date(2099, 12, 31))


class Entry(Create):
    id: int
    state: Literal["active", "void"]


class Limit(DTO):
    month: Month
    category: Category
    amount: Amount


class History(DTO):
    items: list[Entry]
    total: int


class Group(DTO):
    category: str
    spent: int
    limit: int
    left: int


class Report(DTO):
    income: int
    expense: int
    net: int
    groups: list[Group]


class Problem(DTO):
    type: str
    title: str
    status: int
    request_id: str
    fields: list[str]
