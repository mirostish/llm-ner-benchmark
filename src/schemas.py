from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Entity(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    text: str = Field(min_length=1)
    label: Literal["PER", "ORG", "LOC"]


class NERResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    entities: list[Entity]