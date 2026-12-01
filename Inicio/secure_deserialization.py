import json
from pathlib import Path

BASE_DIR = Path("/app/data").resolve()

def load_data(file_name):
    path = (BASE_DIR / file_name).resolve()
    # Solo se permiten archivos dentro de BASE_DIR
    if BASE_DIR not in path.parents:
        raise ValueError("Ruta no permitida")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)  # JSON no ejecuta código
    if not isinstance(data, dict):
        raise ValueError("Formato inválido")
    return data

if __name__ == "__main__":
    nombre = input("Nombre del archivo de datos: ")
    print(load_data(nombre))
