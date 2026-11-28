def _lineas_utiles(ruta):
    utiles = []
    with open(ruta, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.strip()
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

    return {
        "n_estaciones": n_estaciones,
        "n_tuneles": n_tuneles,
        "transbordo": transbordo,
        "tuneles": tuneles,
        "mision": mision,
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


if __name__ == "__main__":
    datos = leer_input("input.txt")
    mostrar_datos(datos)
