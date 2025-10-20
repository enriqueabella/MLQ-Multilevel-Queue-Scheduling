"""
Simulador del algoritmo Multilevel Queue (MLQ)
----------------------------------------------
Implementa tres colas con diferentes políticas:
  • Cola 1 → Round Robin (quantum = 3)
  • Cola 2 → Round Robin (quantum = 5)
  • Cola 3 → First Come First Served (FCFS)

Cada proceso se asigna a una cola según su nivel y
se ejecuta respetando la prioridad interna (5 > 1).

Autor: [Tu nombre]
Materia: Sistemas Operativos
Fecha: [fecha actual]
"""

# -------------------------------------------------------
# Clase: Proceso
# Representa un proceso con sus atributos y métricas
# -------------------------------------------------------
class Proceso:
    def __init__(self, etiqueta, bt, at, q, pr):
        self.et = etiqueta         # Etiqueta (A, B, C…)
        self.bt = int(bt)          # Burst Time (tiempo total de CPU)
        self.at = int(at)          # Arrival Time (tiempo de llegada)
        self.q = int(q)            # Número de cola
        self.pr = int(pr)          # Prioridad (5 > 1)
        self.restante = int(bt)    # Tiempo restante (para RR)
        # Inicialización de métricas
        self.ct = 0  # Completion Time
        self.wt = 0  # Waiting Time
        self.rt = 0  # Response Time
        self.tat = 0 # Turnaround Time
        self.iniciado = False      # Marca si ya fue ejecutado

# -------------------------------------------------------
# Clase: MLQ
# Implementa la lógica del planificador multilevel queue
# -------------------------------------------------------
class MLQ:
    def __init__(self):
        # Definición de colas y sus políticas
        self.colas = {
            1: {"tipo": "RR", "quantum": 3},
            2: {"tipo": "RR", "quantum": 5},
            3: {"tipo": "FCFS"}
        }

    # ---------------------------------------------------
    # Lee un archivo .txt con la definición de procesos
    # ---------------------------------------------------
    def leer_archivo(self, nombre):
        procesos = []
        with open(nombre, "r") as f:
            for linea in f:
                if linea.startswith("#") or not linea.strip():
                    continue  # Ignorar comentarios y líneas vacías
                et, bt, at, q, pr = [x.strip() for x in linea.split(";")]
                procesos.append(Proceso(et, bt, at, q, pr))
        return procesos

    # ---------------------------------------------------
    # Algoritmo Round Robin (RR)
    # ---------------------------------------------------
    def rr(self, lista, quantum, tiempo):
        cola = lista.copy()
        while cola:
            p = cola.pop(0)
            if not p.iniciado:
                p.rt = max(0, tiempo - p.at)
                p.iniciado = True

            if p.restante > quantum:
                p.restante -= quantum
                tiempo += quantum
                cola.append(p)  # Se reencola al final
            else:
                tiempo += p.restante
                p.restante = 0
                p.ct = tiempo
                p.tat = p.ct - p.at
                p.wt = p.tat - p.bt
        return tiempo

    # ---------------------------------------------------
    # Algoritmo First Come First Served (FCFS)
    # ---------------------------------------------------
    def fcfs(self, lista, tiempo):
        for p in lista:
            if not p.iniciado:
                p.rt = max(0, tiempo - p.at)
                p.iniciado = True
            tiempo += p.bt
            p.ct = tiempo
            p.tat = p.ct - p.at
            p.wt = p.tat - p.bt
        return tiempo

    # ---------------------------------------------------
    # Ejecución del algoritmo MLQ completo
    # ---------------------------------------------------
    def ejecutar(self, procesos):
        tiempo = 0
        for q in [1, 2, 3]:
            # Filtra los procesos de la cola y los ordena por prioridad (5 > 1)
            lista = sorted(
                [p for p in procesos if p.q == q],
                key=lambda p: p.pr,
                reverse=True
            )

            if not lista:
                continue

            tipo = self.colas[q]["tipo"]
            print(f"\n▶ Ejecutando Cola {q} ({tipo}) con {len(lista)} procesos...")

            if tipo == "RR":
                tiempo = self.rr(lista, self.colas[q]["quantum"], tiempo)
            else:
                tiempo = self.fcfs(lista, tiempo)

        return procesos

    # ---------------------------------------------------
    # Guarda los resultados en un archivo de salida
    # ---------------------------------------------------
    def guardar_resultados(self, nombre, lista):
        wt_prom = sum(p.wt for p in lista) / len(lista)
        ct_prom = sum(p.ct for p in lista) / len(lista)
        rt_prom = sum(p.rt for p in lista) / len(lista)
        tat_prom = sum(p.tat for p in lista) / len(lista)

        salida = "Resultado del archivo " + nombre
        with open(salida, "w") as f:
            f.write("# etiqueta; BT; AT; Q; Pr; WT; CT; RT; TAT\n")
            for p in lista:
                f.write(f"{p.et};{p.bt};{p.at};{p.q};{p.pr};{p.wt};{p.ct};{p.rt};{p.tat}\n")
            f.write(f"WT={wt_prom:.1f}; CT={ct_prom:.1f}; RT={rt_prom:.1f}; TAT={tat_prom:.1f};\n")

        print(f"\n✅ Archivo generado: {salida}")
        print(f"Promedios -> WT={wt_prom:.1f}, CT={ct_prom:.1f}, RT={rt_prom:.1f}, TAT={tat_prom:.1f}")

# -------------------------------------------------------
# Bloque principal de ejecución
# -------------------------------------------------------
if __name__ == "__main__":
    print("=== Simulador MLQ (Multilevel Queue Scheduling) ===")
    mlq = MLQ()
    archivo = input("Ingrese el nombre del archivo (ej: mlq001.txt): ").strip()
    procesos = mlq.leer_archivo(archivo)
    resultado = mlq.ejecutar(procesos)
    mlq.guardar_resultados(archivo, resultado)
