# Datos de la ciudad

La base de Karol ya contiene 15 ubicaciones, 29 calles, tres estaciones, tres
hospitales, cinco incidentes y siete recursos. Se conservan sus identificadores,
calles y pesos. Braulio agregó las coordenadas del dibujo, disponibilidad y
servicios de los recursos, y una red de infraestructura independiente.

Los datos son simulados. No describen calles reales ni permiten recomendar
rutas de emergencia para una ciudad real. Los pesos viales son kilómetros
aproximados, no minutos: no contamos con velocidades para calcular tiempos.
Las coordenadas solo colocan los puntos en pantalla. La ciudad se interpreta
como no dirigida; el campo doble_sentido se conserva como información de una
posible ampliación y no cambia el sentido de una calle en este escenario.

La red de infraestructura conecta directamente las seis instalaciones mediante
nueve enlaces candidatos. Sus pesos son unidades de costo de instalación
simuladas. Kruskal y Prim minimizan ese costo, no las distancias de las calles.
Así no se confunde un MST de todas las calles con un árbol de Steiner que
conecte únicamente algunas ubicaciones.

Los siete recursos atienden como máximo un incidente a la vez. capacidad indica
cupos simultáneos; en estos datos todos tienen uno. servicios limita los tipos
de emergencia compatibles. disponible permite retirar un recurso del turno.
La asignación minimiza la suma de kilómetros recorridos por recursos compatibles
y no asigna dos incidentes al mismo recurso.

costos_dirigidos.json es un escenario separado para Bellman-Ford: contiene un
descuento de -2 unidades de costo y no tiene ciclos negativos. No representa
kilómetros negativos. E1 → C1 → Z1 → H1 cuesta 5; Dijkstra debe rechazarlo.
