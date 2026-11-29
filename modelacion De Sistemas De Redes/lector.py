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
    #   DOBLE linea [minuto_inicio minuto_fin] -> la linea tarda el doble
    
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


def mostrar_datos(datos):
    print("=== DATOS LEIDOS DE input.txt ===")
    print(f"Estaciones: {datos['n_estaciones']}")
    print(f"Tuneles:    {datos['n_tuneles']}")
    print()
    print("Tiempos de transbordo por estacion:")
    for estacion, tiempo in sorted(datos["transbordo"].items()):
        print(f"  Estacion {estacion}: {tiempo} min")
    print()
    print("Tuneles (aristas dirigidas):")
    for t in datos["tuneles"]:
        print(
            f"  {t['origen']} -> {t['destino']} | "
            f"{t['tiempo']} min | linea {t['linea']}"
        )
    print()
    m = datos["mision"]
    print("Mision:")
    print(f"  Pierre:  origen {m['origen_pierre']} -> D1 {m['destino_pierre']}")
    print(f"  Amelie:  origen {m['origen_amelie']} -> D2 {m['destino_amelie']}")
    print()
    r = datos["restricciones"]
    print("Restricciones:")
    if not r["dobles"] and not r["sin_transbordo"]:
        print("  (ninguna)")
    for linea, inicio, fin in r["dobles"]:
        print(f"  Linea {linea} tarda el doble entre los minutos {inicio} y {fin}")
    for linea, inicio, fin in r["sin_transbordo"]:
        print(f"  Sin transbordos con la linea {linea} entre los minutos {inicio} y {fin}")


if __name__ == "__main__":
    datos = leer_input("input.txt")
    mostrar_datos(datos)
