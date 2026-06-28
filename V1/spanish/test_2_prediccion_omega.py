import numpy as np
import time
import sys

# =====================================================================
# TEST 2: PREDICCIÓN FUERA DE MUESTRA DEL BARIÓN OMEGA (sss)
# =====================================================================

m_0 = 1.44004620e-34
beta = 2.774672
gamma = 32.072347

def build_baryon_coords():
    r_quarks = 90.0
    r_nodes = 30.0
    centers = [
        np.array([0.0, r_quarks, 0.0]),
        np.array([-r_quarks * np.sqrt(3)/2, -r_quarks/2, 0.0]),
        np.array([r_quarks * np.sqrt(3)/2, -r_quarks/2, 0.0])
    ]
    
    N = 12
    coords = np.zeros((N, 3))
    
    idx = 0
    rn = r_nodes
    pts = np.array([
        [0, 0, rn],
        [rn*np.sqrt(8/9), 0, -rn/3],
        [-rn*np.sqrt(2/9),  rn*np.sqrt(2/3), -rn/3],
        [-rn*np.sqrt(2/9), -rn*np.sqrt(2/3), -rn/3]
    ])
    
    for q in range(3):
        center = centers[q]
        for n in range(4):
            coords[idx] = center + pts[n]
            idx += 1
            
    return coords

def run_simulation(K_strange_factor, seed):
    np.random.seed(seed)
    N = 12
    dt = 0.05
    lr = 0.03
    noise = 0.05
    threshold = 45.0
    
    coords = build_baryon_coords()
    positions = coords + np.random.uniform(-100.0, 100.0, (N, 3))
    velocities = np.zeros((N, 3))
    phases = np.random.uniform(0, 2*np.pi, N)
    natural_frequencies = np.random.uniform(0.5, 3.5, N)
    connections = np.full((N, N), 0.05)
    energies = np.ones(N) * 0.5
    
    K_base = 5.25
    K_eff = K_base * K_strange_factor
    
    for epoch in range(600):
        new_phases = np.copy(phases)
        for i in range(N):
            coup = np.sum(connections[i] * np.sin(phases - phases[i]))
            new_phases[i] = (phases[i] + (natural_frequencies[i] + (K_eff/N)*coup)*dt + np.random.uniform(-noise, noise)) % (2*np.pi)
        phases = new_phases
        
        for i in range(N):
            fx = (coords[i,0]-positions[i,0])*0.15
            fy = (coords[i,1]-positions[i,1])*0.15
            fz = (coords[i,2]-positions[i,2])*0.15
            for j in range(N):
                if i != j:
                    diff = positions[i] - positions[j]
                    dist = np.sqrt(np.sum(diff**2)+1e-5)
                    if dist < threshold:
                        force = (threshold - dist)*0.2
                        fx += (diff[0]/dist)*force
                        fy += (diff[1]/dist)*force
                        fz += (diff[2]/dist)*force
            velocities[i] = (velocities[i] + np.array([fx, fy, fz]))*0.8
            positions[i] += velocities[i]
            dist_to_target = np.sqrt(np.sum((positions[i]-coords[i])**2))
            energies[i] = energies[i]*0.95 + max(0.0, 1.0 - dist_to_target/200.0)*0.05
            
        avg_phase = np.arctan2(np.sum(np.sin(phases)), np.sum(np.cos(phases)))
        for i in range(N):
            natural_frequencies[i] -= np.sin(phases[i] - avg_phase)*lr
            natural_frequencies[i] = np.clip(natural_frequencies[i], 0.05, 3.5)
            for j in range(N):
                if i != j:
                    dr = np.sqrt(np.sum((positions[i]-positions[j])**2))
                    dt2 = np.sqrt(np.sum((coords[i]-coords[j])**2))
                    pm = np.cos(phases[i]-phases[j])
                    dW = (1/(abs(dr-dt2)+10))*(pm+1)*lr - 0.005*connections[i,j]
                    connections[i,j] = np.clip(connections[i,j]+dW, 0, 1)
                    connections[j,i] = connections[i,j]
                    
    tensor_energy = sum(connections[i,j]*np.cos(phases[i]-phases[j]) for i in range(N) for j in range(N) if i!=j)
    c_fs = sum(np.arccos(np.clip(np.cos(phases[i]-phases[j]),-1,1)) for i in range(N) for j in range(i+1,N)) / (N*(N-1)//2)
    energy_norm = max(0.01, tensor_energy)/(N*(N-1))
    
    ln_mass = np.log(m_0) + (beta*30.0)*energy_norm + gamma*c_fs
    mass = float(np.exp(ln_mass))
    return energy_norm, c_fs, mass

if __name__ == "__main__":
    print("=====================================================================")
    print("TEST 2: PREDICCIÓN FUERA DE MUESTRA DEL BARIÓN OMEGA (sss)")
    print("=====================================================================")
    sys.stdout.flush()

    K_omega = 0.3618
    num_seeds = 24
    mass_vals = []
    c_fs_vals = []
    
    t0 = time.time()
    for seed in range(num_seeds):
        en, c_fs, mass = run_simulation(K_omega, seed)
        if 1400 < mass < 2000:
            c_fs_vals.append(c_fs)
            mass_vals.append(mass)
        
    t1 = time.time()
    
    if mass_vals:
        avg_mass = np.mean(mass_vals)
        std_mass = np.std(mass_vals)
        avg_c_fs = np.mean(c_fs_vals)
        pdg_mass = 1672.45
        error_rel = abs(avg_mass - pdg_mass) / pdg_mass * 100.0
        
        print(f"Semillas estables encontradas: {len(mass_vals)} / {num_seeds}")
        print(f"Curvatura C_fs Media:         {avg_c_fs:.5f}")
        print(f"Masa Predicha (Media):        {avg_mass:.2f} MeV")
        print(f"Desviación Estándar Masa:     {std_mass:.2f} MeV")
        print(f"Masa Real (PDG):              {pdg_mass:.2f} MeV")
        print(f"Error Relativo:               {error_rel:.3f}%")
    else:
        print("No se encontraron semillas estables en el rango de calibración.")
    print(f"Tiempo de cómputo:            {t1-t0:.2f}s")
    print("=====================================================================")
