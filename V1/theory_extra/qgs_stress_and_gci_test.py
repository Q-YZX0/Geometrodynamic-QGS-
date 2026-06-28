import numpy as np

def run_qgs_stress_and_gci_test():
    # 1. Configuración de parámetros QGS (12 nodos, Barión Mesh)
    N_quarks = 3
    Nodes_per_quark = 4
    N = N_quarks * Nodes_per_quark  # N = 12
    
    K = 6.45832177                  # K_base [cite: 247]
    eta = 0.03                      # Tasa de aprendizaje Hebbiano [cite: 118]
    delta = 0.005                   # Decaimiento métrico [cite: 118]
    dt = 0.01                       # Paso de integración
    epochs = 300                    # Extendemos para ver la recuperación
    
    print("=== Lanzando Test de Estrés Temporal y Cálculo de GCI ===")
    
    # Inicialización idéntica
    np.random.seed(42)  # Fijamos semilla para consistencia en el análisis
    theta = np.random.uniform(0, 2 * np.pi, N)
    
    W_quark = np.random.uniform(0.1, 0.3, (N_quarks, N_quarks))
    J_4 = np.ones((Nodes_per_quark, Nodes_per_quark))
    W_intra = np.random.uniform(0.4, 0.6, (Nodes_per_quark, Nodes_per_quark))
    I_3 = np.eye(N_quarks)
    
    # Matriz estructurada inicial W = W_quark ⊗ J_4 + I_3 ⊗ W_intra 
    W = np.kron(W_quark, J_4) + np.kron(I_3, W_intra)
    np.fill_diagonal(W, 0)
    
    # Guardamos métricas para evaluar radios equivalentes al final
    W_history = []

    for epoch in range(1, epochs + 1):
        # --- INYECCIÓN DE PERTURBACIÓN MASIVA (Epoch 151) ---
        if epoch == 151:
            print("\n!!! CRASH DE FASE !!! Inyectando fluctuación cuántica masiva (Ruido x100)")
            theta = (theta + np.random.uniform(-np.pi, np.pi, N)) % (2 * np.pi)
            
        # Evolución de fases (Kuramoto con ruido estándar)
        d_theta = np.zeros(N)
        for i in range(N):
            sin_sum = np.sum(W[i, :] * np.sin(theta - theta[i]))
            # En el epoch del crash multiplicamos el ruido de fondo instantáneo
            noise_scale = 5.0 if epoch == 151 else 0.05
            noise = np.random.normal(0, noise_scale)
            d_theta[i] = (K / N) * sin_sum + noise
            
        theta = (theta + d_theta * dt) % (2 * np.pi)
        
        # Dinámica Hebbiana de la métrica
        theta_i, theta_j = theta[:, None], theta[None, :]
        dW = ((np.cos(theta_i - theta_j) + 1) / 10.0) * eta - delta * W
        W = np.clip(W + dW * dt, 0, 1)
        np.fill_diagonal(W, 0)
        
        # Guardar estado para cálculo final de GCI
        if epoch > 250:
            W_history.append(W.copy())
            
        # Métricas de control
        R = np.abs(np.sum(np.exp(1j * theta))) / N
        V = - (K / (2 * N)) * np.sum(W * np.cos(theta_i - theta_j))
        
        if epoch in [1, 150, 151, 152, 200, 300]:
            print(f"Epoch {epoch:3d} | Coherencia R: {R:.4f} | Lyapunov V: {V:8.4f}")

    # 5. CÁLCULO DEL GCI (Geometric Consistency Index) 
    # Extraemos las dos escalas métricas de la red estabilizada (Inter-quark vs Intra-quark)
    W_final = np.mean(W_history, axis=0)
    
    # Radio equivalente de acoplamiento interno (Intra-quark)
    R_intra = np.mean(W_final[0:4, 0:4][W_final[0:4, 0:4] > 0])
    # Radio equivalente de acoplamiento externo (Inter-quark)
    R_inter = np.mean(W_final[0:4, 4:8])
    
    # Indexación de consistencia geométrica 
    GCI = (1.0 - (abs(R_intra - R_inter) / max(R_intra, R_inter))) * 100.0
    
    print("\n=== Análisis Geométrico Post-Estrés ===")
    print(f"Métrica de Acoplamiento Interno (R_intra): {R_intra:.6f}")
    print(f"Métrica de Acoplamiento Externo (R_inter): {R_inter:.6f}")
    print(f"GCI de la Red Neuronal: {GCI:.3f}%")

if __name__ == "__main__":
    run_qgs_stress_and_gci_test()