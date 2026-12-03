import random
import math
import pygame 





class Nodo:
    def __init__(self, id_nodo, x=0.0, y=0.0):
        self.id = id_nodo
        # x e y serán cruciales más adelante para el modelo geográfico
        self.x = x
        self.y = y

    def __str__(self):
        return str(self.id)


class Arista:
    def __init__(self, origen, destino, dirigido=False):
        self.origen = origen
        self.destino = destino
        self.dirigido = dirigido

    def __str__(self):
        conector = "->" if self.dirigido else "--"
        return f"{self.origen.id} {conector} {self.destino.id}"


class Grafo:
    def __init__(self, dirigido=False):
        self.nodos = {}  # Diccionario para buscar nodos rápidamente por su ID
        self.aristas = []
        self.dirigido = dirigido

    def agregar_nodo(self, id_nodo, x=0.0, y=0.0):
        if id_nodo not in self.nodos:
            self.nodos[id_nodo] = Nodo(id_nodo, x, y)

    def agregar_arista(self, id_origen, id_destino):
        # Si los nodos no existen, los creamos automáticamente
        if id_origen not in self.nodos:
            self.agregar_nodo(id_origen)
        if id_destino not in self.nodos:
            self.agregar_nodo(id_destino)
            
        nodo_origen = self.nodos[id_origen]
        nodo_destino = self.nodos[id_destino]
        
        self.aristas.append(Arista(nodo_origen, nodo_destino, self.dirigido))

    def guardar_graphviz(self, nombre_archivo):
        tipo_grafo = "digraph" if self.dirigido else "graph"
        conector = "->" if self.dirigido else "--"
        
        with open(nombre_archivo, 'w') as f:
            f.write(f"{tipo_grafo} G {{\n")
            for arista in self.aristas:
                f.write(f"    {arista.origen.id} {conector} {arista.destino.id};\n")
            f.write("}\n")
import random

def grafoMalla(m, n, dirigido=False):
    """
    Genera grafo de malla
    :param m: número de columnas (> 1)
    :param n: número de filas (> 1)
    :param dirigido: el grafo es dirigido?
    :return: grafo generado
    """
    g = Grafo(dirigido)
    
    # Generamos todos los nodos con un identificador claro (ej. n_0_0)
    for i in range(m):
        for j in range(n):
            g.agregar_nodo(f"n_{i}_{j}")
            
    # Generamos las aristas conectando con el vecino derecho y el vecino inferior
    for i in range(m):
        for j in range(n):
            origen = f"n_{i}_{j}"
            # Conexión en el eje X (columnas)
            if i < m - 1:
                destino_x = f"n_{i+1}_{j}"
                g.agregar_arista(origen, destino_x)
            # Conexión en el eje Y (filas)
            if j < n - 1:
                destino_y = f"n_{i}_{j+1}"
                g.agregar_arista(origen, destino_y)
                
    return g

def grafoErdosRenyi(n, m, dirigido=False):
    """
    Genera grafo aleatorio con el modelo Erdos-Renyi
    :param n: número de nodos (> 0)
    :param m: número de aristas (>= n-1)
    :param dirigido: el grafo es dirigido?
    :return: grafo generado
    """
    g = Grafo(dirigido)
    
    # Creamos los n nodos
    for i in range(n):
        g.agregar_nodo(str(i))
        
    aristas_creadas = set()
    
    while len(aristas_creadas) < m:
        u = random.randint(0, n - 1)
        v = random.randint(0, n - 1)
        
        # Evitamos bucles (aristas de un nodo a sí mismo)
        if u != v:
            # Si no es dirigido, ordenamos los nodos para evitar duplicados lógicos
            if not dirigido:
                arista = tuple(sorted([u, v]))
            else:
                arista = (u, v)
                
            # Solo agregamos la arista si no existe previamente
            if arista not in aristas_creadas:
                aristas_creadas.add(arista)
                g.agregar_arista(str(u), str(v))
                
    return g

