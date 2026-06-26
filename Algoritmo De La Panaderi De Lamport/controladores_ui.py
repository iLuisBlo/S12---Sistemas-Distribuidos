# =====================================================================
# Interfaz Gráfica - Controladores de Renderizado Reactivo y Eventos
# =====================================================================
import threading
import tkinter as tk
from tkinter import messagebox
import nucleo_lamport as lamport
from interfaz_base import TiendaTicketsPremiumInteractiva

class TiendaTicketsPremiumControladores(TiendaTicketsPremiumInteractiva):
    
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
        monto_total = lamport.CONCIERTOS_DB[evento]["precio"] * cantidad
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
        
        if lamport.CONCIERTOS_DB[evento]["stock"] < cantidad:
            messagebox.showwarning("Stock Insuficiente", f"No quedan suficientes localidades para {evento}.")
            return

        self.btn_checkout.config(state=tk.DISABLED)
        self.btn_simulacion.config(state=tk.DISABLED)
        threading.Thread(target=self.hilo_backend_transaccion, args=(id_taquilla, evento, cantidad), daemon=True).start()

    def action_simular_ataque_concurrente(self):
        """DISPARADOR EN MASA: Crea 4 hilos al mismo tiempo para saturar la exclusión mutua"""
        evento = self.evento_seleccionado.get()
        cantidad = self.cantidad_tickets.get()
        
        if lamport.CONCIERTOS_DB[evento]["stock"] < cantidad:
            messagebox.showwarning("Simulación Abortada", "El evento seleccionado ya no cuenta con stock suficiente.")
            return

        self.btn_checkout.config(state=tk.DISABLED)
        self.btn_simulacion.config(state=tk.DISABLED, text="🚀 ENJAMBRE DE HILOS COMPITIENDO...")
        
        # Desplegamos los 4 hilos concurrentes en paralelo puro
        for i in range(lamport.NUM_TAQUILLAS):
            threading.Thread(target=self.hilo_backend_transaccion, args=(i, evento, cantidad), daemon=True).start()