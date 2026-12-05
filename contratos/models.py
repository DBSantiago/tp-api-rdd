from pydantic import BaseModel, Field


class Laureate(BaseModel):
    id: str = Field(
        ...,
        min_length=1,
        description="Identificador único del laureado",
        examples=["1065"],
    )
    firstname: str = Field(
        ...,
        min_length=1,
        description="Nombre del laureado o denominación de la organización",
        examples=["Henri"],
    )
    surname: str | None = Field(
        default=None,
        description="Apellido del laureado (opcional para organizaciones)",
        examples=["Kagan"],
    )
    motivation: str = Field(
        ...,
        min_length=1,
        description="Motivación por la cual recibió el premio",
        examples=['"for the discovery of non-linear effects and autocatalysis"'],
    )
    share: str = Field(
        ...,
        pattern=r"^[1-9]\d*$",
        description="Fracción compartida del premio (por ej. 1, 2, 3, 4)",
        examples=["2"],
    )


class Prize(BaseModel):
    year: str = Field(
        ...,
        pattern=r"^\d{4}$",
        description="Año de entrega del premio Nobel (4 dígitos)",
        examples=["2026"],
    )
    category: str = Field(
        ...,
        min_length=1,
        description="Categoría del premio Nobel",
        examples=["chemistry"],
    )
    overallMotivation: str | None = Field(
        default=None,
        description="Motivación general del premio (opcional)",
    )
    laureates: list[Laureate] | None = Field(
        default=None,
        description="Lista de laureados del premio (opcional si no fue otorgado)",
    )


class UserCredentials(BaseModel):
    username: str = Field(
        ...,
        min_length=1,
        description="Nombre de usuario para autenticación Basic",
    )
    password: str = Field(
        ...,
        min_length=1,
        description="Contraseña para autenticación Basic",
    )