def grafoGilbert(n, p, dirigido=False):
    """
    Genera grafo aleatorio con el modelo Gilbert
    :param n: número de nodos (> 0)
    :param p: probabilidad de crear una arista (0, 1)
    :param dirigido: el grafo es dirigido?
    :return: grafo generado
    """
    g = Grafo(dirigido)
    for i in range(n):
        g.agregar_nodo(str(i))
        
    for u in range(n):
        for v in range(n):
            # Para evitar bucles y aristas duplicadas en grafos no dirigidos
            if u != v and (dirigido or u < v):
                # Genera un flotante entre 0.0 y 1.0. Si es menor que p, se crea arista
                if random.random() < p:
                    g.agregar_arista(str(u), str(v))
    return g

def grafoGeografico(n, r, dirigido=False):
    """
    Genera grafo aleatorio con el modelo geográfico simple
    :param n: número de nodos (> 0)
    :param r: distancia máxima para crear una arista (0, 1)
    :param dirigido: el grafo es dirigido?
    :return: grafo generado
    """
    g = Grafo(dirigido)
    
    # Colocamos n nodos con coordenadas aleatorias uniformes entre 0 y 1
    for i in range(n):
        g.agregar_nodo(str(i), x=random.random(), y=random.random())
        
    # Convertimos los valores del diccionario a una lista para indexarlos fácilmente
    nodos_lista = list(g.nodos.values())
    
    for i in range(n):
        for j in range(i + 1, n):
            nodo1 = nodos_lista[i]
            nodo2 = nodos_lista[j]
            
            # Cálculo de la distancia euclidiana
            distancia = math.sqrt((nodo1.x - nodo2.x)**2 + (nodo1.y - nodo2.y)**2)
            
            if distancia <= r:
                g.agregar_arista(nodo1.id, nodo2.id)
                # Si es dirigido bidireccionalmente por proximidad, agregamos la inversa
                if dirigido:
                    g.agregar_arista(nodo2.id, nodo1.id)
                    
    return g

def grafoBarabasiAlbert(n, d, dirigido=False):
    """
    Genera grafo aleatorio con el modelo Barabasi-Albert
    :param n: número de nodos (> 0)
    :param d: grado máximo esperado por cada nodo (> 1)
    :param dirigido: el grafo es dirigido?
    :return: grafo generado
    """
    g = Grafo(dirigido)
    
    # 1. Los primeros d vértices se conectan todos a todos
    for i in range(d):
        g.agregar_nodo(str(i))
        
    for i in range(d):
        for j in range(i + 1, d):
            g.agregar_arista(str(i), str(j))
            if dirigido:
                g.agregar_arista(str(j), str(i))
                
    # Lista auxiliar para elegir por probabilidad basada en el grado
    grados = []
    for arista in g.aristas:
        grados.append(arista.origen.id)
        grados.append(arista.destino.id)
        
    # 2. Agregar el resto de los nodos uno por uno
    for i in range(d, n):
        nodo_nuevo = str(i)
        g.agregar_nodo(nodo_nuevo)
        
        objetivos = set()
        # Elegir d vértices distintos según la preferencia
        while len(objetivos) < d and len(grados) > 0:
            candidato = random.choice(grados)
            if candidato != nodo_nuevo:
                objetivos.add(candidato)
                
        # Conectar el nuevo nodo a los objetivos elegidos
        for obj in objetivos:
            g.agregar_arista(nodo_nuevo, obj)
            # Actualizamos la bolsa de grados para los siguientes ciclos
            grados.append(nodo_nuevo)
            grados.append(obj)
            
    return g

def grafoDorogovtsevMendes(n, dirigido=False):
    """
    Genera grafo aleatorio con el modelo Dorogovtsev-Mendes
    :param n: número de nodos (≥ 3)
    :param dirigido: el grafo es dirigido?
    :return: grafo generado
    """
    g = Grafo(dirigido)
    
    # 1. Crear 3 nodos iniciales y formar un triángulo
    for i in range(3):
        g.agregar_nodo(str(i))
        
    g.agregar_arista("0", "1")
    g.agregar_arista("1", "2")
    g.agregar_arista("2", "0")
    
    # 2. Para cada nodo adicional, seleccionar una arista al azar
    for i in range(3, n):
        nodo_nuevo = str(i)
        g.agregar_nodo(nodo_nuevo)
        
        arista_elegida = random.choice(g.aristas)
        
        # Conectar el nodo nuevo a los extremos de la arista seleccionada
        g.agregar_arista(nodo_nuevo, arista_elegida.origen.id)
        g.agregar_arista(nodo_nuevo, arista_elegida.destino.id)
        
    return g