import threading
import time
import random
import tkinter as tk
from tkinter import ttk, messagebox

# =====================================================================
# 1. NÚCLEO CONCURRENTE: ALGORITMO DE LA PANADERÍA DE LAMPORT
# =====================================================================
NUM_TAQUILLAS = 4

eligiendo = [False] * NUM_TAQUILLAS
numero_boleto = [0] * NUM_TAQUILLAS

CONCIERTOS_DB = {
    "Rock Fest 2026": {"stock": 15, "precio": 120.0},
    "Cyber Pop Tour": {"stock": 8, "precio": 150.0},
    "Electro Open Air": {"stock": 20, "precio": 95.0}
}

app_reference = None

def bloquear_exclusion_mutua(id_taquilla):
    # FASE 1: Levantando la mano para elegir boleto (Choosing)
    eligiendo[id_taquilla] = True
    if app_reference:
        app_reference.actualizar_estado_hilo(id_taquilla, "CHOOSING (Eligiendo)", "#F59E0B")
    
    time.sleep(0.1) # Breve pausa para que la UI pinte el estado de elección
    
    max_boleto = 0
    for i in range(NUM_TAQUILLAS):
        if numero_boleto[i] > max_boleto:
            max_boleto = numero_boleto[i]
    numero_boleto[id_taquilla] = max_boleto + 1
    
    eligiendo[id_taquilla] = False

    # FASE 2: Espera activa (Filtro de Prioridades)
    if app_reference:
        app_reference.actualizar_estado_hilo(id_taquilla, f"WAITING (Boleto #{numero_boleto[id_taquilla]})", "#F97316")

    for j in range(NUM_TAQUILLAS):
        if j == id_taquilla:
            continue
            
        while eligiendo[j]:
            time.sleep(0.01)

        while True:
            boleto_j = numero_boleto[j]
            mi_boleto = numero_boleto[id_taquilla]

            if boleto_j == 0:
                break 
            
            # Si el vecino tiene un boleto menor, o mismo boleto pero menor ID (Desempate)
            if (boleto_j < mi_boleto) or (boleto_j == mi_boleto and j < id_taquilla):
                time.sleep(0.05)
            else:
                break

    # FASE 3: Exclusión mutua concedida (Sección Crítica)
    if app_reference:
        app_reference.actualizar_estado_hilo(id_taquilla, f"CRITICAL SECTION (Boleto #{numero_boleto[id_taquilla]})", "#10B981")

def desbloquear_exclusion_mutua(id_taquilla):
    # FASE 4: Protocolo de salida
    numero_boleto[id_taquilla] = 0
    if app_reference:
        app_reference.actualizar_estado_hilo(id_taquilla, "IDLE (Inactivo)", "#475569")


