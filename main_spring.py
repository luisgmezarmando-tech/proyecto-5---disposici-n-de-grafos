import random
import math
import pygame
from grafos import (
    grafoMalla,
    grafoErdosRenyi,
    grafoGilbert,
    grafoGeografico,
    grafoBarabasiAlbert,
    grafoDorogovtsevMendes,
)


def spring(grafo, titulo="Spring Layout (Eades 1984)", c1=2.0, c2=55.0, c3=350.0, c4=0.15, max_iter=350):
    """
    Calcula la disposición del grafo mediante el algoritmo de resortes de P. Eades (1984)
    optimizado a O(m + n) por iteración mediante rejilla espacial y lo visualiza en Pygame.
    """
    pygame.init()
    ANCHO, ALTO = 1280, 800
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption(titulo)
    reloj = pygame.time.Clock()
    fuente = pygame.font.SysFont("Consolas", 16)

    nodos = list(grafo.nodos.values())
    aristas = [a for a in grafo.aristas if a.origen != a.destino]

    adyacentes = set()
    for a in aristas:
        adyacentes.add((a.origen.id, a.destino.id))
        adyacentes.add((a.destino.id, a.origen.id))

    margen = 80
    def inicializar_posiciones():
        for nodo in nodos:
            nodo.x = random.uniform(margen, ANCHO - margen)
            nodo.y = random.uniform(margen, ALTO - margen)

    inicializar_posiciones()

    radio_repulsion = c2 * 2.5
    tam_celda = max(1, int(radio_repulsion))
    radio_rep_sq = radio_repulsion * radio_repulsion

    iteracion = 0
    pausado = False
    ejecutando = True

    while ejecutando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    pausado = not pausado
                elif evento.key == pygame.K_r:
                    iteracion = 0
                    inicializar_posiciones()
                elif evento.key == pygame.K_s:
                    nombre_img = titulo.replace(" ", "_").replace("(", "").replace(")", "") + ".png"
                    pygame.image.save(pantalla, nombre_img)
                    print(f"Captura guardada: {nombre_img}")

        if not pausado and iteracion < max_iter:
            fuerzas = {nodo.id: [0.0, 0.0] for nodo in nodos}

            # 1. REPULSIÓN O(n): Indexación espacial en celdas
            grid = {}
            for nodo in nodos:
                cx = int(nodo.x // tam_celda)
                cy = int(nodo.y // tam_celda)
                grid.setdefault((cx, cy), []).append(nodo)

            for (cx, cy), celda_nodos in grid.items():
                vecinos_celda = []
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        vecinos_celda.extend(grid.get((cx + dx, cy + dy), []))

                for u in celda_nodos:
                    fx_u, fy_u = 0.0, 0.0
                    for v in vecinos_celda:
                        if u.id == v.id or (u.id, v.id) in adyacentes:
                            continue
                        rx = u.x - v.x
                        ry = u.y - v.y
                        dist_sq = rx * rx + ry * ry
                        if 0.01 < dist_sq < radio_rep_sq:
                            dist = math.sqrt(dist_sq)
                            f_rep = c3 / math.sqrt(dist)
                            fx_u += (rx / dist) * f_rep
                            fy_u += (ry / dist) * f_rep
                    fuerzas[u.id][0] += fx_u
                    fuerzas[u.id][1] += fy_u

            # 2. ATRACCIÓN O(m): Resortes logarítmicos de Eades
            for a in aristas:
                u, v = a.origen, a.destino
                dx = v.x - u.x
                dy = v.y - u.y
                dist = math.hypot(dx, dy) + 1e-4
                f_atr = c1 * math.log(dist / c2)
                fx = (dx / dist) * f_atr
                fy = (dy / dist) * f_atr
                fuerzas[u.id][0] += fx
                fuerzas[u.id][1] += fy
                fuerzas[v.id][0] -= fx
                fuerzas[v.id][1] -= fy

            # 3. DESPLAZAMIENTO: c4 * fuerza
            max_paso = 15.0
            for nodo in nodos:
                dx = c4 * fuerzas[nodo.id][0]
                dy = c4 * fuerzas[nodo.id][1]
                mag = math.hypot(dx, dy)
                if mag > max_paso:
                    dx = (dx / mag) * max_paso
                    dy = (dy / mag) * max_paso

                nodo.x = max(40.0, min(ANCHO - 40.0, nodo.x + dx))
                nodo.y = max(55.0, min(ALTO - 40.0, nodo.y + dy))

            iteracion += 1

        # --- DIBUJO EN PYGAME ---
        pantalla.fill((18, 20, 26))

        for a in aristas:
            pygame.draw.line(
                pantalla,
                (85, 100, 125),
                (int(a.origen.x), int(a.origen.y)),
                (int(a.destino.x), int(a.destino.y)),
                1
            )

        radio_nodo = 5 if len(nodos) <= 150 else 3
        for nodo in nodos:
            centro = (int(nodo.x), int(nodo.y))
            pygame.draw.circle(pantalla, (70, 195, 255), centro, radio_nodo)
            pygame.draw.circle(pantalla, (240, 248, 255), centro, radio_nodo, 1)

        estado = "ESTABILIZADO" if iteracion >= max_iter else ("PAUSA" if pausado else "SIMULANDO")
        hud = fuente.render(
            f"{titulo} | N={len(nodos)} M={len(aristas)} | Iter: {iteracion}/{max_iter} [{estado}] | [R] Reiniciar [S] Captura [ESPACIO] Pausa",
            True, (220, 225, 235)
        )
        pantalla.blit(hud, (15, 15))

        pygame.display.flip()
        reloj.tick(60)

    pygame.quit()


PARAMS_100 = dict(c1=2.2, c2=65.0, c3=350.0, c4=0.18, max_iter=300)
PARAMS_500 = dict(c1=2.0, c2=28.0, c3=140.0, c4=0.15, max_iter=400)

if __name__ == "__main__":
    # --- 1. MALLA ---
    #g = grafoMalla(10, 10)
    #spring(g, "Malla_100_nodos", **PARAMS_100)

    #g = grafoMalla(25, 20)
    #spring(g, "Malla_500_nodos", **PARAMS_500)

    # --- 2. ERDOS-RENYI ---
    #g = grafoErdosRenyi(100, 180)
    #spring(g, "ErdosRenyi_100_nodos", **PARAMS_100)

    #g = grafoErdosRenyi(500, 800)
    #spring(g, "ErdosRenyi_500_nodos", **PARAMS_500)

    # --- 3. GILBERT ---
    #g = grafoGilbert(100, 0.035)
    #spring(g, "Gilbert_100_nodos", **PARAMS_100)

    #g = grafoGilbert(500, 0.007)
    #spring(g, "Gilbert_500_nodos", **PARAMS_500)

    # --- 4. GEOGRAFICO SIMPLE ---
    #g = grafoGeografico(100, 0.18)
    #spring(g, "Geografico_100_nodos", **PARAMS_100)

    #g = grafoGeografico(500, 0.08)
    #spring(g, "Geografico_500_nodos", **PARAMS_500)

    # --- 5. BARABASI-ALBERT ---
    #g = grafoBarabasiAlbert(100, 2)
    #spring(g, "BarabasiAlbert_100_nodos", **PARAMS_100)

    #g = grafoBarabasiAlbert(500, 2)
    #spring(g, "BarabasiAlbert_500_nodos", **PARAMS_500)

    # --- 6. DOROGOVTSEV-MENDES ---
    #g = grafoDorogovtsevMendes(100)
    #spring(g, "DorogovtsevMendes_100_nodos", **PARAMS_100)

    g = grafoDorogovtsevMendes(500)
    spring(g, "DorogovtsevMendes_500_nodos", **PARAMS_500)
    