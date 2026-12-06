from src.cli import ConsoleMenu


def ejecutar(entradas_lista):
    """Corre el menu con una lista fija de 'entradas' de teclado y
    devuelve todo lo impreso, para poder revisarlo en los asserts."""
    entradas = iter(entradas_lista)
    salidas = []
    menu = ConsoleMenu(entrada=lambda mensaje: next(entradas), salida=lambda mensaje: salidas.append(str(mensaje)))
    menu.run()
    return salidas


def test_opcion_invalida_no_cierra_el_programa():
    """Caso limite: una opcion de menu que no existe no debe terminar el
    programa; debe pedirla otra vez hasta recibir una valida."""
    salidas = ejecutar(["9999", "0"])

    assert any("Opcion invalida" in s for s in salidas)
    assert salidas[-1] == "Hasta luego."


def test_vertice_invalido_se_puede_cancelar_con_menu():
    """Caso limite: un identificador de vertice que no existe no cierra
    el programa; escribir 'menu' cancela la operacion y regresa al menu."""
    salidas = ejecutar(["2", "NO_EXISTE", "menu", "0"])

    assert any("No existe el vertice 'NO_EXISTE'" in s for s in salidas)
    assert any("Operacion cancelada" in s for s in salidas)
    assert salidas[-1] == "Hasta luego."


def test_bfs_dfs_con_la_ciudad_real():
    """Caso de ciudad: BFS/DFS desde E1 deben recorrer los 15 vertices."""
    salidas = ejecutar(["2", "E1", "0"])

    assert any(s.startswith("BFS desde E1:") for s in salidas)
    assert any(s.startswith("DFS desde E1:") for s in salidas)
    assert any("Alcanzables desde E1" in s and "Z5" in s for s in salidas)


def test_componentes_conexas_en_grafo_no_dirigido():
    """La ciudad por defecto es no dirigida: debe listar componentes
    conexas, no SCC."""
    salidas = ejecutar(["3", "0"])

    assert any(s.startswith("Componentes conexas (1)") for s in salidas)


def test_scc_y_alcanzabilidad_fuerte_en_escenario_dirigido():
    """Con costos_dirigidos.json (dirigido) deben calcularse SCC, y la
    comparacion de alcanzabilidad desde E1 debe distinguir el resto como
    'solo de ida' porque no hay ciclos en ese escenario."""
    salidas = ejecutar(["1", "data/costos_dirigidos.json", "3", "E1", "0"])

    assert any("Componentes fuertemente conexas (4)" in s for s in salidas)
    assert any("Su componente fuerte: ['E1']" in s for s in salidas)
    assert any("Solo de ida" in s and "C1" in s and "H1" in s and "Z1" in s for s in salidas)


def test_verificar_arbol_ciudad_real_no_es_arbol():
    """La ciudad tiene 15 vertices y 29 calles: no puede ser arbol (le
    sobran aristas para ser conexo-aciclico)."""
    salidas = ejecutar(["4", "0"])

    assert any("Es arbol: False" in s for s in salidas)


def test_verificar_arbol_en_escenario_dirigido_da_aviso_sin_fallar():
    """Pedir la verificacion de arbol en un escenario dirigido no debe
    reventar el programa: debe avisar que no aplica."""
    salidas = ejecutar(["1", "data/costos_dirigidos.json", "4", "0"])

    assert any("solo aplica a grafos no dirigidos" in s for s in salidas)
    assert salidas[-1] == "Hasta luego."


def test_dijkstra_rechaza_pesos_negativos_y_regresa_al_menu():
    """Caso sin solucion: Dijkstra debe rechazar el escenario con peso
    negativo sin cerrar el programa, y dejar que se siga usando el menu."""
    salidas = ejecutar(["1", "data/costos_dirigidos.json", "5", "1", "E1", "H1", "0"])

    assert any("No se pudo completar la operacion" in s and "pesos negativos" in s for s in salidas)
    assert salidas[-1] == "Hasta luego."


def test_bellman_ford_calcula_el_costo_conocido():
    """Caso de ciudad (dirigida): Bellman-Ford de E1 a H1 debe dar 5,
    igual que lo documentado para este escenario."""
    salidas = ejecutar(["1", "data/costos_dirigidos.json", "5", "2", "E1", "H1", "0"])

    assert "Distancia E1 -> H1: 5" in salidas
    assert "Ruta: ['E1', 'C1', 'Z1', 'H1']" in salidas


def test_mst_usa_la_red_de_infraestructura_no_el_mapa_completo():
    """Kruskal y Prim deben correr sobre las 6 instalaciones (costo 50),
    no sobre las 15 calles de la ciudad completa."""
    salidas = ejecutar(["6", "0"])

    assert any("Kruskal: costo 50" in s for s in salidas)
    assert any("Prim: costo 50" in s for s in salidas)


def test_bipartito_de_incidentes_y_recursos():
    salidas = ejecutar(["7", "0"])

    assert any("Es bipartito: True" in s for s in salidas)


def test_pareo_maximo_cubre_los_cinco_incidentes():
    """Debe coincidir con la cobertura que reporta la asignacion de
    Braulio: los 5 incidentes cubiertos, AMB2 y AMB3 sin usar."""
    salidas = ejecutar(["8", "0"])

    assert any("Pareo maximo (caminos incrementables): 5" in s for s in salidas)
    assert any("AMB2" in s and "AMB3" in s for s in salidas)


def test_asignacion_hall_pareo_perfecto_y_hungaro():
    salidas = ejecutar(["9", "0"])

    assert any("Hall se cumple: True" in s for s in salidas)
    assert any("Pareo perfecto posible: False" in s for s in salidas)  # sobran recursos
    assert any("14.5" in s for s in salidas)


def test_analisis_completo_es_json_valido():
    import json

    salidas = ejecutar(["10", "0"])
    bloque = next(s for s in salidas if s.strip().startswith("{"))

    reporte = json.loads(bloque)
    assert reporte["vertices"] == 15


def test_escenario_invalido_no_cierra_el_programa():
    """Cargar una ruta inexistente no debe tronar: debe avisar y seguir
    con el escenario anterior (la ciudad por defecto)."""
    salidas = ejecutar(["1", "no_existe.json", "0"])

    assert any("No se pudo cargar" in s for s in salidas)
    assert salidas[-1] == "Hasta luego."
