"""Entrada de demostración; el menú interactivo de consola queda para Karol."""
import argparse
import json
from src.city import DEFAULT_CITY, load_city, analyze_city


def main():
    parser = argparse.ArgumentParser(description="Análisis de la ciudad")
    parser.add_argument("--data", default=str(DEFAULT_CITY), help="Escenario JSON")
    parser.add_argument("--gui", action="store_true", help="Abrir la interfaz gráfica")
    args = parser.parse_args()
    if args.gui:
        from src.gui import launch
        launch(args.data)
    else:
        try:
            print(json.dumps(analyze_city(load_city(args.data)), ensure_ascii=False, indent=2, allow_nan=False))
        except (ValueError, OSError, KeyError, TypeError) as error:
            parser.exit(1, f"No se pudo analizar el escenario: {error}\n")


if __name__ == "__main__":
    main()
