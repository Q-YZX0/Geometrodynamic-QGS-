import numpy as np
import sys
import time

# =====================================================================
# SIMULADOR QGS: RECONSTRUCCIÓN DE VIDEO CON TENSOR COMPLETO (ESPACIO + FASE)
# =====================================================================

def test_video_frame_sync_final():
    print("=====================================================================")
    print("      PROTOTIPO QGS: RECONSTRUCCIÓN DE VIDEO (TENSOR COMPLETO)       ")
    print("=====================================================================")
    sys.stdout.flush()

    # 1. FOTOGRAMA ORIGINAL (20x20)
    size = 20
    x = np.linspace(-2, 2, size)
    y = np.linspace(-2, 2, size)
    X, Y = np.meshgrid(x, y)
    
    frame_limpio = np.sin(X**2 + Y**2)
    frame_limpio = (frame_limpio - frame_limpio.min()) / (frame_limpio.max() - frame_limpio.min())

    # 2. SEÑAL DE TRANSMISIÓN CORRUPTA (Estática realista de red)
    np.random.seed(42)
    ruido_red = np.random.normal(0, 0.5, (size, size)) 
    frame_sucio = frame_limpio + ruido_red
    frame_sucio = np.clip((frame_sucio - frame_sucio.min()) / (frame_sucio.max() - frame_sucio.min()), 0, 1)

    pixels_flat = frame_sucio.flatten()
    phases = np.arcsin(np.clip(pixels_flat * 2 - 1, -1.0, 1.0))
    N_pixels = size * size

    # 3. TENSOR ESPACIAL (W_space)
    pos_x, pos_y = np.meshgrid(np.arange(size), np.arange(size))
    dist_x = pos_x.flatten()[:, np.newaxis] - pos_x.flatten()
    dist_y = pos_y.flatten()[:, np.newaxis] - pos_y.flatten()
    
    sigma_space = 1.2
    W_space = np.exp(-(dist_x**2 + dist_y**2) / (2 * sigma_space**2))

    K = 25.0
    dt = 0.01
    steps = 150

    print(" -> Aplicando Tensor Geometrodinámico Completo (Espacio + Fase)...")
    t_start = time.time()

    # 4. MOTOR QGS BIFÁSICO
    for _ in range(steps):
        phase_matrix = phases[:, np.newaxis] - phases
        
        # [NUEVA LEY FÍSICA]: TENSOR HEBBIANO
        # Desconecta gravitacionalmente a los píxeles que son puro ruido caótico
        sigma_phase = 0.8
        W_hebbian = np.exp(-(phase_matrix**2) / (2 * sigma_phase**2))
        
        # Gravedad Efectiva = Geometría Espacial x Afinidad de Información
        W_total = W_space * W_hebbian
        
        velocities = -(K / N_pixels) * np.sum(W_total * np.sin(phase_matrix), axis=1)
        phases += velocities * dt

    t_end = time.time()

    # 5. RECONSTRUCCIÓN
    frame_filtrado = (np.sin(phases) + 1) / 2
    frame_filtrado = frame_filtrado.reshape((size, size))
    frame_filtrado = (frame_filtrado - frame_filtrado.min()) / (frame_filtrado.max() - frame_filtrado.min())

    # RENDERIZADO ASCII SEGURO
    def render_ascii(matrix, title):
        chars = [" ", ".", "-", "=", "+", "*", "#", "%", "@"]
        print(f"\n--- {title} ---")
        for row in matrix:
            # Mapeo seguro para evitar desbordamientos del array
            line = "".join([chars[int(np.clip(p, 0, 0.99) * len(chars))] for p in row])
            print(line)

    render_ascii(frame_limpio, "1. FOTOGRAMA ORIGINAL EN EMISOR")
    render_ascii(frame_sucio, "2. FOTOGRAMA CORRUPTO EN TRANSMISIÓN")
    render_ascii(frame_filtrado, "3. RECONSTRUCCIÓN CON TENSOR COMPLETO")

    coherencia = np.corrcoef(frame_limpio.flatten(), frame_filtrado.flatten())[0, 1]
    print("\n+-------------------------------------------------------------------+")
    print(f"  Tiempo de Cómputo de Matriz de Video : {(t_end - t_start)*1000:.2f} ms")
    print(f"  Fidelidad de Imagen Recuperada R     : {coherencia * 100:.2f}%")
    print("+-------------------------------------------------------------------+")
    
    if coherencia > 0.85:
        print("  [STATUS]: [OK] REDUNDANCIA CUÁNTICA ESTABLE. Video restaurado.")
    print("+-------------------------------------------------------------------+")

if __name__ == '__main__':
    test_video_frame_sync_final()