# =====================================================================
# 2. INTERFAZ GRÁFICA DE ALTO RENDIMIENTO
# =====================================================================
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
        for nombre, info in CONCIERTOS_DB.items():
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
        # 1. Botón Manual Individual
        self.btn_checkout = tk.Button(left_container, text="CONFIRMAR ADQUISICIÓN ATÓMICA (1 CANAL)", font=("Segoe UI", 10, "bold"), bg="#4F46E5", fg="white", bd=0, height=2, cursor="hand2", command=self.action_ejecutar_compra)
        self.btn_checkout.pack(fill=tk.X, pady=(15, 5))
        
        # 2. BOTÓN DE SIMULACIÓN EN MASA (NUEVO ELEMENTO INTERACTIVO)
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
        
        for i in range(NUM_TAQUILLAS):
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

    # =====================================================================
    # CONTROLADORES DE RENDERIZADO REACTIVO
    # =====================================================================
    def actualizar_estado_hilo(self, id_hilo, texto_estado, color_hex):
        def sincronizar():
            if id_hilo in self.hilos_widgets:
                self.hilos_widgets[id_hilo].config(text=texto_estado, bg=color_hex)
        self.root.after(0, sincronizar)

    def slot_seleccionar_tarjeta(self, nombre_evento):
        self.evento_seleccionado.set(nombre_evento)
        for nombre, componentes in self.cards_dict.items():
            if nombre == nombre_evento:
                componentes["frame"].config(highlightbackground="#6366F1", bg="#1E2235")
                componentes["indicator"].config(bg="#6366F1")
                componentes["btn"].config(text="✓ SELECCIONADO", bg="#6366F1", fg="white")
            else:
                componentes["frame"].config(highlightbackground="#222536", bg="#151824")
                componentes["indicator"].config(bg="#222536")
                componentes["btn"].config(text="SELECCIONAR", bg="#222536", fg="#94A3B8")
        self.actualizar_calculo_monto()

    def slot_cambiar_cantidad(self, delta):
        nueva_cantidad = self.cantidad_tickets.get() + delta
        if 1 <= nueva_cantidad <= 4:
            self.cantidad_tickets.set(nueva_cantidad)
            self.lbl_cantidad.config(text=str(nueva_cantidad))
            self.actualizar_calculo_monto()

    def actualizar_calculo_monto(self):
        evento = self.evento_seleccionado.get()
        cantidad = self.cantidad_tickets.get()
        monto_total = CONCIERTOS_DB[evento]["precio"] * cantidad
        self.lbl_total.config(text=f"Total: S/. {monto_total:.2f}")

    def inyectar_log(self, txt):
        self.txt_logs.config(state=tk.NORMAL)
        self.txt_logs.insert(tk.END, txt + "\n")
        self.txt_logs.see(tk.END)
        self.txt_logs.config(state=tk.DISABLED)

    def action_ejecutar_compra(self):
        """Dispara una sola compra manual en base al canal seleccionado en el combo"""
        evento = self.evento_seleccionado.get()
        cantidad = self.cantidad_tickets.get()
        id_taquilla = self.combo_hilos.current()
        
        if CONCIERTOS_DB[evento]["stock"] < cantidad:
            messagebox.showwarning("Stock Insuficiente", f"No quedan suficientes localidades para {evento}.")
            return

        self.btn_checkout.config(state=tk.DISABLED)
        self.btn_simulacion.config(state=tk.DISABLED)
        threading.Thread(target=self.hilo_backend_transaccion, args=(id_taquilla, evento, cantidad), daemon=True).start()

    def action_simular_ataque_concurrente(self):
        """DISPARADOR EN MASA: Crea 4 hilos al mismo tiempo para saturar la exclusión mutua"""
        evento = self.evento_seleccionado.get()
        cantidad = self.cantidad_tickets.get()
        
        if CONCIERTOS_DB[evento]["stock"] < cantidad:
            messagebox.showwarning("Simulación Abortada", "El evento seleccionado ya no cuenta con stock suficiente.")
            return

        self.btn_checkout.config(state=tk.DISABLED)
        self.btn_simulacion.config(state=tk.DISABLED, text="🚀 ENJAMBRE DE HILOS COMPITIENDO...")
        
        # Desplegamos los 4 hilos concurrentes en paralelo puro
        for i in range(NUM_TAQUILLAS):
            threading.Thread(target=self.hilo_backend_transaccion, args=(i, evento, cantidad), daemon=True).start()

    def hilo_backend_transaccion(self, id_taquilla, evento, cantidad):
        # 1. ENTRADA AL PROTOCOLO DE LAMPORT
        bloquear_exclusion_mutua(id_taquilla)
        
        # 2. SECCIÓN CRÍTICA EXCLUSIVA
        # Simulación de la barra de progreso (Solo la maneja de forma limpia el proceso principal o secuencial)
        for p in range(1, 101, 25):
            time.sleep(0.25)  # Retardo intencional alto para poder apreciar los hilos en cola (Waiting)
            if id_taquilla == 0 or not self.btn_checkout['state'] == 'normal':
                self.progress_bar["value"] = p
            
        if CONCIERTOS_DB[evento]["stock"] >= cantidad:
            CONCIERTOS_DB[evento]["stock"] -= cantidad
            timestamp = time.strftime('%H:%M:%S')
            
            nuevo_stock = CONCIERTOS_DB[evento]["stock"]
            def refrescar_catalogo():
                self.cards_dict[evento]["lbl_stock"].config(text=f"Disponibles: {nuevo_stock} | S/. {CONCIERTOS_DB[evento]['precio']:.2f}")
                if nuevo_stock == 0:
                    self.cards_dict[evento]["lbl_stock"].config(text="SOLD OUT", fg="#EF4444")
                    self.cards_dict[evento]["btn"].config(state=tk.DISABLED, text="❌ VACÍO")
            self.root.after(0, refrescar_catalogo)
            
            self.inyectar_log(f"[{timestamp}] ✅ TERMINAL {id_taquilla} procesó exitosamente {cantidad} entradas de '{evento}'.")
        else:
            self.inyectar_log(f"[{time.strftime('%H:%M:%S')}] ❌ TERMINAL {id_taquilla} RECHAZADA. El stock se agotó en otra taquilla paralela.")
            
        self.progress_bar["value"] = 0
        
        # 3. SALIDA DEL PROTOCOLO DE LAMPORT
        desbloquear_exclusion_mutua(id_taquilla)
        
        # Habilitar los controles del panel solo si todos los hilos regresaron a IDLE
        if all(b == 0 for b in numero_boleto):
            self.btn_checkout.config(state=tk.NORMAL)
            self.btn_simulacion.config(state=tk.NORMAL, text="⚡ SIMULAR TRÁFICO CONCURRENTE EN MASA (4 HILOS)")


# =====================================================================
# 3. PUNTO DE ENTRADA PRINCIPAL
# =====================================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = TiendaTicketsPremiumInteractiva(root)
    app_reference = app
    root.mainloop()