import numpy as np

def calcular_acoplamiento_optimizado(N, alpha, c_sabor, delta_red):
    """
    Calcula la optimización analítica de la constante de acoplamiento efectivo K_eff
    para la transferencia de fase en la malla del superconductor (Basado en Sección 10).
    """
    # Constante base del vacío según ecuación 34 del paper
    K_base = 2 * np.pi + 24 * alpha
    
    # Proyección matemática de simetría (Gell-Mann para N=12 o N=6)
    g_8 = 1.0 / (2 * np.sqrt(3))
    
    # Ecuación de escalamiento de tamaño finito optimizada (Ecuación 38)
    K_effective = K_base * g_8 * (1.0 + c_sabor * delta_red * alpha)
    
    return K_effective

# --- VALORES DUROS EXTRAÍDOS DEL DOCUMENTO ---
alpha_codata = 1.0 / 137.035999   # Constante de estructura fina [cite: 80]
N_nodos = 12                       # Malla bariónica/hadrónica [cite: 73, 190]
c_strange = 2.5                    # Coeficiente para (|S|=1, I=1) [cite: 165]
delta_red_12 = 1.0 - (np.pi / (4 * (N_nodos**3)))  # Corrección de red [cite: 191]

K_opt = calcular_acoplamiento_optimizado(N_nodos, alpha_codata, c_strange, delta_red_12)

print(f"✅ Factor de Acoplamiento Optimizado para el Material (K_eff): {K_opt:.8f}")