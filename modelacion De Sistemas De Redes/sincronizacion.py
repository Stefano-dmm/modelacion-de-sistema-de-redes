from lector import leer_input
from grafo import construir_grafo
from caminos import camino_minimo, caminos_alternativos

# se hace un maximo de tiempo por encima de minimo que se busca un plan sin choques, para que el proyecto no siga probando para siempre
MARGEN_MINUTOS = 40


def tiempo_de_viaje(restricciones, linea, tiempo_base, minuto):
    """Minutos reales de un tunel: el doble si su linea tiene DOBLE en ese minuto."""
    if restricciones:
        for l, inicio, fin in restricciones["dobles"]:
            if l == linea and inicio <= minuto <= fin:
                return 2 * tiempo_base
    return tiempo_base


def transbordo_prohibido(restricciones, linea_actual, linea_nueva, minuto):
    """True si en ese minuto no se puede cambiar de linea_actual a linea_nueva."""
    if restricciones:
        for l, inicio, fin in restricciones["sin_transbordo"]:
            if l in (linea_actual, linea_nueva) and inicio <= minuto <= fin:
                return True
    return False


def construir_timeline(origen, pasos, minuto_arranque, restricciones=None):
    """
       Arma la linea de tiempo de cada uno de los 2 personajes, devolviendo eventos, minuto de llegada y ocupacion
       
    """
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
            return None, None, None  # esta ruta no sirve saliendo a esta hora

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
    """Arma el plan con las rutas y los minutos de salida dados."""
    eventos_p, llegada_p, ocup_p = construir_timeline(origen_p, pasos_p, espera_p, restricciones)
    eventos_a, llegada_a, ocup_a = construir_timeline(origen_a, pasos_a, espera_a, restricciones)
    if llegada_p is None or llegada_a is None:
        return None  # alguna ruta exige un transbordo prohibido a esa hora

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
    """
    Devuelve None si Pierre y Amelie nunca coinciden, o un texto con el primer choque encontrado, se ve choque de estacion y choque en tunel 

    """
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
    """
    Para cada ruta y cada minuto de salida posible, calcula en que minuto llega. Devuelve un diccionario: minuto de llegada -> [(pasos, salida)].
    """
    por_llegada = {}
    for _, pasos in rutas:
        for salida in range(0, t_tope + 1):
            _, llegada, _ = construir_timeline(origen, pasos, salida, restricciones)
            if llegada is not None and llegada <= t_tope:
                por_llegada.setdefault(llegada, []).append((pasos, salida))
    return por_llegada


def planificar(red):
    """
    Busca el plan sincronizado sin choques con el menor tiempo maximo, use Dijkstra.

    Devuelve plan e info para el reporte
    """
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

    # Primer intento: las dos rutas minimas sincronizadas. Sirve si respetan
    # las restricciones, llegan juntas en t_min y no chocan.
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


def mostrar_plan(plan, info=None, ruta_salida="output.txt"):
    """
    Arma el reporte del plan, lo muestra en pantalla y lo guarda en ruta_salida output.txt
    """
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


def guardar_reporte(lineas, ruta_salida):
    #Muestra el reporte en pantalla y lo guarda en el archivo de salida.
    texto = "\n".join(lineas) + "\n"
    print(texto, end="")
    with open(ruta_salida, "w", encoding="utf-8") as archivo:
        archivo.write(texto)


if __name__ == "__main__":
    datos = leer_input("input.txt")
    red = construir_grafo(datos)
    m = red["mision"]

    plan, info = planificar(red)
    if info.get("choque_rutas_minimas"):
        print(f"(Las rutas minimas chocaban en {info['choque_rutas_minimas']}; "
              f"se busco otra combinacion)")
    if info.get("restricciones_afectan_minimas"):
        print("(Las restricciones de lineas afectan a las rutas minimas; "
              "se busco otra combinacion)")
    mostrar_plan(plan, info, "output.txt")
