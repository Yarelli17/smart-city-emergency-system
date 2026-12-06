import tkinter as tk
import pytest
from src.gui import EmergencyApp
from src.city import DEFAULT_CITY


@pytest.fixture
def app():
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"No hay pantalla disponible para Tk: {error}")
    root.withdraw()
    gui = EmergencyApp(root, DEFAULT_CITY)
    yield gui
    root.destroy()


@pytest.mark.parametrize("algorithm", ["Dijkstra", "Bellman-Ford", "Kruskal", "Prim", "Componentes", "Árbol",
                                        "Bipartito", "Hall", "Pareo perfecto", "Pareo máximo", "Asignación"])
def test_gui_algoritmos_sin_error(app, algorithm):
    app.algorithm.set(algorithm)
    app.run_algorithm()
    assert app.last_error is None
    assert app.output.get("1.0", "end").strip()
    if algorithm in {"Dijkstra", "Bellman-Ford", "Kruskal", "Prim", "Pareo máximo", "Asignación"}:
        assert app.highlighted


def test_gui_cambio_calle_y_restauracion(app):
    app.origin.set("E1")
    app.target.set("H1")
    app.edit_street(close=True)
    assert app.city.graph.num_edges() == 28
    app.reload()
    assert app.city.graph.num_edges() == 29
    app.show_analysis()
    assert app.last_error is None
    assert "14.5 km" in app.output.get("1.0", "end")


def test_gui_error_legible(app):
    app.origin.set("NO_EXISTE")
    app.run_algorithm()
    assert app.last_error
    assert "No se pudo calcular" in app.output.get("1.0", "end")
