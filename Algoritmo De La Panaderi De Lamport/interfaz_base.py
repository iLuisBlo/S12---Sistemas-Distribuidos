# =====================================================================
# Interfaz Gráfica - Estructura Visual Base
# =====================================================================
import tkinter as tk
from tkinter import ttk
import nucleo_lamport as lamport

class TiendaTicketsPremiumInteractiva:
    def __init__(self, root):
        self.root = root
        self.root.title("TicketNova Dashboard - Simulador de Concurrencia Masiva")
        self.root.geometry("1100x720")
        self.root.configure(bg="#0F111A")
        self.root.resizable(False, False)
        
        self.evento_seleccionado = tk.StringVar(value="Rock Fest 2026")
        self.cantidad_tickets = tk.IntVar(value=1)
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Horizontal.TProgressbar", background="#6366F1", troughcolor="#1E2235", borderwidth=0, thickness=6)

        # --- BANNER SUPERIOR ---
        header = tk.Frame(root, bg="#151824", height=65)
        header.pack(fill=tk.X, padx=20, pady=(20, 10))
        header.pack_propagate(False)
        tk.Frame(header, bg="#6366F1", width=5).pack(side=tk.LEFT, fill=tk.Y)
        tk.Label(header, text="🎫 TICKETNOVA CORE - INSTRUMENTACIÓN LAMPORT", font=("Segoe UI", 13, "bold"), bg="#151824", fg="#FFFFFF").pack(side=tk.LEFT, padx=15)
        
        main_body = tk.Frame(root, bg="#0F111A")
        main_body.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        # =================================================================
        # PANEL IZQUIERDO: CONTROLES Y ADQUISICIÓN
        # =================================================================
        left_container = tk.Frame(main_body, bg="#0F111A", width=460)
        left_container.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        left_container.pack_propagate(False)

        tk.Label(left_container, text="1. CONTROL PANEL (CLIENTE):", font=("Segoe UI", 9, "bold"), bg="#0F111A", fg="#94A3B8").pack(anchor=tk.W, pady=(0, 10))

        # Renderizado de Tarjetas (Cards)
        self.cards_dict = {}
        for nombre, info in lamport.CONCIERTOS_DB.items():
            card = tk.Frame(left_container, bg="#151824", highlightbackground="#222536", highlightthickness=1, height=85)
            card.pack(fill=tk.X, pady=4)
            card.pack_propagate(False)
            
            selector_indicator = tk.Frame(card, bg="#1E2235", width=4)
            selector_indicator.pack(side=tk.LEFT, fill=tk.Y)
            
            info_frame = tk.Frame(card, bg="#151824")
            info_frame.pack(side=tk.LEFT, padx=15, fill=tk.Y, pady=10)
            
            lbl_title = tk.Label(info_frame, text=nombre, font=("Segoe UI", 11, "bold"), bg="#151824", fg="#FFFFFF")
            lbl_title.pack(anchor=tk.W)
            
            lbl_stock = tk.Label(info_frame, text=f"Disponibles: {info['stock']} | S/. {info['precio']:.2f}", font=("Segoe UI", 9), bg="#151824", fg="#A7F3D0")
            lbl_stock.pack(anchor=tk.W, pady=2)
            
            btn_select = tk.Button(card, text="SELECCIONAR", font=("Segoe UI", 8, "bold"), bg="#222536", fg="#FFFFFF", bd=0, padx=12, pady=6, cursor="hand2")
            btn_select.pack(side=tk.RIGHT, padx=15)
            btn_select.config(command=lambda n=nombre: self.slot_seleccionar_tarjeta(n))
            
            self.cards_dict[nombre] = {"frame": card, "indicator": selector_indicator, "lbl_stock": lbl_stock, "btn": btn_select}

        # Controles de Unidades
        setup_frame = tk.Frame(left_container, bg="#151824", highlightbackground="#222536", highlightthickness=1)
        setup_frame.pack(fill=tk.X, pady=(15, 0))
        
        tk.Label(setup_frame, text="Tickets a comprar:", font=("Segoe UI", 9), bg="#151824", fg="#94A3B8").grid(row=0, column=0, sticky=tk.W, padx=15, pady=15)
        
        counter_frame = tk.Frame(setup_frame, bg="#151824")
        counter_frame.grid(row=0, column=1, sticky=tk.W, padx=5)
        
        tk.Button(counter_frame, text="-", font=("Arial", 10, "bold"), bg="#222536", fg="white", bd=0, width=3, height=1, cursor="hand2", command=lambda: self.slot_cambiar_cantidad(-1)).pack(side=tk.LEFT)
        self.lbl_cantidad = tk.Label(counter_frame, text="1", font=("Segoe UI", 11, "bold"), bg="#151824", fg="white", width=4)
        self.lbl_cantidad.pack(side=tk.LEFT)
        tk.Button(counter_frame, text="+", font=("Arial", 10, "bold"), bg="#222536", fg="white", bd=0, width=3, height=1, cursor="hand2", command=lambda: self.slot_cambiar_cantidad(1)).pack(side=tk.LEFT)

        self.lbl_total = tk.Label(setup_frame, text="Total: S/. 120.00", font=("Segoe UI", 12, "bold"), bg="#151824", fg="#60A5FA")
        self.lbl_total.grid(row=0, column=2, sticky=tk.E, padx=30)

        # Canal manual
        tk.Label(setup_frame, text="Canal Individual:", font=("Segoe UI", 9), bg="#151824", fg="#94A3B8").grid(row=1, column=0, sticky=tk.W, pady=(5, 15), padx=15)
        self.combo_hilos = ttk.Combobox(setup_frame, values=["Terminal 0 [Web Server]", "Terminal 1 [Mobile App]", "Terminal 2 [Boletería Totem]", "Terminal 3 [Taquilla VIP]"], state="readonly", width=28)
        self.combo_hilos.current(0)
        self.combo_hilos.grid(row=1, column=1, columnspan=2, sticky=tk.W, pady=(5, 15), padx=5)

        # --- BOTONES DE ACCIÓN ---
        self.btn_checkout = tk.Button(left_container, text="CONFIRMAR ADQUISICIÓN ATÓMICA (1 CANAL)", font=("Segoe UI", 10, "bold"), bg="#4F46E5", fg="white", bd=0, height=2, cursor="hand2", command=self.action_ejecutar_compra)
        self.btn_checkout.pack(fill=tk.X, pady=(15, 5))
        
        self.btn_simulacion = tk.Button(left_container, text="⚡ SIMULAR TRÁFICO CONCURRENTE EN MASA (4 HILOS)", font=("Segoe UI", 10, "bold"), bg="#DC2626", fg="white", bd=0, height=2, cursor="hand2", command=self.action_simular_ataque_concurrente)
        self.btn_simulacion.pack(fill=tk.X, pady=(0, 10))

        self.progress_bar = ttk.Progressbar(left_container, orient="horizontal", mode="determinate", style="Horizontal.TProgressbar")
        self.progress_bar.pack(fill=tk.X)

        # =================================================================
        # PANEL DERECHO: MONITOR DE EXCLUSIÓN MUTUA EN TIEMPO REAL
        # =================================================================
        right_container = tk.Frame(main_body, bg="#0F111A")
        right_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        tk.Label(right_container, text="2. CONSOLA DE EXCLUSIÓN MUTUA EN TIEMPO REAL (LAMPORT ENGINE):", font=("Segoe UI", 9, "bold"), bg="#0F111A", fg="#94A3B8").pack(anchor=tk.W, pady=(0, 10))

        self.hilos_widgets = {}
        nombres_terminales = ["TERMINAL 0 (Servidor Web)", "TERMINAL 1 (Aplicación Móvil)", "TERMINAL 2 (Tótem Autoservicio)", "TERMINAL 3 (Taquilla VIP)"]
        
        for i in range(lamport.NUM_TAQUILLAS):
            t_frame = tk.Frame(right_container, bg="#151824", highlightbackground="#222536", highlightthickness=1, height=60)
            t_frame.pack(fill=tk.X, pady=4)
            t_frame.pack_propagate(False)
            
            tk.Label(t_frame, text=nombres_terminales[i], font=("Segoe UI", 9, "bold"), bg="#151824", fg="#E2E8F0").pack(side=tk.LEFT, padx=15)
            
            status_pill = tk.Label(t_frame, text="IDLE (Inactivo)", font=("Consolas", 9, "bold"), bg="#475569", fg="white", width=28, padx=10, pady=4)
            status_pill.pack(side=tk.RIGHT, padx=15)
            
            self.hilos_widgets[i] = status_pill

        tk.Label(right_container, text="Registro Histórico de Transacciones de Base de Datos:", font=("Segoe UI", 9, "bold"), bg="#0F111A", fg="#94A3B8").pack(anchor=tk.W, pady=(15, 4))
        self.txt_logs = tk.Text(right_container, height=8, font=("Consolas", 9), bg="#151824", fg="#34D399", state=tk.DISABLED, bd=0, highlightbackground="#222536", highlightthickness=1, padx=10, pady=8)
        self.txt_logs.pack(fill=tk.BOTH, expand=True)

        self.slot_seleccionar_tarjeta("Rock Fest 2026")