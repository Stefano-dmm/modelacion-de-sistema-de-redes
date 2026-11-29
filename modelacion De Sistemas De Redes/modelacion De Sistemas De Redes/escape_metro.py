import heapq


MARGEN_MINUTOS = 40
MAX_RUTAS = 500


def _lineas_utiles(ruta):
    utiles = []
    with open(ruta, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.split("#")[0].strip()
            if not linea:
                continue
            if linea.startswith("#"):
                continue
            utiles.append(linea)
    return utiles


def leer_input(ruta="input.txt"):
    lineas = _lineas_utiles(ruta)

    partes = lineas[0].split()
    n_estaciones = int(partes[0])
    n_tuneles = int(partes[1])

    i = 1

    transbordo = {}
    for _ in range(n_estaciones):
        partes = lineas[i].split()
        estacion = int(partes[0])
        tiempo = int(partes[1])
        transbordo[estacion] = tiempo
        i += 1

    tuneles = []
    for _ in range(n_tuneles):
        partes = lineas[i].split()
        origen = int(partes[0])
        destino = int(partes[1])
        tiempo_viaje = int(partes[2])
        linea = partes[3]
        tuneles.append(
            {
                "origen": origen,
                "destino": destino,
                "tiempo": tiempo_viaje,
                "linea": linea,
            }
        )
        i += 1

    partes = lineas[i].split()
    mision = {
        "origen_pierre": int(partes[0]),
        "origen_amelie": int(partes[1]),
        "destino_pierre": int(partes[2]),
        "destino_amelie": int(partes[3]),
    }
    i += 1

    # Restricciones opcionales despues de la mision:
    #   DOBLE linea [minuto_inicio minuto_fin]
    #   SIN_TRANSBORDO linea minuto_inicio minuto_fin
    restricciones = {"dobles": [], "sin_transbordo": []}
    while i < len(lineas):
        partes = lineas[i].split()
        tipo = partes[0].upper()
        if tipo == "DOBLE":
            if len(partes) >= 4:
                inicio, fin = int(partes[2]), int(partes[3])
            else:
                inicio, fin = 0, float("inf")
            restricciones["dobles"].append((partes[1], inicio, fin))
        elif tipo == "SIN_TRANSBORDO":
            restricciones["sin_transbordo"].append(
                (partes[1], int(partes[2]), int(partes[3]))
            )
        else:
            raise ValueError(f"Restriccion desconocida en input.txt: {lineas[i]}")
        i += 1

    return {
        "n_estaciones": n_estaciones,
        "n_tuneles": n_tuneles,
        "transbordo": transbordo,
        "tuneles": tuneles,
        "mision": mision,
        "restricciones": restricciones,
    }


def construir_grafo(datos):
    grafo = {}
    for estacion in datos["transbordo"]:
        grafo[estacion] = []

    for t in datos["tuneles"]:
        origen = t["origen"]
        destino = t["destino"]
        tiempo = t["tiempo"]
        linea = t["linea"]

        if origen not in grafo:
            grafo[origen] = []
        if destino not in grafo:
            grafo[destino] = []

        grafo[origen].append((destino, tiempo, linea))

    return {
        "grafo": grafo,
        "transbordo": datos["transbordo"],
        "mision": datos["mision"],
        "restricciones": datos["restricciones"],
        "n_estaciones": datos["n_estaciones"],
        "n_tuneles": datos["n_tuneles"],
    }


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


def caminos_alternativos(red, origen, destino, limite):
    grafo = red["grafo"]
    transbordo = red["transbordo"]

    rutas = []
    pasos = []
    visitadas = {origen}

    def explorar(estacion, linea, costo):
        if len(rutas) >= MAX_RUTAS:
            return
        if estacion == destino:
            rutas.append((costo, list(pasos)))
            return

        for vecino, tiempo_viaje, linea_arista in grafo.get(estacion, []):
            if vecino in visitadas:
                continue

            extra = 0
            if linea is not None and linea != linea_arista:
                extra = transbordo.get(estacion, 0)

            nuevo_costo = costo + extra + tiempo_viaje
            if nuevo_costo > limite:
                continue

            visitadas.add(vecino)
            pasos.append(
                {
                    "desde": estacion,
                    "hasta": vecino,
                    "linea": linea_arista,
                    "tiempo_viaje": tiempo_viaje,
                    "transbordo": extra,
                    "linea_previa": linea,
                }
            )
            explorar(vecino, linea_arista, nuevo_costo)
            pasos.pop()
            visitadas.remove(vecino)

    explorar(origen, None, 0)
    rutas.sort(key=lambda r: r[0])
    return rutas


def tiempo_de_viaje(restricciones, linea, tiempo_base, minuto):
    if restricciones:
        for l, inicio, fin in restricciones["dobles"]:
            if l == linea and inicio <= minuto <= fin:
                return 2 * tiempo_base
    return tiempo_base


def transbordo_prohibido(restricciones, linea_actual, linea_nueva, minuto):
    if restricciones:
        for l, inicio, fin in restricciones["sin_transbordo"]:
            if l in (linea_actual, linea_nueva) and inicio <= minuto <= fin:
                return True
    return False


def construir_timeline(origen, pasos, minuto_arranque, restricciones=None):
    eventos = []
    tiempo = minuto_arranque
    ocupacion = {"estaciones": [], "tuneles": []}
    llegada_a_estacion = 0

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
        cambia_linea = p["linea_previa"] is not None and p["linea_previa"] != p["linea"]
        if cambia_linea and transbordo_prohibido(
            restricciones, p["linea_previa"], p["linea"], tiempo
        ):
            return None, None, None

        if p["transbordo"] > 0:
            tiempo += p["transbordo"]
            eventos.append(
                {
                    "minuto": tiempo,
                    "estacion": p["desde"],
                    "detalle": f"Termina Transbordo a {p['linea']}",
                }
            )

        viaje = tiempo_de_viaje(restricciones, p["linea"], p["tiempo_viaje"], tiempo)

        ocupacion["estaciones"].append((p["desde"], llegada_a_estacion, tiempo))
        ocupacion["tuneles"].append(
            (p["desde"], p["hasta"], tiempo, tiempo + viaje)
        )

        tiempo += viaje
        llegada_a_estacion = tiempo
        detalle = f"Viaje {p['linea']}"
        if viaje != p["tiempo_viaje"]:
            detalle += " (tiempo doble)"
        eventos.append(
            {
                "minuto": tiempo,
                "estacion": p["hasta"],
                "detalle": detalle,
            }
        )

    destino = pasos[-1]["hasta"] if pasos else origen
    ocupacion["estaciones"].append((destino, tiempo, tiempo))

    return eventos, tiempo, ocupacion


def sincronizar(costo_p, pasos_p, origen_p, costo_a, pasos_a, origen_a, restricciones=None):
    if costo_p is None or costo_a is None:
        return None

    t_max = max(costo_p, costo_a)
    espera_p = t_max - costo_p
    espera_a = t_max - costo_a

    return armar_plan(origen_p, pasos_p, espera_p, origen_a, pasos_a, espera_a, restricciones)


def armar_plan(origen_p, pasos_p, espera_p, origen_a, pasos_a, espera_a, restricciones=None):
    eventos_p, llegada_p, ocup_p = construir_timeline(origen_p, pasos_p, espera_p, restricciones)
    eventos_a, llegada_a, ocup_a = construir_timeline(origen_a, pasos_a, espera_a, restricciones)
    if llegada_p is None or llegada_a is None:
        return None

    if eventos_p:
        eventos_p[-1]["detalle"] = "Destino Compuerta D1"
    if eventos_a:
        eventos_a[-1]["detalle"] = "Destino Compuerta D2"

    return {
        "t_max": max(llegada_p, llegada_a),
        "espera_pierre": espera_p,
        "espera_amelie": espera_a,
        "viaje_pierre": llegada_p - espera_p,
        "viaje_amelie": llegada_a - espera_a,
        "llegada_pierre": llegada_p,
        "llegada_amelie": llegada_a,
        "eventos_pierre": eventos_p,
        "eventos_amelie": eventos_a,
        "ocupacion_pierre": ocup_p,
        "ocupacion_amelie": ocup_a,
    }


def buscar_choque(plan):
    ocup_p = plan["ocupacion_pierre"]
    ocup_a = plan["ocupacion_amelie"]
    fin_p = plan["llegada_pierre"]
    fin_a = plan["llegada_amelie"]

    for est_p, ini_p, sal_p in ocup_p["estaciones"]:
        for est_a, ini_a, sal_a in ocup_a["estaciones"]:
            llegando_al_bunker = (ini_p == sal_p == fin_p) and (ini_a == sal_a == fin_a)
            if est_p == est_a and ini_p <= sal_a and ini_a <= sal_p and not llegando_al_bunker:
                return f"estacion {est_p} en el minuto {max(ini_p, ini_a)}"

    for u_p, v_p, ini_p, sal_p in ocup_p["tuneles"]:
        for u_a, v_a, ini_a, sal_a in ocup_a["tuneles"]:
            mismo_tunel = (u_p == u_a and v_p == v_a) or (u_p == v_a and v_p == u_a)
            if mismo_tunel and ini_p < sal_a and ini_a < sal_p:
                return f"tunel {u_p}-{v_p} entre los minutos {max(ini_p, ini_a)} y {min(sal_p, sal_a)}"

    return None


def horarios_por_llegada(origen, rutas, t_tope, restricciones=None):
    por_llegada = {}
    for _, pasos in rutas:
        for salida in range(0, t_tope + 1):
            _, llegada, _ = construir_timeline(origen, pasos, salida, restricciones)
            if llegada is not None and llegada <= t_tope:
                por_llegada.setdefault(llegada, []).append((pasos, salida))
    return por_llegada


def planificar(red):
    m = red["mision"]
    o_p, d_p = m["origen_pierre"], m["destino_pierre"]
    o_a, d_a = m["origen_amelie"], m["destino_amelie"]

    costo_p, pasos_p = camino_minimo(red, o_p, d_p)
    costo_a, pasos_a = camino_minimo(red, o_a, d_a)
    info = {"costo_min_pierre": costo_p, "costo_min_amelie": costo_a}

    if costo_p is None or costo_a is None:
        return None, info

    restricciones = red["restricciones"]
    t_min = max(costo_p, costo_a)

    plan = sincronizar(costo_p, pasos_p, o_p, costo_a, pasos_a, o_a, restricciones)
    if plan is None or plan["llegada_pierre"] != plan["llegada_amelie"] or plan["t_max"] != t_min:
        info["restricciones_afectan_minimas"] = True
    else:
        info["choque_rutas_minimas"] = buscar_choque(plan)
        if info["choque_rutas_minimas"] is None:
            return plan, info

    t_tope = t_min + MARGEN_MINUTOS
    rutas_p = caminos_alternativos(red, o_p, d_p, t_tope)
    rutas_a = caminos_alternativos(red, o_a, d_a, t_tope)
    info["rutas_evaluadas"] = (len(rutas_p), len(rutas_a))

    llegadas_p = horarios_por_llegada(o_p, rutas_p, t_tope, restricciones)
    llegadas_a = horarios_por_llegada(o_a, rutas_a, t_tope, restricciones)

    for t in range(t_min, t_tope + 1):
        mejor = None
        for ruta_p, salida_p in llegadas_p.get(t, []):
            for ruta_a, salida_a in llegadas_a.get(t, []):
                candidato = armar_plan(o_p, ruta_p, salida_p, o_a, ruta_a, salida_a, restricciones)
                if candidato is not None and buscar_choque(candidato) is None:
                    viaje = candidato["viaje_pierre"] + candidato["viaje_amelie"]
                    if mejor is None or viaje < mejor[0]:
                        mejor = (viaje, candidato)
        if mejor is not None:
            return mejor[1], info

    return None, info


def guardar_reporte(lineas, ruta_salida):
    texto = "\n".join(lineas) + "\n"
    print(texto, end="")
    with open(ruta_salida, "w", encoding="utf-8") as archivo:
        archivo.write(texto)


def mostrar_plan(plan, info=None, ruta_salida="output.txt"):
    lineas = []

    def escribir(texto=""):
        lineas.append(texto)

    if plan is None:
        escribir("=== PLAN DE ESCAPE CONFIGURADO ===")
        info = info or {}
        if info.get("costo_min_pierre") is None:
            escribir("Pierre no tiene ningun camino hasta la compuerta D1.")
        if info.get("costo_min_amelie") is None:
            escribir("Amelie no tiene ningun camino hasta la compuerta D2.")
        if info.get("costo_min_pierre") is not None and info.get("costo_min_amelie") is not None:
            escribir(
                f"No se encontro un plan sin choques que respete las restricciones hasta {MARGEN_MINUTOS} "
                f"minutos por encima del minimo."
            )
        escribir("Resultado de Sincronizacion: FRACASO.")
        guardar_reporte(lineas, ruta_salida)
        return

    escribir("=== PLAN DE ESCAPE CONFIGURADO ===")
    escribir(f"Tiempo Total de la Operacion: {plan['t_max']} minutos")
    escribir("[PROGRAMACION DE SALIDAS]")
    escribir(f"* Pierre arranca en el minuto: {plan['espera_pierre']}")
    if plan["espera_amelie"] > 0:
        escribir(
            f"* Amelie arranca en el minuto: {plan['espera_amelie']} "
            f"(Debe esperar {plan['espera_amelie']} minutos en su estacion de origen)"
        )
    else:
        escribir(f"* Amelie arranca en el minuto: {plan['espera_amelie']}")

    if plan["espera_pierre"] > 0:
        escribir(
            f"  (Pierre espera {plan['espera_pierre']} minutos en su estacion de origen)"
        )

    escribir(
        f"[RUTA DE PIERRE (Tiempo total de viaje: {plan['viaje_pierre']} min)]"
    )
    for e in plan["eventos_pierre"]:
        escribir(f"Minuto {e['minuto']}: Estacion {e['estacion']} ({e['detalle']})")

    escribir(
        f"[RUTA DE AMELIE (Tiempo total de viaje: {plan['viaje_amelie']} min)]"
    )
    for e in plan["eventos_amelie"]:
        escribir(f"Minuto {e['minuto']}: Estacion {e['estacion']} ({e['detalle']})")

    if plan["llegada_pierre"] == plan["llegada_amelie"]:
        escribir(
            f"Resultado de Sincronizacion: EXITO. "
            f"Llegada simultanea en el minuto {plan['t_max']}."
        )
    else:
        escribir("Resultado de Sincronizacion: FALLO. Llegadas distintas.")

    guardar_reporte(lineas, ruta_salida)


def main():
    datos = leer_input("input.txt")
    red = construir_grafo(datos)

    plan, info = planificar(red)
    if info.get("choque_rutas_minimas"):
        print(
            f"(Las rutas minimas chocaban en {info['choque_rutas_minimas']}; "
            f"se busco otra combinacion)"
        )
    if info.get("restricciones_afectan_minimas"):
        print(
            "(Las restricciones de lineas afectan a las rutas minimas; "
            "se busco otra combinacion)"
        )
    mostrar_plan(plan, info, "output.txt")


if __name__ == "__main__":
    main()
