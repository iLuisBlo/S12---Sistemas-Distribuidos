import threading
import time

from backend import servidor_master, cliente_nodo


class SimulacionCristian:

    def __init__(self, ui):
        self.ui = ui

    # ==========================================================
    # FORMATEAR HORA
    # ==========================================================
    def formatear_milisegundos(self, timestamp):
        lt = time.localtime(timestamp)
        ms = int((timestamp - int(timestamp)) * 1000)
        return f"{time.strftime('%H:%M:%S', lt)}.{ms:03d}"

    # ==========================================================
    # ACTUALIZAR RELOJES
    # ==========================================================
    def loop_actualizar_relojes_fisicos(self):

        ts_master = servidor_master.obtener_hora_actual()
        ts_cliente = cliente_nodo.obtener_hora_local()

        self.ui.lbl_clock_srv.config(
            text=self.formatear_milisegundos(ts_master)
        )

        self.ui.lbl_clock_cli.config(
            text=self.formatear_milisegundos(ts_cliente)
        )

        self.ui.root.after(
            30,
            self.loop_actualizar_relojes_fisicos
        )

    # ==========================================================
    # INICIAR HILO
    # ==========================================================
    def disparar_simulacion_hilo(self):

        self.ui.btn_iniciar.config(
            state="disabled",
            bg="#4B5563",
            text="SIMULACIÓN EN PROGRESO..."
        )

        threading.Thread(
            target=self.proceso_animacion_cristian,
            daemon=True
        ).start()

    # ==========================================================
    # ALGORITMO DE CRISTIAN
    # ==========================================================
    def proceso_animacion_cristian(self):

        # -------------------------
        # PASO 1
        # -------------------------

        t0_real = cliente_nodo.obtener_hora_local()
        t0_sistema = time.time()

        self.ui.lbl_m_t0.config(
            text=f"T0 (Envío Cliente) = {self.formatear_milisegundos(t0_real)}  [Paquete sale hacia el servidor]"
        )

        self.ui.lbl_estado_actual.config(
            text="[PASO 1]: El Cliente estampa su hora local actual (T0) en el paquete y lo envía al servidor."
        )

        self.ui.lbl_direccion_red.config(
            text="➡️ ENVIANDO SOLICITUD...",
            fg="#3B82F6"
        )

        self.ui.canvas_red.itemconfig(
            self.ui.nodo_visual,
            fill="#3B82F6"
        )

        for x in range(10, 500, 15):

            time.sleep(0.02)

            self.ui.canvas_red.coords(
                self.ui.nodo_visual,
                x,
                10,
                x + 20,
                30
            )

            self.ui.canvas_red.coords(
                self.ui.lbl_paquete_txt,
                x + 10,
                5
            )

            self.ui.canvas_red.itemconfig(
                self.ui.lbl_paquete_txt,
                text="REQ"
            )

        # -------------------------
        # PASO 2
        # -------------------------

        t_servidor_real = servidor_master.obtener_hora_actual()

        self.ui.lbl_m_tsv.config(
            text=f"T_srv (Hora Servidor) = {self.formatear_milisegundos(t_servidor_real)}  [Servidor procesa marca temporal]"
        )

        self.ui.lbl_estado_actual.config(
            text="[PASO 2]: El Servidor recibe la petición, registra su hora y responde."
        )

        self.ui.lbl_direccion_red.config(
            text="🔄 RESPONDIDA POR SERVIDOR",
            fg="#10B981"
        )

        self.ui.canvas_red.itemconfig(
            self.ui.nodo_visual,
            fill="#10B981"
        )

        time.sleep(0.5)

        for x in range(500, 970, 15):

            time.sleep(0.02)

            self.ui.canvas_red.coords(
                self.ui.nodo_visual,
                x,
                10,
                x + 20,
                30
            )

            self.ui.canvas_red.coords(
                self.ui.lbl_paquete_txt,
                x + 10,
                5
            )

            self.ui.canvas_red.itemconfig(
                self.ui.lbl_paquete_txt,
                text="RESP (T_srv)"
            )

        # ==========================================================
        # PASO 3: EL CLIENTE RECIBE LA RESPUESTA
        # ==========================================================

        t1_real = cliente_nodo.obtener_hora_local()
        t1_sistema = time.time()

        self.ui.lbl_m_t1.config(
            text=f"T1 (Retorno Cliente) = {self.formatear_milisegundos(t1_real)}  [Paquete recibido de vuelta]"
        )

        self.ui.lbl_direccion_red.config(
            text="📥 RESPUESTA RECIBIDA",
            fg="#6366F1"
        )

        self.ui.canvas_red.itemconfig(
            self.ui.nodo_visual,
            fill="#6366F1"
        )

        # ==========================================================
        # PASO 4: CÁLCULOS DEL ALGORITMO
        # ==========================================================

        self.ui.lbl_estado_actual.config(
            text="[PASO 3]: El cliente recibe el paquete, calcula el RTT y corrige su reloj usando el Algoritmo de Cristian."
        )

        # Tiempo de ida y vuelta
        rtt = t1_sistema - t0_sistema

        # Retardo estimado
        retardo_propagacion = rtt / 2

        # Hora ajustada
        hora_ajustada = t_servidor_real + retardo_propagacion

        self.ui.lbl_calc_rtt.config(
            text=f"1. Tiempo de Ida y Vuelta (RTT) = T1 - T0 = {rtt * 1000:.1f} milisegundos"
        )

        self.ui.lbl_calc_prop.config(
            text=f"2. Retardo Estimado de Red (Ida sola) = RTT / 2 = {retardo_propagacion * 1000:.1f} milisegundos"
        )

        self.ui.lbl_formula_final.config(
            text=f"Hora Real Ajustada = {self.formatear_milisegundos(t_servidor_real)} + {retardo_propagacion * 1000:.1f} ms"
        )

        # ==========================================================
        # SINCRONIZAR EL RELOJ DEL CLIENTE
        # ==========================================================

        desviacion_antigua = cliente_nodo.desviacion

        nueva_desviacion = hora_ajustada - time.time()

        cliente_nodo.desviacion = nueva_desviacion

        self.ui.lbl_resultado_final.config(
            text=f"¡Sincronizado! Reloj corregido de {desviacion_antigua:+.2f}s a {nueva_desviacion:+.4f}s de desfase."
        )

        self.ui.frame_cli.config(
            highlightbackground="#10B981",
            highlightthickness=2
        )

        self.ui.lbl_clock_cli.config(
            fg="#34D399"
        )

        # ==========================================================
        # RESTABLECER LA INTERFAZ
        # ==========================================================

        self.ui.btn_iniciar.config(
            state="normal",
            bg="#2563EB",
            text="🚀 ENVIAR PETICIÓN DE TIEMPO\n(Paso a Paso Animado)"
        )