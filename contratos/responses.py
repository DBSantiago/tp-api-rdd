from pydantic import BaseModel, Field

from contratos.models import Prize


class ListPrizesResponse(BaseModel):
    total: int = Field(..., ge=0,
                       description="Cantidad total de premios encontrados")
    prizes: list[Prize] = Field(..., description="Lista de premios Nobel")


class GetPrizeResponse(BaseModel):
    prize: Prize = Field(..., description="Premio Nobel encontrado")


class CreatePrizeResponse(BaseModel):
    message: str = Field(..., description="Mensaje de confirmación")
    prize: Prize = Field(..., description="Premio Nobel creado")


class UpdatePrizeResponse(BaseModel):
    message: str = Field(..., description="Mensaje de confirmación")
    prize: Prize = Field(..., description="Premio Nobel actualizado")


class ErrorResponse(BaseModel):
    detail: str = Field(..., description="Descripción del error")
