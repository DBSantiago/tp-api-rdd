import json
import sys

import requests

HOST = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
PORT = sys.argv[2] if len(sys.argv) > 2 else "6767"
BASE_URL = f"http://{HOST}:{PORT}/prizes"

credentials = None  # (usuario, contraseña) para POST y DELETE


def show_response(response: requests.Response) -> None:
    """Imprime el código de estado y el cuerpo de la respuesta."""
    global credentials
    if response.status_code == 401:
        credentials = None  # se vuelven a pedir en el próximo intento
    print(f"\n--> {response.status_code} {response.reason}")
    if response.status_code == 204:
        print("Operación realizada (sin contenido).")
    elif response.status_code == 429:
        print("Demasiadas solicitudes: esperá un segundo y volvé a intentar.")
    elif response.content:
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))


def ask_credentials() -> tuple[str, str]:
    """Pide usuario y contraseña la primera vez que se necesitan."""
    global credentials
    if credentials is None:
        print("Esta operación requiere autenticación Basic.")
        username = input("Usuario: ").strip()
        password = input("Contraseña: ").strip()
        credentials = (username, password)
    return credentials


def ask_laureates() -> list[dict]:
    """Pide los datos de uno o más laureados."""
    laureates = []
    while input("¿Agregar un laureado? (s/n): ").strip().lower() == "s":
        laureates.append({
            "id": input("  id: ").strip(),
            "firstname": input("  Nombre: ").strip(),
            "surname": input("  Apellido (vacío si es organización): ").strip() or None,
            "motivation": input("  Motivación: ").strip(),
            "share": input("  Fracción del premio (1, 2, 3...): ").strip() or "1",
        })
    return laureates


def ask_required(prompt: str) -> str:
    """Pide un dato que no puede quedar vacío."""
    value = input(prompt).strip()
    while not value:
        value = input(f"(obligatorio) {prompt}").strip()
    return value


def ask_year_category() -> tuple[str, str]:
    """Pide el año y la categoría que identifican a un premio."""
    return ask_required("Año: "), ask_required("Categoría: ")


def list_prizes() -> None:
    """Lista los premios, con filtro opcional por año y categoría."""
    year = input("Año (Enter para todos): ").strip()
    category = input("Categoría (Enter para todas): ").strip()
    filters = {}
    if year:
        filters["year"] = year
    if category:
        filters["category"] = category
    response = requests.get(BASE_URL, params=filters, timeout=10)
    if response.ok:
        data = response.json()
        print(f"\n--> {response.status_code} OK - {data['total']} premios encontrados")
        for prize in data["prizes"]:
            names = [
                f"{l['firstname']} {l.get('surname') or ''}".strip()
                for l in prize.get("laureates") or []
            ]
            print(f"  {prize['year']} | {prize['category']:<10} | {', '.join(names) or '(no otorgado)'}")
    else:
        show_response(response)


def get_prize() -> None:
    """Muestra un premio puntual."""
    year, category = ask_year_category()
    show_response(requests.get(f"{BASE_URL}/{year}/{category}", timeout=10))


def create_prize() -> None:
    """Crea un premio nuevo (requiere autenticación)."""
    prize = {
        "year": ask_required("Año: "),
        "category": ask_required("Categoría: "),
        "overallMotivation": input("Motivación general (opcional): ").strip() or None,
        "laureates": ask_laureates() or None,
    }
    response = requests.post(BASE_URL, json=prize, auth=ask_credentials(), timeout=10)
    show_response(response)


def patch_motivation() -> None:
    """Modifica la motivación general de un premio."""
    year, category = ask_year_category()
    changes = {"overallMotivation": input("Nueva motivación general: ").strip()}
    show_response(requests.patch(f"{BASE_URL}/{year}/{category}", json=changes, timeout=10))


def delete_prize() -> None:
    """Elimina un premio (requiere autenticación)."""
    year, category = ask_year_category()
    response = requests.delete(
        f"{BASE_URL}/{year}/{category}", auth=ask_credentials(), timeout=10
    )
    show_response(response)


MENU_OPTIONS = {
    "1": ("Listar / filtrar premios (GET)", list_prizes),
    "2": ("Ver un premio (GET)", get_prize),
    "3": ("Crear un premio (POST, requiere login)", create_prize),
    "4": ("Modificar la motivación de un premio (PATCH)", patch_motivation),
    "5": ("Eliminar un premio (DELETE, requiere login)", delete_prize),
}


def main() -> None:
    print(f"Cliente API Premios Nobel - servidor: {BASE_URL}")
    while True:
        print("\n=== MENÚ ===")
        for key, (label, _) in MENU_OPTIONS.items():
            print(f"{key}. {label}")
        print("0. Salir")
        option = input("Opción: ").strip()
        if option == "0":
            break
        if option not in MENU_OPTIONS:
            print("Opción inválida.")
            continue
        try:
            MENU_OPTIONS[option][1]()
        except requests.ConnectionError:
            print(f"\nNo se pudo conectar con {BASE_URL}. ¿Está levantado el servidor? ¿IP y puerto correctos?")
        except requests.Timeout:
            print("\nEl servidor no respondió a tiempo.")


if __name__ == "__main__":
    main()
