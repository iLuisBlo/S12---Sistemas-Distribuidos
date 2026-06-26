import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

# =====================================================================
# 1. LOGICA DE BACKEND: RELOJES DISTRIBUIDOS CON RETRASO VISUAL
# =====================================================================
class ServidorTiempo:
    def obtener_hora_actual(self):
        return time.time()

class RelojCliente:
    def __init__(self, desviacion_inicial):
        self.desviacion = desviacion_inicial

    def obtener_hora_local(self):
        return time.time() + self.desviacion

# Variables globales para controlar la animación y sincronización segura
servidor_master = ServidorTiempo()
cliente_nodo = RelojCliente(-8.40) # El cliente empieza retrasado 8.4 segundos

# =====================================================================
# 2. INTERFAZ GRÁFICA DIDÁCTICA E INTERACTIVA
# =====================================================================
class SimuladorCristianAnimadoUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Cristian's Algorithm Lab - Demostración Interactiva")
        self.root.geometry("1050 rounded" if False else "1050x680")
        self.root.configure(bg="#0B0F19")
        self.root.resizable(False, False)

        # Estilos globales de la interfaz oscura
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TProgressbar", thickness=15, troughcolor="#1F2937", background="#3B82F6")

        # --- PANEL SUPERIOR: RELOJES EN VIVO ---
        upper_panel = tk.Frame(root, bg="#111827", height=110, highlightbackground="#1F2937", highlightthickness=1)
        upper_panel.pack(fill=tk.X, padx=20, pady=15)
        upper_panel.pack_propagate(False)

        # Reloj del Cliente (Desviado)
        self.frame_cli = tk.Frame(upper_panel, bg="#1F2937", padx=15, pady=10)
        self.frame_cli.pack(side=tk.LEFT, padx=20, pady=10)
        tk.Label(self.frame_cli, text="💻 RELOJ LOCAL CLIENTE (Desfasado)", font=("Segoe UI", 9, "bold"), bg="#1F2937", fg="#9CA3AF").pack(anchor=tk.W)
        self.lbl_clock_cli = tk.Label(self.frame_cli, text="00:00:00.000", font=("Consolas", 18, "bold"), bg="#1F2937", fg="#F87171")
        self.lbl_clock_cli.pack(pady=2)

        # Flechas centrales de red
        self.lbl_direccion_red = tk.Label(upper_panel, text="📡 RED INACTIVA\nEsperando disparo...", font=("Segoe UI", 10, "bold"), bg="#111827", fg="#4B5563")
        self.lbl_direccion_red.pack(side=tk.LEFT, expand=True)

        # Reloj del Servidor (Exacto)
        self.frame_srv = tk.Frame(upper_panel, bg="#111827", padx=15, pady=10, highlightbackground="#059669", highlightthickness=2)
        self.frame_srv.pack(side=tk.RIGHT, padx=20, pady=10)
        tk.Label(self.frame_srv, text="👑 RELOJ MAESTRO SERVIDOR (Exacto)", font=("Segoe UI", 9, "bold"), bg="#111827", fg="#34D399").pack(anchor=tk.W)
        self.lbl_clock_srv = tk.Label(self.frame_srv, text="00:00:00.000", font=("Consolas", 18, "bold"), bg="#111827", fg="#34D399")
        self.lbl_clock_srv.pack(pady=2)


        # --- PANEL CENTRAL: REPRESENTACIÓN FÍSICA DEL VIAJE DEL PAQUETE ---
        mid_panel = tk.Frame(root, bg="#111827", highlightbackground="#1F2937", highlightthickness=1, height=130)
        mid_panel.pack(fill=tk.X, padx=20, pady=5)
        mid_panel.pack_propagate(False)

        tk.Label(mid_panel, text="📈 CANAL FISICO DE PROPAGACIÓN DE RED (LATENCIA ACTIVA):", font=("Segoe UI", 9, "bold"), bg="#111827", fg="#9CA3AF").pack(anchor=tk.W, padx=15, pady=(10,0))
        
        # Canvas interactivo para ver el paquete moverse de izquierda a derecha
        self.canvas_red = tk.Canvas(mid_panel, bg="#0B0F19", height=40, highlightthickness=0)
        self.canvas_red.pack(fill=tk.X, padx=25, pady=15)
        
        # Dibujar canal de red visual estático
        self.canvas_red.create_line(10, 20, 1000, 20, fill="#1F2937", width=3, dash=(4, 4))
        self.nodo_visual = self.canvas_red.create_oval(10, 10, 30, 30, fill="#3B82F6", outline="")
        self.lbl_paquete_txt = self.canvas_red.create_text(20, 5, text="", fill="#6366F1", font=("Segoe UI", 8, "bold"))


        # --- PANEL INFERIOR: CONTROLES Y DESGLOSE MATEMÁTICO ---
        bottom_container = tk.Frame(root, bg="#0B0F19")
        bottom_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        # Sub-panel Izquierdo: Botones de control manual
        control_panel = tk.Frame(bottom_container, bg="#0B0F19", width=350)
        control_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0,20))
        
        self.btn_iniciar = tk.Button(control_panel, text="🚀 ENVIAR PETICIÓN DE TIEMPO\n(Paso a Paso Animado)", font=("Segoe UI", 10, "bold"), bg="#2563EB", fg="white", bd=0, height=3, cursor="hand2", command=self.disparar_simulacion_hilo)
        self.btn_iniciar.pack(fill=tk.X, pady=(10, 10))
        
        self.lbl_estado_actual = tk.Label(control_panel, text="Estado: Red en Reposo.\nPresiona el botón para enviar el paquete de datos por el cable virtual.", font=("Segoe UI", 9), bg="#1F2937", fg="#D1D5DB", justify=tk.LEFT, padx=15, pady=15, wraplength=320)
        self.lbl_estado_actual.pack(fill=tk.X)

        # Sub-panel Derecho: Bloques de ecuaciones interactivas
        math_panel = tk.Frame(bottom_container, bg="#111827", highlightbackground="#1F2937", highlightthickness=1)
        math_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(math_panel, text="🧮 PANEL DE RECONSTRUCCIÓN MATEMÁTICA (FÓRMULA DE CRISTIAN)", font=("Segoe UI", 9, "bold"), bg="#111827", fg="#9CA3AF").pack(anchor=tk.W, padx=15, pady=10)

        # Variables visuales fijas de las ecuaciones
        self.lbl_m_t0 = tk.Label(math_panel, text="T0 (Envío Cliente) = --:--:--.---", font=("Consolas", 10), bg="#111827", fg="#E5E7EB")
        self.lbl_m_t0.pack(anchor=tk.W, padx=25, pady=2)
        
        self.lbl_m_tsv = tk.Label(math_panel, text="T_srv (Hora Servidor) = --:--:--.---", font=("Consolas", 10), bg="#111827", fg="#34D399")
        self.lbl_m_tsv.pack(anchor=tk.W, padx=25, pady=2)
        
        self.lbl_m_t1 = tk.Label(math_panel, text="T1 (Retorno Cliente) = --:--:--.---", font=("Consolas", 10), bg="#111827", fg="#E5E7EB")
        self.lbl_m_t1.pack(anchor=tk.W, padx=25, pady=2)

        # Contenedor resaltado para el cálculo del RTT
        self.frame_rtt = tk.Frame(math_panel, bg="#1E293B", padx=15, pady=8, highlightbackground="#334155", highlightthickness=1)
        self.frame_rtt.pack(fill=tk.X, padx=20, pady=10)
        self.lbl_calc_rtt = tk.Label(self.frame_rtt, text="1. Tiempo de Ida y Vuelta (RTT) = T1 - T0 = 0.000 ms", font=("Segoe UI", 9, "bold"), bg="#1E2235" if False else "#1E2937", fg="#38BDF8")
        self.lbl_calc_rtt.pack(anchor=tk.W)
        self.lbl_calc_prop = tk.Label(self.frame_rtt, text="2. Retardo Estimado de Red (Ida sola) = RTT / 2 = 0.000 ms", font=("Segoe UI", 9), bg="#1E2937", fg="#94A3B8")
        self.lbl_calc_prop.pack(anchor=tk.W, pady=(2,0))

        # Contenedor del ajuste final
        self.frame_ajuste = tk.Frame(math_panel, bg="#064E3B", padx=15, pady=8)
        self.frame_ajuste.pack(fill=tk.X, padx=20, pady=5)
        self.lbl_formula_final = tk.Label(self.frame_ajuste, text="Hora Real Ajustada = T_srv + (RTT / 2)", font=("Segoe UI", 10, "bold"), bg="#064E3B", fg="#A7F3D0")
        self.lbl_formula_final.pack(anchor=tk.W)
        self.lbl_resultado_final = tk.Label(self.frame_ajuste, text="Resultado: Sincronización pendiente...", font=("Segoe UI", 9), bg="#064E3B", fg="#D1FAE5")
        self.lbl_resultado_final.pack(anchor=tk.W, pady=2)

        # Lanzar actualización continua en tiempo real de los relojes físicos
        self.loop_actualizar_relojes_fisicos()

    # =====================================================================
    # MOTORES DE RENDERIZADO VISUAL
    # =====================================================================
    def formatear_milisegundos(self, timestamp):
        lt = time.localtime(timestamp)
        ms = int((timestamp - int(timestamp)) * 1000)
        return f"{time.strftime('%H:%M:%S', lt)}.{ms:03d}"

    def loop_actualizar_relojes_fisicos(self):
        """Mantiene los relojes corriendo en pantalla segundo a segundo"""
        ts_master = servidor_master.obtener_hora_actual()
        ts_cliente = cliente_nodo.obtener_hora_local()

        self.lbl_clock_srv.config(text=self.formatear_milisegundos(ts_master))
        self.lbl_clock_cli.config(text=self.formatear_milisegundos(ts_cliente))

        # Refrescar la pantalla de Tkinter de forma recursiva fluida
        self.root.after(30, self.loop_actualizar_relojes_fisicos)

    def disparar_simulacion_hilo(self):
        self.btn_iniciar.config(state=tk.DISABLED, bg="#4B5563", text="SIMULACIÓN EN PROGRESO...")
        threading.Thread(target=self.proceso_animacion_cristian, daemon=True).start()

    def proceso_animacion_cristian(self):
        """Simulación cinemática paso a paso del Algoritmo de Cristian"""
        
        # -----------------------------------------------------------------
        # PASO 1: CLIENTE ENVÍA SOLICITUD (CAPTURA T0)
        # -----------------------------------------------------------------
        t0_real = cliente_nodo.obtener_hora_local()
        t0_sistema = time.time() # Guardamos la referencia real interna del CPU
        
        self.lbl_m_t0.config(text=f"T0 (Envío Cliente) = {self.formatear_milisegundos(t0_real)}  [Paquete sale hacia el servidor]")
        self.lbl_estado_actual.config(text="[PASO 1]: El Cliente estampa su hora local actual (T0) en el paquete de datos y lo inyecta al bus de red rumbo al servidor central.")
        self.lbl_direccion_red.config(text="➡️ ENVIANDO SOLICITUD...", fg="#3B82F6")
        self.canvas_red.itemconfig(self.nodo_visual, fill="#3B82F6")

        # Animación física de Ida (De izquierda a derecha del Canvas)
        for x in range(10, 500, 15):
            time.sleep(0.02)
            self.canvas_red.coords(self.nodo_visual, x, 10, x+20, 30)
            self.canvas_red.coords(self.lbl_paquete_txt, x+10, 5)
            self.canvas_red.itemconfig(self.lbl_paquete_txt, text="REQ")

        # -----------------------------------------------------------------
        # PASO 2: EL SERVIDOR RECIBE EL PAQUETE Y ESTAMPA SU HORA (T_SRV)
        # -----------------------------------------------------------------
        t_servidor_real = servidor_master.obtener_hora_actual()
        
        self.lbl_m_tsv.config(text=f"T_srv (Hora Servidor) = {self.formatear_milisegundos(t_servidor_real)}  [Servidor procesa marca temporal]")
        self.lbl_estado_actual.config(text="[PASO 2]: El paquete llegó al Servidor Maestro. El servidor lee su reloj atómico ultra-preciso, inyecta esa marca de tiempo (T_srv) dentro del paquete y lo rebota de regreso.")
        self.lbl_direccion_red.config(text="🔄 RESPONDIDAS POR SERVIDOR", fg="#10B981")
        self.canvas_red.itemconfig(self.nodo_visual, fill="#10B981")
        time.sleep(0.5) # Pausa dramática para que el alumno analice la congelación del dato

        # Animación física de Vuelta (De derecha a izquierda del Canvas)
        for x in range(500, 970, 15):
            time.sleep(0.02)
            self.canvas_red.coords(self.nodo_visual, x, 10, x+20, 30)
            self.canvas_red.coords(self.lbl_paquete_txt, x+10, 5)
            self.canvas_red.itemconfig(self.lbl_paquete_txt, text=f"RESP (T_srv)")

        # -----------------------------------------------------------------
        # PASO 3: EL CLIENTE RECIBE LA RESPUESTA (CAPTURA T1)
        # -----------------------------------------------------------------
        t1_real = cliente_nodo.obtener_hora_local()
        t1_sistema = time.time() # Fin de la referencia real de tiempo transcurrido
        
        self.lbl_m_t1.config(text=f"T1 (Retorno Cliente) = {self.formatear_milisegundos(t1_real)}  [Paquete recibido de vuelta]")
        self.lbl_direccion_red.config(text="📥 RESPUESTA RECIBIDA", fg="#6366F1")
        self.canvas_red.itemconfig(self.nodo_visual, fill="#6366F1")

        # -----------------------------------------------------------------
        # PASO 4: CÁLCULOS MATEMÁTICOS EN PANTALLA EN VIVO
        # -----------------------------------------------------------------
        self.lbl_estado_actual.config(text="[PASO 3]: El paquete ha regresado. El cliente toma la hora final del impacto (T1). Ahora se ejecuta la resolución aritmética para corregir el desfase del hardware.")
        
        # RTT Real medido por la diferencia de tiempos en el CPU real
        rtt = t1_sistema - t0_sistema
        retardo_propagacion = rtt / 2
        
        # Aplicamos la fórmula matemática exacta en la UI
        hora_ajustada = t_servidor_real + retardo_propagacion
        
        # Modificar las etiquetas matemáticas dinámicamente con los números del experimento
        self.lbl_calc_rtt.config(text=f"1. Tiempo de Ida y Vuelta (RTT) = T1 - T0 = {rtt*1000:.1f} milisegundos")
        self.lbl_calc_prop.config(text=f"2. Retardo Estimado de Red (Ida sola) = RTT / 2 = {retardo_propagacion*1000:.1f} milisegundos")
        
        self.lbl_formula_final.config(text=f"Hora Real Ajustada = {self.formatear_milisegundos(t_servidor_real)} + {retardo_propagacion*1000:.1f}ms")
        
        # Calcular desfase corregido para aplicarlo al reloj físico mutado del backend
        desviacion_antigua = cliente_nodo.desviacion
        nueva_desviacion = hora_ajustada - time.time()
        
        # Aplicar corrección en caliente al backend
        cliente_nodo.desviacion = nueva_desviacion
        
        self.lbl_resultado_final.config(text=f"¡Sincronizado! Reloj corregido de {desviacion_antigua:+.2f}s a {nueva_desviacion:+.4f}s de desfase.")
        self.frame_cli.config(highlightbackground="#10B981", highlightthickness=2)
        self.lbl_clock_cli.config(fg="#34D399") # Cambia el reloj del cliente a verde (Sincronizado)

        # Restaurar controles
        self.btn_iniciar.config(state=tk.NORMAL, bg="#2563EB", text="🚀 ENVIAR PETICIÓN DE TIEMPO\n(Paso a Paso Animado)")


# =====================================================================
# 3. EJECUCIÓN PRINCIPAL
# =====================================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = SimuladorCristianAnimadoUI(root)
    root.mainloop()