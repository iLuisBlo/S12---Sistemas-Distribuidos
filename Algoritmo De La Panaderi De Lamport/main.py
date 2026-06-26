# =====================================================================
# Punto de Entrada Principal e Hilos de Backend
# =====================================================================
import time
import tkinter as tk
import nucleo_lamport as lamport
from controladores_ui import TiendaTicketsPremiumControladores

class ApplicationCompleta(TiendaTicketsPremiumControladores):
    
    def hilo_backend_transaccion(self, id_taquilla, evento, cantidad):
        # 1. ENTRADA AL PROTOCOLO DE LAMPORT
        lamport.bloquear_exclusion_mutua(id_taquilla)
        
        # 2. SECCIÓN CRÍTICA EXCLUSIVA
        # Simulación de la barra de progreso
        for p in range(1, 101, 25):
            time.sleep(0.25)  # Retardo intencional alto para apreciar los hilos en cola
            if id_taquilla == 0 or not self.btn_checkout['state'] == 'normal':
                self.progress_bar["value"] = p
            
        if lamport.CONCIERTOS_DB[evento]["stock"] >= cantidad:
            lamport.CONCIERTOS_DB[evento]["stock"] -= cantidad
            timestamp = time.strftime('%H:%M:%S')
            
            nuevo_stock = lamport.CONCIERTOS_DB[evento]["stock"]
            def refrescar_catalogo():
                self.cards_dict[evento]["lbl_stock"].config(text=f"Disponibles: {nuevo_stock} | S/. {lamport.CONCIERTOS_DB[evento]['precio']:.2f}")
                if nuevo_stock == 0:
                    self.cards_dict[evento]["lbl_stock"].config(text="SOLD OUT", fg="#EF4444")
                    self.cards_dict[evento]["btn"].config(state=tk.DISABLED, text="❌ VACÍO")
            self.root.after(0, refrescar_catalogo)
            
            self.inyectar_log(f"[{timestamp}] ✅ TERMINAL {id_taquilla} procesó exitosamente {cantidad} entradas de '{evento}'.")
        else:
            self.inyectar_log(f"[{time.strftime('%H:%M:%S')}] ❌ TERMINAL {id_taquilla} RECHAZADA. El stock se agotó en otra taquilla paralela.")
            
        self.progress_bar["value"] = 0
        
        # 3. SALIDA DEL PROTOCOLO DE LAMPORT
        lamport.desbloquear_exclusion_mutua(id_taquilla)
        
        # Habilitar los controles del panel solo si todos los hilos regresaron a IDLE
        if all(b == 0 for b in lamport.numero_boleto):
            self.btn_checkout.config(state=tk.NORMAL)
            self.btn_simulacion.config(state=tk.NORMAL, text="⚡ SIMULAR TRÁFICO CONCURRENTE EN MASA (4 HILOS)")

if __name__ == "__main__":
    root = tk.Tk()
    app = ApplicationCompleta(root)
    
    # Conectamos el núcleo matemático con esta instancia de la interfaz
    lamport.inicializar_comunicacion(app)
    
    root.mainloop()