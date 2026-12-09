import json
from pathlib import Path
import uuid

import requests

from contratos import (
    CreatePrizeRequest,
    ListPrizesRequest,
    PatchPrizeRequest,
    Prize,
    UpdatePrizeRequest,
    UserCredentials,
)

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_PATH = BASE_DIR / "data" / "nobels.json"
DEFAULT_USERS_PATH = BASE_DIR / "data" / "usuarios.json"
NOBEL_PRIZE_URL = "https://api.nobelprize.org/v1/prize.json"


class UserService:
    """Servicio encargado de generar y validar el usuario único en usuarios.json."""

    def __init__(self) -> None:
        self.users_path = DEFAULT_USERS_PATH

    def generate_startup_user(self) -> UserCredentials:
        """Genera un usuario y contraseña desde un uuid4 y los guarda en usuarios.json."""
        segments = str(uuid.uuid4()).split("-")
        user = UserCredentials(
            username=segments[0],
            password=segments[-1],
        )
        self.users_path.write_text(
            json.dumps(user.model_dump(), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return user

    def get_user(self) -> UserCredentials | None:
        """Lee el único usuario almacenado en usuarios.json."""
        raw_content = self.users_path.read_text(encoding="utf-8")
        return UserCredentials.model_validate(json.loads(raw_content))

    def verify_credentials(self, username: str, password: str) -> bool:
        """Valida credenciales Basic contra el usuario guardado en usuarios.json."""
        user = self.get_user()
        if user is None:
            return False
        valid_username = username == user.username
        valid_password = password == user.password
        return valid_username and valid_password


class PrizeRepository:
    """Repositorio encargado del CRUD y persistencia de premios Nobel sobre nobels.json."""

    def __init__(self) -> None:
        self.data_path = DEFAULT_DATA_PATH
        self.source_url = NOBEL_PRIZE_URL
        self._prizes: list[Prize] = []
        self.setup()

    def setup(self) -> None:
        """Descarga el JSON si falta y lo carga en memoria."""
        self.data_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.data_path.exists():
            self.download_data()
        self.load_data()

    def download_data(self) -> None:
        """Descarga una copia del JSON de premios Nobel desde la URL configurada."""
        response = requests.get(
            self.source_url, headers={"User-Agent": "TP-Redes-TUIA/1.0"}, timeout=15
        )
        response.raise_for_status()
        payload = response.json()
        if "prizes" not in payload or not isinstance(payload["prizes"], list):
            raise ValueError("El JSON a descargar no es el esperado.")
        self.data_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def load_data(self) -> None:
        """Carga y valida los premios desde el archivo JSON en disco."""
        raw_content = self.data_path.read_text(encoding="utf-8")
        payload = json.loads(raw_content)
        raw_prizes = payload.get("prizes", [])
        self._prizes = [Prize.model_validate(item) for item in raw_prizes]

    def save_data(self) -> None:
        """Guarda de forma atómica el estado actual de premios en el archivo JSON."""
        payload = {
            "prizes": [prize.model_dump(exclude_none=True) for prize in self._prizes]
        }
        temp_path = self.data_path.with_suffix(".json.tmp")
        temp_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        temp_path.replace(self.data_path)

    def _find_prize_index(self, year: str, category: str) -> int | None:
        """Busca el índice (en la lista en memoria) del premio con el año y categoría especificados."""
        for index, prize in enumerate(self._prizes):
            if prize.year == year and prize.category == category:
                return index
        return None

    def list_prizes(self, filters: ListPrizesRequest) -> list[Prize]:
        """Lista los premios Nobel con filtro por año y categoría si existen."""
        results = self._prizes

        if filters.year is not None:
            results = [prize for prize in results if prize.year == filters.year]

        if filters.category is not None:
            results = [prize for prize in results if prize.category == filters.category]

        return list(results)

    def get_prize(self, year: str, category: str) -> Prize | None:
        """Obtiene el premio Nobel según su año y categoría."""
        index = self._find_prize_index(year, category)
        if index is None:
            return None
        return self._prizes[index]

    def create_prize(self, payload: CreatePrizeRequest) -> Prize | None:
        """Crea un nuevo premio Nobel."""
        if self._find_prize_index(payload.year, payload.category) is not None:
            return None
        new_prize = Prize(**payload.model_dump())
        self._prizes.append(new_prize)
        self.save_data()
        return new_prize

    def update_prize(
        self, year: str, category: str, payload: UpdatePrizeRequest
    ) -> Prize | None:
        """Actualiza el premio Nobel identificado por su año y categoría."""
        index = self._find_prize_index(year, category)
        if index is None:
            return None
        updated_prize = Prize(
            year=year,
            category=category,
            overallMotivation=payload.overallMotivation,
            laureates=payload.laureates,
        )
        self._prizes[index] = updated_prize
        self.save_data()
        return updated_prize

    def patch_prize(
        self, year: str, category: str, payload: PatchPrizeRequest
    ) -> Prize | None:
        """Actualiza parcialmente el premio Nobel identificado por su año y categoría."""
        index = self._find_prize_index(year, category)
        if index is None:
            return None
        updates = payload.model_dump(exclude_unset=True)
        updated_prize = self._prizes[index].model_copy(update=updates)
        self._prizes[index] = updated_prize
        self.save_data()
        return updated_prize

    def delete_prize(self, year: str, category: str) -> bool:
        """Elimina el premio Nobel identificado por su año y categoría."""
        index = self._find_prize_index(year, category)
        if index is None:
            return False
        self._prizes.pop(index)
        self.save_data()
        return True
