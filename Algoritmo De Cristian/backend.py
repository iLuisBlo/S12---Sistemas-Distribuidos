import time

# ============================================================
# BACKEND - Lógica del Algoritmo de Cristian
# ============================================================

class ServidorTiempo:
    """Representa el servidor maestro."""

    def obtener_hora_actual(self):
        return time.time()


class RelojCliente:
    """Representa el reloj del cliente con una desviación."""

    def __init__(self, desviacion_inicial):
        self.desviacion = desviacion_inicial

    def obtener_hora_local(self):
        return time.time() + self.desviacion


# ============================================================
# Instancias globales
# ============================================================

servidor_master = ServidorTiempo()

# El cliente inicia con un retraso de 8.40 segundos
cliente_nodo = RelojCliente(-8.40)