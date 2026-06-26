# =====================================================================
# Algoritmo de la Panadería de Lamport - Módulo Concurrente
# =====================================================================
import time

NUM_TAQUILLAS = 4

eligiendo = [False] * NUM_TAQUILLAS
numero_boleto = [0] * NUM_TAQUILLAS

CONCIERTOS_DB = {
    "Rock Fest 2026": {"stock": 15, "precio": 120.0},
    "Cyber Pop Tour": {"stock": 8, "precio": 150.0},
    "Electro Open Air": {"stock": 20, "precio": 95.0}
}

app_reference = None

def inicializar_comunicacion(app_ui):
    """Establece la referencia de la interfaz gráfica para las actualizaciones"""
    global app_reference
    app_reference = app_ui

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