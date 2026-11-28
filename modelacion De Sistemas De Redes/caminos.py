import heapq

from lector import leer_input
from grafo import construir_grafo


def camino_minimo(red, origen, destino):
    grafo = red["grafo"]
    transbordo = red["transbordo"]

    dist = {}
    padre = {}

    inicio = (origen, None)
    dist[inicio] = 0
    cola = [(0, origen, None)]

    mejor_final = None

    while cola:
        costo, estacion, linea = heapq.heappop(cola)
        estado = (estacion, linea)

        if costo > dist.get(estado, float("inf")):
            continue

        if estacion == destino:
            if mejor_final is None or costo < mejor_final[0]:
                mejor_final = (costo, linea)
            break

        for vecino, tiempo_viaje, linea_arista in grafo.get(estacion, []):
            extra = 0
            if linea is not None and linea != linea_arista:
                extra = transbordo.get(estacion, 0)

            nuevo_costo = costo + extra + tiempo_viaje
            nuevo_estado = (vecino, linea_arista)

            if nuevo_costo < dist.get(nuevo_estado, float("inf")):
                dist[nuevo_estado] = nuevo_costo
                info = {
                    "desde": estacion,
                    "hasta": vecino,
                    "linea": linea_arista,
                    "tiempo_viaje": tiempo_viaje,
                    "transbordo": extra,
                    "linea_previa": linea,
                }
                padre[nuevo_estado] = (estado, info)
                heapq.heappush(cola, (nuevo_costo, vecino, linea_arista))

    if mejor_final is None:
        return None, []

    costo_final, linea_final = mejor_final
    pasos = _reconstruir(padre, (destino, linea_final), origen)
    return costo_final, pasos


def _reconstruir(padre, estado_final, origen):
    pasos = []
    estado = estado_final

    while estado in padre:
        estado_ant, info = padre[estado]
        pasos.append(info)
        estado = estado_ant

    pasos.reverse()
    return pasos


def mostrar_camino(nombre, origen, destino, costo, pasos):
    print(f"=== RUTA DE {nombre} ===")
    print(f"Origen {origen} -> Destino {destino}")

    if costo is None:
        print("No hay camino posible.")
        print()
        return

    print(f"Costo total: {costo} minutos")
    print(f"Inicio: estacion {origen}")
    tiempo = 0
    for p in pasos:
        if p["transbordo"] > 0:
            tiempo += p["transbordo"]
            print(
                f"  Minuto {tiempo}: estacion {p['desde']} "
                f"(transbordo {p['linea_previa']} -> {p['linea']}, "
                f"+{p['transbordo']} min)"
            )
        tiempo += p["tiempo_viaje"]
        print(
            f"  Minuto {tiempo}: estacion {p['hasta']} "
            f"(viaje {p['linea']}, +{p['tiempo_viaje']} min)"
        )
    print()


if __name__ == "__main__":
    datos = leer_input("input.txt")
    red = construir_grafo(datos)
    m = red["mision"]

    costo_p, pasos_p = camino_minimo(
        red, m["origen_pierre"], m["destino_pierre"]
    )
    costo_a, pasos_a = camino_minimo(
        red, m["origen_amelie"], m["destino_amelie"]
    )

    mostrar_camino("PIERRE", m["origen_pierre"], m["destino_pierre"], costo_p, pasos_p)
    mostrar_camino("AMELIE", m["origen_amelie"], m["destino_amelie"], costo_a, pasos_a)
