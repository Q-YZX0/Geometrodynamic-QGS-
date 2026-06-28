import numpy as np

def run_gibbs_qgs_test():
    # 1. Parámetros del Ensamble de Gibbs y QGS
    M_sys = 100       # Número de sistemas virtuales en el Ensamble de Gibbs
    N_nodes = 6       # Nodos por sistema (Topología leptónica T^6)
    
    K = 6.45832177    # K_base topológico
    eta = 0.03        # Aprendizaje Hebbiano
    delta = 0.005     # Decaimiento
    dt = 0.01
    epochs = 100
    kT = 0.5          # Temperatura del baño térmico (Escala de ruido de Gibbs)
    
    print(f"=== Inicializando Ensamble de Gibbs-QGS ===")
    print(f"Evolucionando {M_sys} sistemas macroscópicos en paralelo bajo ruido kT = {kT}\n")
    
    # Inicializar el espacio de fases para todo el ensamble (M_sys, N_nodes)
    ensemble_theta = np.random.uniform(0, 2 * np.pi, (M_sys, N_nodes))
    
    # Inicializar matrices de conectividad Hebbiana para cada sistema del ensamble
    ensemble_W = np.random.uniform(0.1, 0.5, (M_sys, N_nodes, N_nodes))
    for m in range(M_sys):
        np.fill_diagonal(ensemble_W[m], 0)
        
    # 2. Bucle de evolución temporal del Ensamble
    for epoch in range(1, epochs + 1):
        # Calcular el parámetro de orden R promedio de todo el ensamble (Función de Partición macroscópica)
        R_per_system = np.abs(np.sum(np.exp(1j * ensemble_theta), axis=1)) / N_nodes
        R_ensemble_mean = np.mean(R_per_system)
        
        # Calcular el potencial de Lyapunov promedio de Gibbs (Energía libre del ensamble)
        V_total = 0
        
        # Vectorizar la evolución de cada sistema dentro del ensamble
        for m in range(M_sys):
            theta = ensemble_theta[m]
            W = ensemble_W[m]
            
            # Dinámica de fase con ruido indexado por la temperatura de Gibbs (kT)
            d_theta = np.zeros(N_nodes)
            for i in range(N_nodes):
                sin_sum = np.sum(W[i, :] * np.sin(theta - theta[i]))
                # El ruido térmico del baño de Gibbs depende directamente de sqrt(kT)
                thermal_noise = np.random.normal(0, np.sqrt(kT))
                d_theta[i] = (K / N_nodes) * sin_sum + thermal_noise
                
            ensemble_theta[m] = (theta + d_theta * dt) % (2 * np.pi)
            
            # Actualización Hebbiana de la métrica interna de este microestado
            theta_i, theta_j = ensemble_theta[m][:, None], ensemble_theta[m][None, :]
            dW = ((np.cos(theta_i - theta_j) + 1) / 10.0) * eta - delta * W
            ensemble_W[m] = np.clip(W + dW * dt, 0, 1)
            np.fill_diagonal(ensemble_W[m], 0)
            
            # Sumar al potencial global
            V_total += - (K / (2 * N_nodes)) * np.sum(ensemble_W[m] * np.cos(theta_i - theta_j))
            
        V_ensemble_mean = V_total / M_sys
        
        if epoch == 1 or epoch % 25 == 0 or epoch == epochs:
            # Calculamos la varianza (dispersión) de los estados de Gibbs. 
            # Si decae, QGS está venciendo a la entropía térmica.
            phase_variance = np.var(ensemble_theta)
            print(f"Epoch {epoch:3d} | Coherencia Media <R>: {R_ensemble_mean:.4f} | Energía Gibbs <V>: {V_ensemble_mean:8.4f} | Dispersión del Ensamble: {phase_variance:.4f}")

    print("\n=== Resultado del Ensamble ===")
    print(f"¿El motor QGS ordenó el ensamble contra el ruido térmico?: {R_ensemble_mean >= 0.707}")
    print(f"Dispersión final de fases (Entropía geométrica reducida): {phase_variance:.4f}")

if __name__ == "__main__":
    run_gibbs_qgs_test()