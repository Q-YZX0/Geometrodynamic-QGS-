import numpy as np
import matplotlib.pyplot as plt

# --- PARÁMETROS DEL SISTEMA (Basados en QGS) ---
N_nodos = 6          # Estructura leptónica/hexagonal para el chasis (Paper 1)
K_grav = 5.0         # Fuerza de acoplamiento macroscópico (K -> inf en colapso)
dt = 0.05
pasos = 200

# Inicializar fases de los nodos del chasis (theta_i) entre 0 y 2pi
np.random.seed(42)
thetas = np.random.uniform(0, 2 * np.pi, N_nodos)
frecuencias_naturales = np.ones(N_nodos) * 0.1  # omega_i

# Estado de la nave
nave_pos = 0.0
nave_velocidad = 0.0

# Historial para graficar
historial_R = []
historial_pos = []
historial_C_fs = []

print("[START] Iniciando Motor de Resonancia Geodesica QGS...")

for t in range(pasos):
    # 1. Calcular el parámetro de orden R (Coherencia de la burbuja)
    # R = abs(sum(e^{i*theta})) / N
    terminos_fase = np.exp(1j * thetas)
    R = np.abs(np.mean(terminos_fase))
    historial_R.append(R)
    
    # 2. Dinámica de Kuramoto modificada para el chasis (Ecuación 1)
    # dtheta/dt = omega + (K/N) * sum(sin(theta_j - theta_i))
    dthetas = np.zeros(N_nodos)
    for i in range(N_nodos):
        interaccion = np.sum(np.sin(thetas - thetas[i]))
        dthetas[i] = frecuencias_naturales[i] + (K_grav / N_nodos) * interaccion
    
    # Actualizar fases de la "piel inteligente"
    thetas = (thetas + dthetas * dt) % (2 * np.pi)
    
    # 3. Mapeo de la Curvatura de Fubini-Study (C_FS) del vacío local
    # Si R -> 1 (sincronización total), la curvatura local C_FS cae a 0
    C_FS = np.maximum(0.0, 1.0 - R)
    historial_C_fs.append(C_FS)
    
    # 4. PROPULSIÓN POR GRADIENTE:
    # La asimetría inducida (C_FS -> 0 en proa) genera una fuerza de caída libre.
    # A mayor sincronización (R alto), menor C_FS, lo que desboca la velocidad geodésica.
    fuerza_geodesica = R * 2.5  # Empuje debido al ordenamiento del vacío
    nave_velocidad = fuerza_geodesica * (1.0 - C_FS)
    nave_pos += nave_velocidad * dt
    historial_pos.append(nave_pos)

# --- GRAFICAR LA SIMULACIÓN ---
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(10, 8), sharex=True)

# Gráfico 1: Parámetro de Orden R (Sincronización del Motor)
ax1.plot(historial_R, color='cyan', lw=2, label='Coherencia de Fase (R)')
ax1.axhline(0.707, color='red', linestyle='--', label='Umbral Crítico (C0 = 0.707)')
ax1.set_ylabel('Sincronización (R)')
ax1.set_title('Métricas del Motor QGS (Estilo Nave de Rick)')
ax1.grid(True, alpha=0.3)
ax1.legend()

# Gráfico 2: Curvatura de Fubini-Study (C_FS)
ax2.plot(historial_C_fs, color='magenta', lw=2, label='Curvatura Vacío ($C_{FS}$)')
ax2.set_ylabel('Curvatura ($C_{FS}$)')
ax2.grid(True, alpha=0.3)
ax2.legend()

# Gráfico 3: Posición de la Nave (Desplazamiento por Caída Geodésica)
ax3.plot(historial_pos, color='lime', lw=2, label='Posición de la Nave')
ax3.set_xlabel('Tiempo (Pasos de Simulación)')
ax3.set_ylabel('Distancia del Vacío')
ax3.grid(True, alpha=0.3)
ax3.legend()

plt.tight_layout()
# Por esto:
plt.savefig('simulacion_qgs.png', dpi=300)
print("[OK] Grafico guardado como 'simulacion_qgs.png'")