from contextlib import asynccontextmanager

from fastapi import FastAPI
import uvicorn

from endpoints import router as prizes_router
from middlewares import RateLimitHTTPMiddleware
from servicios import UserService


class Api:
    """Servidor FastAPI para gestionar el CRUD de premios Nobel."""

    def __init__(
        self,
        host: str = "0.0.0.0",
        port: int = 6767,
    ) -> None:
        self.host = host
        self.port = port
        self.app = self._create_app()

    @asynccontextmanager
    async def _lifespan(self, _app: FastAPI):
        self.setup()
        try:
            yield
        finally:
            self.teardown()

    def setup(self) -> None:
        """Configuración de startup de la API."""
        user = UserService().generate_startup_user()
        print(f"Credenciales Basic -> usuario: {user.username} | contraseña: {user.password}")

    def teardown(self) -> None:
        """Limpieza de recursos en teardown de la API."""

    def _create_app(self) -> FastAPI:
        """Crea la aplicación FastAPI con su configuración."""
        _app = FastAPI(
            title="API Premios Nobel",
            description="Servidor API CRUD con FastAPI para consultar y modificar premios Nobel almacenados en JSON.",
            version="1.0.0",
            lifespan=self._lifespan,
        )
        self._register_middlewares(_app)
        self._register_routes(_app)
        return _app

    def _register_middlewares(self, _app: FastAPI) -> None:
        """Registra los middlewares de la API."""
        _app.add_middleware(RateLimitHTTPMiddleware)

    @staticmethod
    def _register_routes(_app: FastAPI) -> None:
        """Registra las rutas de la API."""
        _app.include_router(prizes_router)

    def run(self) -> None:
        """Inicia el servidor Uvicorn con la aplicación FastAPI configurada."""
        uvicorn.run(self.app, host=self.host, port=self.port)


api = Api()
app = api.app


if __name__ == "__main__":
    api.run()
