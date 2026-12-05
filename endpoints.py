from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from contratos import (
    CreatePrizeRequest,
    CreatePrizeResponse,
    ErrorResponse,
    GetPrizeResponse,
    ListPrizesRequest,
    ListPrizesResponse,
    PatchPrizeRequest,
    UpdatePrizeRequest,
    UpdatePrizeResponse,
)
from servicios import PrizeRepository, UserService

security = HTTPBasic()


def verify_basic_auth(
    credentials: Annotated[HTTPBasicCredentials, Depends(security)],
    user_service: Annotated[UserService, Depends()],
) -> None:
    """Verifica las credenciales de autenticación básica."""
    if not user_service.verify_credentials(credentials.username, credentials.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas.",
            headers={"WWW-Authenticate": "Basic"},
        )


router = APIRouter(prefix="/prizes", tags=["Premios"])


@router.get(
    "",
    response_model=ListPrizesResponse,
    summary="Listar o filtrar premios Nobel",
)
def list_prizes(
    filters: Annotated[ListPrizesRequest, Query()],
    repository: Annotated[PrizeRepository, Depends()],
) -> ListPrizesResponse:
    """Lista los premios Nobel con filtro por año y categoría si existen."""
    prizes = repository.list_prizes(filters)
    return ListPrizesResponse(
        total=len(prizes),
        prizes=prizes,
    )


@router.get(
    "/{year}/{category}",
    response_model=GetPrizeResponse,
    responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}},
    summary="Obtener un premio Nobel por año y categoría",
)
def get_prize(
    year: str,
    category: str,
    repository: Annotated[PrizeRepository, Depends()],
) -> GetPrizeResponse:
    """Obtiene el premio Nobel según su año y categoría."""
    prize = repository.get_prize(year, category)
    if prize is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró premio para el año '{year}' y categoría '{category}'.",
        )
    return GetPrizeResponse(prize=prize)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=CreatePrizeResponse,
    dependencies=[Depends(verify_basic_auth)],
    responses={
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse},
        status.HTTP_409_CONFLICT: {"model": ErrorResponse},
    },
    summary="Crear un nuevo premio Nobel",
)
def create_prize(
    payload: CreatePrizeRequest,
    repository: Annotated[PrizeRepository, Depends()],
) -> CreatePrizeResponse:
    """Crea un nuevo premio Nobel."""
    new_prize = repository.create_prize(payload)
    if new_prize is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un premio para el año '{payload.year}' y categoría '{payload.category}'.",
        )
    return CreatePrizeResponse(
        message="Premio creado correctamente.",
        prize=new_prize,
    )


@router.put(
    "/{year}/{category}",
    response_model=UpdatePrizeResponse,
    responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}},
    summary="Reemplazar los datos de un premio Nobel existente",
)
def update_prize(
    year: str,
    category: str,
    payload: UpdatePrizeRequest,
    repository: Annotated[PrizeRepository, Depends()],
) -> UpdatePrizeResponse:
    """Actualiza el premio Nobel identificado por su año y categoría."""
    updated_prize = repository.update_prize(year, category, payload)
    if updated_prize is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró premio para el año '{year}' y categoría '{category}'.",
        )
    return UpdatePrizeResponse(
        message="Premio actualizado correctamente.",
        prize=updated_prize,
    )


@router.patch(
    "/{year}/{category}",
    response_model=UpdatePrizeResponse,
    responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}},
    summary="Actualizar parcialmente un premio Nobel existente",
)
def patch_prize(
    year: str,
    category: str,
    payload: PatchPrizeRequest,
    repository: Annotated[PrizeRepository, Depends()],
) -> UpdatePrizeResponse:
    """Actualiza parcialmente el premio Nobel identificado por su año y categoría."""
    updated_prize = repository.patch_prize(year, category, payload)
    if updated_prize is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró premio para el año '{year}' y categoría '{category}'.",
        )
    return UpdatePrizeResponse(
        message="Premio actualizado parcialmente.",
        prize=updated_prize,
    )


@router.delete(
    "/{year}/{category}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(verify_basic_auth)],
    responses={
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
    },
    summary="Eliminar un premio Nobel",
)
def delete_prize(
    year: str,
    category: str,
    repository: Annotated[PrizeRepository, Depends()],
) -> None:
    """Elimina el premio Nobel identificado por su año y categoría."""
    deleted = repository.delete_prize(year, category)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró premio para el año '{year}' y categoría '{category}'.",
        )
