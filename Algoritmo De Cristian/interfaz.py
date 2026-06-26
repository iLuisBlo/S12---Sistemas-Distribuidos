import tkinter as tk
from tkinter import ttk

from simulacion import SimulacionCristian


class SimuladorCristianAnimadoUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Cristian's Algorithm Lab - Demostración Interactiva")
        self.root.geometry("1050x680")
        self.root.configure(bg="#0B0F19")
        self.root.resizable(False, False)

        # =====================================================
        # ESTILOS
        # =====================================================
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TProgressbar",
            thickness=15,
            troughcolor="#1F2937",
            background="#3B82F6"
        )

        # =====================================================
        # PANEL SUPERIOR
        # =====================================================
        upper_panel = tk.Frame(
            root,
            bg="#111827",
            height=110,
            highlightbackground="#1F2937",
            highlightthickness=1
        )
        upper_panel.pack(fill=tk.X, padx=20, pady=15)
        upper_panel.pack_propagate(False)

        # ---------------- Cliente ----------------
        self.frame_cli = tk.Frame(
            upper_panel,
            bg="#1F2937",
            padx=15,
            pady=10
        )
        self.frame_cli.pack(side=tk.LEFT, padx=20, pady=10)

        tk.Label(
            self.frame_cli,
            text="💻 RELOJ LOCAL CLIENTE (Desfasado)",
            font=("Segoe UI", 9, "bold"),
            bg="#1F2937",
            fg="#9CA3AF"
        ).pack(anchor=tk.W)

        self.lbl_clock_cli = tk.Label(
            self.frame_cli,
            text="00:00:00.000",
            font=("Consolas", 18, "bold"),
            bg="#1F2937",
            fg="#F87171"
        )
        self.lbl_clock_cli.pack(pady=2)

        # ---------------- Estado Red ----------------
        self.lbl_direccion_red = tk.Label(
            upper_panel,
            text="📡 RED INACTIVA\nEsperando disparo...",
            font=("Segoe UI", 10, "bold"),
            bg="#111827",
            fg="#4B5563"
        )
        self.lbl_direccion_red.pack(side=tk.LEFT, expand=True)

        # ---------------- Servidor ----------------
        self.frame_srv = tk.Frame(
            upper_panel,
            bg="#111827",
            padx=15,
            pady=10,
            highlightbackground="#059669",
            highlightthickness=2
        )
        self.frame_srv.pack(side=tk.RIGHT, padx=20, pady=10)

        tk.Label(
            self.frame_srv,
            text="👑 RELOJ MAESTRO SERVIDOR (Exacto)",
            font=("Segoe UI", 9, "bold"),
            bg="#111827",
            fg="#34D399"
        ).pack(anchor=tk.W)

        self.lbl_clock_srv = tk.Label(
            self.frame_srv,
            text="00:00:00.000",
            font=("Consolas", 18, "bold"),
            bg="#111827",
            fg="#34D399"
        )
        self.lbl_clock_srv.pack(pady=2)

        # =====================================================
        # PANEL CENTRAL
        # =====================================================
        mid_panel = tk.Frame(
            root,
            bg="#111827",
            highlightbackground="#1F2937",
            highlightthickness=1,
            height=130
        )
        mid_panel.pack(fill=tk.X, padx=20, pady=5)
        mid_panel.pack_propagate(False)

        tk.Label(
            mid_panel,
            text="📈 CANAL FISICO DE PROPAGACIÓN DE RED (LATENCIA ACTIVA):",
            font=("Segoe UI", 9, "bold"),
            bg="#111827",
            fg="#9CA3AF"
        ).pack(anchor=tk.W, padx=15, pady=(10, 0))

        self.canvas_red = tk.Canvas(
            mid_panel,
            bg="#0B0F19",
            height=40,
            highlightthickness=0
        )
        self.canvas_red.pack(fill=tk.X, padx=25, pady=15)

        self.canvas_red.create_line(
            10, 20, 1000, 20,
            fill="#1F2937",
            width=3,
            dash=(4, 4)
        )

        self.nodo_visual = self.canvas_red.create_oval(
            10, 10, 30, 30,
            fill="#3B82F6",
            outline=""
        )

        self.lbl_paquete_txt = self.canvas_red.create_text(
            20,
            5,
            text="",
            fill="#6366F1",
            font=("Segoe UI", 8, "bold")
        )

        # =====================================================
        # PANEL INFERIOR
        # =====================================================
        bottom_container = tk.Frame(root, bg="#0B0F19")
        bottom_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        # ------------ Panel izquierdo ------------
        control_panel = tk.Frame(
            bottom_container,
            bg="#0B0F19",
            width=350
        )
        control_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))

        self.lbl_estado_actual = tk.Label(
            control_panel,
            text="Estado: Red en Reposo.\nPresiona el botón para enviar el paquete de datos por el cable virtual.",
            font=("Segoe UI", 9),
            bg="#1F2937",
            fg="#D1D5DB",
            justify=tk.LEFT,
            padx=15,
            pady=15,
            wraplength=320
        )

        self.btn_iniciar = tk.Button(
            control_panel,
            text="🚀 ENVIAR PETICIÓN DE TIEMPO\n(Paso a Paso Animado)",
            font=("Segoe UI", 10, "bold"),
            bg="#2563EB",
            fg="white",
            bd=0,
            height=3,
            cursor="hand2"
        )

        self.btn_iniciar.pack(fill=tk.X, pady=(10, 10))
        self.lbl_estado_actual.pack(fill=tk.X)

        # ------------ Panel derecho ------------
        math_panel = tk.Frame(
            bottom_container,
            bg="#111827",
            highlightbackground="#1F2937",
            highlightthickness=1
        )
        math_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        tk.Label(
            math_panel,
            text="🧮 PANEL DE RECONSTRUCCIÓN MATEMÁTICA (FÓRMULA DE CRISTIAN)",
            font=("Segoe UI", 9, "bold"),
            bg="#111827",
            fg="#9CA3AF"
        ).pack(anchor=tk.W, padx=15, pady=10)

        self.lbl_m_t0 = tk.Label(
            math_panel,
            text="T0 (Envío Cliente) = --:--:--.---",
            font=("Consolas", 10),
            bg="#111827",
            fg="#E5E7EB"
        )
        self.lbl_m_t0.pack(anchor=tk.W, padx=25, pady=2)

        self.lbl_m_tsv = tk.Label(
            math_panel,
            text="T_srv (Hora Servidor) = --:--:--.---",
            font=("Consolas", 10),
            bg="#111827",
            fg="#34D399"
        )
        self.lbl_m_tsv.pack(anchor=tk.W, padx=25, pady=2)

        self.lbl_m_t1 = tk.Label(
            math_panel,
            text="T1 (Retorno Cliente) = --:--:--.---",
            font=("Consolas", 10),
            bg="#111827",
            fg="#E5E7EB"
        )
        self.lbl_m_t1.pack(anchor=tk.W, padx=25, pady=2)

        self.frame_rtt = tk.Frame(
            math_panel,
            bg="#1E2937",
            padx=15,
            pady=8,
            highlightbackground="#334155",
            highlightthickness=1
        )
        self.frame_rtt.pack(fill=tk.X, padx=20, pady=10)

        self.lbl_calc_rtt = tk.Label(
            self.frame_rtt,
            text="1. Tiempo de Ida y Vuelta (RTT) = T1 - T0 = 0.000 ms",
            font=("Segoe UI", 9, "bold"),
            bg="#1E2937",
            fg="#38BDF8"
        )
        self.lbl_calc_rtt.pack(anchor=tk.W)

        self.lbl_calc_prop = tk.Label(
            self.frame_rtt,
            text="2. Retardo Estimado de Red (Ida sola) = RTT / 2 = 0.000 ms",
            font=("Segoe UI", 9),
            bg="#1E2937",
            fg="#94A3B8"
        )
        self.lbl_calc_prop.pack(anchor=tk.W, pady=(2, 0))

        self.frame_ajuste = tk.Frame(
            math_panel,
            bg="#064E3B",
            padx=15,
            pady=8
        )
        self.frame_ajuste.pack(fill=tk.X, padx=20, pady=5)

        self.lbl_formula_final = tk.Label(
            self.frame_ajuste,
            text="Hora Real Ajustada = T_srv + (RTT / 2)",
            font=("Segoe UI", 10, "bold"),
            bg="#064E3B",
            fg="#A7F3D0"
        )
        self.lbl_formula_final.pack(anchor=tk.W)

        self.lbl_resultado_final = tk.Label(
            self.frame_ajuste,
            text="Resultado: Sincronización pendiente...",
            font=("Segoe UI", 9),
            bg="#064E3B",
            fg="#D1FAE5"
        )
        self.lbl_resultado_final.pack(anchor=tk.W, pady=2)

        # =====================================================
        # CONECTAR CON LA SIMULACIÓN
        # =====================================================
        self.simulacion = SimulacionCristian(self)

        self.btn_iniciar.config(
            command=self.simulacion.disparar_simulacion_hilo
        )

        self.simulacion.loop_actualizar_relojes_fisicos()