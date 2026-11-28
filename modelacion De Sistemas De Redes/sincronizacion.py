from lector import leer_input
from grafo import construir_grafo
from caminos import camino_minimo


def construir_timeline(origen, pasos, minuto_arranque):
    eventos = []
    tiempo = minuto_arranque

    eventos.append(
        {
            "minuto": tiempo,
            "estacion": origen,
            "detalle": "Origen - Inicia Movimiento"
            if minuto_arranque > 0
            else "Origen",
        }
    )

    for p in pasos:
        if p["transbordo"] > 0:
            tiempo += p["transbordo"]
            eventos.append(
                {
                    "minuto": tiempo,
                    "estacion": p["desde"],
                    "detalle": f"Termina Transbordo a {p['linea']}",
                }
            )

        tiempo += p["tiempo_viaje"]
        eventos.append(
            {
                "minuto": tiempo,
                "estacion": p["hasta"],
                "detalle": f"Viaje {p['linea']}",
            }
        )

    return eventos, tiempo


def sincronizar(costo_p, pasos_p, origen_p, costo_a, pasos_a, origen_a):
    if costo_p is None or costo_a is None:
        return None

    t_max = max(costo_p, costo_a)
    espera_p = t_max - costo_p
    espera_a = t_max - costo_a

    eventos_p, llegada_p = construir_timeline(origen_p, pasos_p, espera_p)
    eventos_a, llegada_a = construir_timeline(origen_a, pasos_a, espera_a)

    if eventos_p:
        eventos_p[-1]["detalle"] = "Destino Compuerta D1"
    if eventos_a:
        eventos_a[-1]["detalle"] = "Destino Compuerta D2"

    return {
        "t_max": t_max,
        "espera_pierre": espera_p,
        "espera_amelie": espera_a,
        "viaje_pierre": costo_p,
        "viaje_amelie": costo_a,
        "llegada_pierre": llegada_p,
        "llegada_amelie": llegada_a,
        "eventos_pierre": eventos_p,
        "eventos_amelie": eventos_a,
    }


def mostrar_plan(plan):
    if plan is None:
        print("No se pudo sincronizar: falta camino para Pierre o Amelie.")
        return

    print("=== PLAN DE ESCAPE CONFIGURADO ===")
    print(f"Tiempo Total de la Operacion: {plan['t_max']} minutos")
    print("[PROGRAMACION DE SALIDAS]")
    print(f"* Pierre arranca en el minuto: {plan['espera_pierre']}")
    if plan["espera_amelie"] > 0:
        print(
            f"* Amelie arranca en el minuto: {plan['espera_amelie']} "
            f"(Debe esperar {plan['espera_amelie']} minutos en su estacion de origen)"
        )
    else:
        print(f"* Amelie arranca en el minuto: {plan['espera_amelie']}")

    if plan["espera_pierre"] > 0:
        print(
            f"  (Pierre espera {plan['espera_pierre']} minutos en su estacion de origen)"
        )

    print(
        f"[RUTA DE PIERRE (Tiempo total de viaje: {plan['viaje_pierre']} min)]"
    )
    for e in plan["eventos_pierre"]:
        print(f"Minuto {e['minuto']}: Estacion {e['estacion']} ({e['detalle']})")

    print(
        f"[RUTA DE AMELIE (Tiempo total de viaje: {plan['viaje_amelie']} min)]"
    )
    for e in plan["eventos_amelie"]:
        print(f"Minuto {e['minuto']}: Estacion {e['estacion']} ({e['detalle']})")

    if plan["llegada_pierre"] == plan["llegada_amelie"]:
        print(
            f"Resultado de Sincronizacion: EXITO. "
            f"Llegada simultanea en el minuto {plan['t_max']}."
        )
    else:
        print("Resultado de Sincronizacion: FALLO. Llegadas distintas.")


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

    plan = sincronizar(
        costo_p,
        pasos_p,
        m["origen_pierre"],
        costo_a,
        pasos_a,
        m["origen_amelie"],
    )
    mostrar_plan(plan)
