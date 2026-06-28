import numpy as np
import sys
import time

# =====================================================================
# FILTRO TOPOLÓGICO QGS: SINCRONIZACIÓN DE VECINDAD TEMPORAL
# =====================================================================

def test_topological_audio_sync():
    print("=====================================================================")
    print("      FILTRO TOPOLÓGICO QGS: SINCRONIZACIÓN ESPACIO-TEMPORAL       ")
    print("=====================================================================")
    sys.stdout.flush()

    # 1. GENERACIÓN DE SEÑAL
    duration = 1.0  
    sample_rate = 500  
    t = np.linspace(0, duration, sample_rate)
    
    frecuencia_musical = 5.0  
    senal_limpia = np.sin(2 * np.pi * frecuencia_musical * t)
    
    np.random.seed(42)
    # Ruido extremadamente agresivo
    ruido = np.random.normal(0, 0.9, sample_rate) 
    senal_sucia = senal_limpia + ruido

    phases = np.arcsin(np.clip(senal_sucia / np.max(np.abs(senal_sucia)), -1.0, 1.0))
    
    K = 25.0       
    dt = 0.01    
    steps = 150   
    
    # [MÉTRICA TOPOLÓGICA]: Distancia temporal entre muestras
    time_matrix = t[:, np.newaxis] - t
    # Solo acoplamos fuertemente a los vecinos cercanos (sigma = 0.02 segundos)
    W_topo = np.exp(-(time_matrix**2) / (2 * 0.02**2)) 
    
    print(f" -> Ejecutando {steps} pasos con topología local acoplada...")
    t_start = time.time()

    # 3. ACOPLAMIENTO DINÁMICO
    for step in range(steps):
        phase_matrix = phases[:, np.newaxis] - phases
        
        # La fuerza de gravedad se multiplica por la vecindad temporal W_topo
        # Ahora es una red topológica, no una singularidad global
        velocities = -(K / sample_rate) * np.sum(W_topo * np.sin(phase_matrix), axis=1)
        phases += velocities * dt

    t_end = time.time()
    
    senal_filtrada = np.sin(phases)
    
    # Recuperación de ganancia dinámica
    if np.max(np.abs(senal_filtrada)) > 0:
        senal_filtrada = senal_filtrada / np.max(np.abs(senal_filtrada))
    
    senal_limpia /= np.max(np.abs(senal_limpia))

    # 4. REPORTE DE TELEMETRÍA Y COHERENCIA
    print("\n+-------------------------------------------------------------------+")
    print("|                    TELEMETRÍA DE LA SEÑAL (Muestras 50 a 55)     |")
    print("+-------------------------------------------------------------------+")
    print("  Muestra |  Señal Original Limpia | Señal Sucia (Ruido) | Filtrada QGS")
    print("---------------------------------------------------------------------")
    for i in range(50, 56):
        print(f"    #{i}   |       {senal_limpia[i]:.4f}       |       {senal_sucia[i]:.4f}      |    {senal_filtrada[i]:.4f}")
    print("+-------------------------------------------------------------------+")
    
    coherencia_final = np.corrcoef(senal_limpia, senal_filtrada)[0, 1]
    print(f"  Tiempo de Cómputo Malla     : {(t_end - t_start)*1000:.2f} ms")
    print(f"  Coherencia Final de Onda R  : {coherencia_final * 100:.2f}%")
    print("+-------------------------------------------------------------------+")
    
    if coherencia_final > 0.90:
        print("  [STATUS]: [OK] CONVERGENCIA TOPOLÓGICA EXITOSA. Ruido disuelto.")
    else:
        print("  [STATUS]: [WARN] Coherencia insuficiente.")
    print("+-------------------------------------------------------------------+")

if __name__ == '__main__':
    test_topological_audio_sync()