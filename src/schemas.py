from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Entity(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    text: str = Field(min_length=1)
    label: Literal["PER", "ORG", "LOC"]


class NERResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    entities: list[Entity]

class LegalParty(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    name: str
    role: str | None
    inn: str | None
    kpp: str | None


class LegalAmount(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    value: str
    currency: Literal["RUB", "USD", "EUR"]


class LegalResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    parties: list[LegalParty]
    signing_date: str | None
    valid_until: str | None
    amounts: list[LegalAmount] | None
    deadlines: list[str] | None