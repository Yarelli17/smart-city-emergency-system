import json
from pathlib import Path
from src.graph import Graph

ROOT = Path(__file__).resolve().parents[1]

def test_recursos_y_servicios_de_la_ciudad():
    data = json.loads((ROOT / "data/ciudad.json").read_text(encoding="utf-8"))
    ids = {v["id"] for v in data["vertices"]}
    assert len({r["id"] for r in data["recursos"]}) == len(data["recursos"])
    for r in data["recursos"]:
        assert r["base"] in ids
        assert r["capacidad"] == 1
        assert r["tipo_servicio"] in r["servicios"]
        assert isinstance(r["disponible"], bool)
    assert all("x" in v and "y" in v for v in data["vertices"])

def test_infraestructura_tiene_costos_separados():
    data = json.loads((ROOT / "data/ciudad.json").read_text(encoding="utf-8"))
    facilities = {v["id"] for v in data["vertices"] if v["tipo"] in {"hospital", "estacion"}}
    assert len(facilities) == 6
    assert data["infraestructura"]["unidad_peso"] != data["meta"]["unidad_peso"]
    for edge in data["infraestructura"]["aristas"]:
        assert edge["origen"] in facilities and edge["destino"] in facilities
        assert edge["peso"] >= 0
