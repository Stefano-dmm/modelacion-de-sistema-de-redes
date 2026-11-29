from lector import leer_input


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


def mostrar_grafo(red):
    print("=== LISTA DE ADYACENCIA ===")
    print("(por cada estacion: a donde puedes ir, en cuanto tiempo y por que linea)")
    print()
    for estacion in sorted(red["grafo"]):
        vecinos = red["grafo"][estacion]
        if not vecinos:
            print(f"  Estacion {estacion}: (sin salidas)")
            continue
        print(f"  Estacion {estacion}:")
        for destino, tiempo, linea in vecinos:
            print(f"    -> {destino}  ({tiempo} min, {linea})")
    print()
    print("Transbordo interno (minutos al cambiar de linea):")
    for estacion, tiempo in sorted(red["transbordo"].items()):
        print(f"  Estacion {estacion}: {tiempo} min")


if __name__ == "__main__":
    datos = leer_input("input.txt")
    red = construir_grafo(datos)
    mostrar_grafo(red)
