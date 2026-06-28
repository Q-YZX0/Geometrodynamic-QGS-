import numpy as np
import time
import sys

# =====================================================================
# TEST 1: PRUEBA DE ESCALADO GEOMÉTRICO SIMÉTRICO (N=12, N=24, N=48)
# =====================================================================

m_0 = 1.44004620e-34
beta = 2.774672
gamma = 32.072347

def build_symmetric_coords(nodes_per_quark):
    r_quarks = 90.0
    r_nodes = 30.0
    centers = [
        np.array([0.0, r_quarks, 0.0]),
        np.array([-r_quarks * np.sqrt(3)/2, -r_quarks/2, 0.0]),
        np.array([r_quarks * np.sqrt(3)/2, -r_quarks/2, 0.0])
    ]
    
    total_nodes = 3 * nodes_per_quark
    coords = np.zeros((total_nodes, 3))
    
    idx = 0
    for q in range(3):
        center = centers[q]
        if nodes_per_quark == 4:
            rn = r_nodes
            pts = np.array([
                [0, 0, rn],
                [rn*np.sqrt(8/9), 0, -rn/3],
                [-rn*np.sqrt(2/9),  rn*np.sqrt(2/3), -rn/3],
                [-rn*np.sqrt(2/9), -rn*np.sqrt(2/3), -rn/3]
            ])
        elif nodes_per_quark == 8:
            s = r_nodes / np.sqrt(3)
            pts = np.array([[x, y, z] for x in [-s, s] for y in [-s, s] for z in [-s, s]])
        elif nodes_per_quark == 16:
            s = r_nodes / np.sqrt(3)
            cube1 = np.array([[x, y, z] for x in [-s, s] for y in [-s, s] for z in [-s, s]])
            theta = np.pi / 4.0
            cos_t, sin_t = np.cos(theta), np.sin(theta)
            R = np.array([
                [cos_t, -sin_t, 0],
                [sin_t,  cos_t, 0],
                [0,      0,     1]
            ])
            cube2 = np.dot(cube1, R.T)
            pts = np.vstack([cube1, cube2])
        else:
            raise ValueError("Soporte geométrico exclusivo para 4, 8 o 16 nodos por quark.")
            
        for n in range(nodes_per_quark):
            coords[idx] = center + pts[n]
            idx += 1
            
    return coords

def run_simulation(N, coords, seed):
    np.random.seed(seed)
    dt = 0.05
    lr = 0.03
    noise = 0.05
    threshold = 45.0
    
    positions = coords + np.random.uniform(-100.0, 100.0, (N, 3))
    velocities = np.zeros((N, 3))
    phases = np.random.uniform(0, 2*np.pi, N)
    natural_frequencies = np.random.uniform(0.5, 3.5, N)
    connections = np.full((N, N), 0.05)
    energies = np.ones(N) * 0.5
    
    K_base = 5.25
    
    for epoch in range(600):
        new_phases = np.copy(phases)
        for i in range(N):
            coup = np.sum(connections[i] * np.sin(phases - phases[i]))
            new_phases[i] = (phases[i] + (natural_frequencies[i] + (K_base/N)*coup)*dt + np.random.uniform(-noise, noise)) % (2*np.pi)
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
    print("TEST 1: PRUEBA DE ESCALADO FÍSICO Y LÍMITE CONTINUO (N=12, N=24, N=48)")
    print("=====================================================================")
    sys.stdout.flush()

    resolutions = [4, 8, 16]
    num_seeds = 2
    stds_c_fs = []
    
    for res in resolutions:
        N_total = 3 * res
        coords = build_symmetric_coords(res)
        c_fs_vals = []
        mass_vals = []
        
        t0 = time.time()
        for seed in range(num_seeds):
            en, c_fs, mass = run_simulation(N_total, coords, seed)
            c_fs_vals.append(c_fs)
            if mass < 2000:
                mass_vals.append(mass)
                
        t1 = time.time()
        std_c = np.std(c_fs_vals)
        stds_c_fs.append(std_c)
        avg_mass = np.mean(mass_vals) if mass_vals else 0.0
        std_mass = np.std(mass_vals) if mass_vals else 0.0
        
        print(f"Resolución N = {N_total:2d} | Nodos/Quark: {res:2d}")
        print(f"  Curvatura C_fs Media:  {np.mean(c_fs_vals):.4f} | Desviación Estándar C_fs: {std_c:.5f}")
        if mass_vals:
            print(f"  Masa Media Fund:      {avg_mass:7.2f} MeV | Desviación Estándar Masa: {std_mass:6.2f} MeV")
        else:
            print(f"  Masa Media Fund:       No Conv. | Desviación Estándar Masa:  No Conv.")
        print(f"  Tiempo:               {t1-t0:.2f}s")
        sys.stdout.flush()

    print("=====================================================================")
    print("ANÁLISIS DE ESCALADO (Relación de fluctuación medida vs teórica 1/sqrt(N)):")
    print("=====================================================================")
    print(f"Teórica N=24/N=12: {np.sqrt(12/24):.4f} | Medida: {stds_c_fs[1]/stds_c_fs[0]:.4f}")
    print(f"Teórica N=48/N=12: {np.sqrt(12/48):.4f} | Medida: {stds_c_fs[2]/stds_c_fs[0]:.4f}")
    print("=====================================================================")
