from pydantic import BaseModel, Field

from contratos.models import Laureate


class ListPrizesRequest(BaseModel):
    year: str | None = Field(
        default=None,
        pattern=r"^\d{4}$",
        description="Filtrar premios por año exacto",
        examples=["2025"],
    )
    category: str | None = Field(
        default=None,
        min_length=1,
        description="Filtrar premios por categoría",
        examples=["physics"],
    )


class CreatePrizeRequest(BaseModel):
    year: str = Field(
        ...,
        pattern=r"^\d{4}$",
        description="Año del premio Nobel (4 dígitos)",
        examples=["2027"],
    )
    category: str = Field(
        ...,
        min_length=1,
        description="Categoría del premio Nobel",
        examples=["physics"],
    )
    overallMotivation: str | None = Field(
        default=None,
        description="Motivación general del premio (opcional)",
    )
    laureates: list[Laureate] | None = Field(
        default=None,
        description="Lista de laureados del premio (opcional)",
    )


class UpdatePrizeRequest(BaseModel):
    overallMotivation: str | None = Field(
        default=None,
        description="Motivación general actualizada del premio",
    )
    laureates: list[Laureate] | None = Field(
        default=None,
        description="Lista completa de laureados actualizada",
    )


class PatchPrizeRequest(BaseModel):
    overallMotivation: str | None = Field(
        default=None,
        description="Nueva motivación general del premio",
    )
    laureates: list[Laureate] | None = Field(
        default=None,
        description="Nueva lista de laureados del premio",
    )
