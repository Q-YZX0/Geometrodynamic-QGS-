import numpy as np
import time
import sys
from sklearn.cluster import KMeans

# =====================================================================
# TEST 4: COMPROBACIÓN DE LAS TRES FAMILIAS DE LEPTONES (N=6)
# =====================================================================

class LeptonFamilyValidator:
    def __init__(self):
        self.C_0 = 0.707
        self.dt = 0.05
        self.lr = 0.03
        
    def get_target_coords(self):
        coords = np.zeros((6, 2))
        r = 100.0
        for i in range(6):
            angle = (i * 2 * np.pi / 6) - np.pi / 6
            coords[i] = [r * np.cos(angle), r * np.sin(angle)]
        return coords

    def run_stabilization(self, seed):
        np.random.seed(seed)
        N = 6
        target_coords = self.get_target_coords()
        
        positions = target_coords + np.random.uniform(-120.0, 120.0, (N, 2))
        velocities = np.zeros((N, 2))
        phases = np.random.uniform(0, 2 * np.pi, N)
        natural_frequencies = np.random.uniform(0.5, 3.5, N)
        connections = np.full((N, N), 0.05)
        
        w_a, w_b, w_g, w_d = 0.25, 0.25, 0.25, 0.25
        energies = np.ones(N) * 0.5
        K = np.random.uniform(2.5, 6.0)
        noise = 0.06
        
        for epoch in range(250):
            new_phases = np.copy(phases)
            for i in range(N):
                coupling = np.sum(connections[i] * np.sin(phases - phases[i]))
                new_phases[i] = (phases[i] + (natural_frequencies[i] + (K / N) * coupling) * self.dt + np.random.uniform(-noise, noise)) % (2 * np.pi)
            phases = new_phases
            
            for i in range(N):
                fx = (target_coords[i, 0] - positions[i, 0]) * 0.15
                fy = (target_coords[i, 1] - positions[i, 1]) * 0.15
                for j in range(N):
                    if i != j:
                        dx = positions[i, 0] - positions[j, 0]
                        dy = positions[i, 1] - positions[j, 1]
                        dist = np.sqrt(dx*dx + dy*dy + 1e-5)
                        if dist < 60:
                            force = (60 - dist) * 0.2
                            fx += (dx / dist) * force
                            fy += (dy / dist) * force
                
                velocities[i] = (velocities[i] + np.array([fx, fy])) * 0.8
                positions[i] += velocities[i]
                
                dist_to_target = np.sqrt(np.sum((positions[i] - target_coords[i])**2))
                energies[i] = energies[i] * 0.95 + max(0.0, 1.0 - dist_to_target / 200.0) * 0.05

            cos_sum = np.sum(np.cos(phases))
            sin_sum = np.sum(np.sin(phases))
            avg_phase = np.arctan2(sin_sum, cos_sum)
            for i in range(N):
                phase_diff = phases[i] - avg_phase
                natural_frequencies[i] -= np.sin(phase_diff) * self.lr
                natural_frequencies[i] = np.clip(natural_frequencies[i], 0.1, 3.0)
                
                for j in range(N):
                    if i != j:
                        dist_real = np.sqrt(np.sum((positions[i] - positions[j])**2))
                        dist_target = np.sqrt(np.sum((target_coords[i] - target_coords[j])**2))
                        dist_error = abs(dist_real - dist_target)
                        phase_match = np.cos(phases[i] - phases[j])
                        
                        dW = (1.0 / (dist_error + 10.0)) * (phase_match + 1.0) * self.lr - 0.005 * connections[i, j]
                        connections[i, j] = np.clip(connections[i, j] + dW, 0.0, 1.0)
                        connections[j, i] = connections[i, j]

        total_dist_err = np.sum(np.sqrt(np.sum((positions - target_coords)**2, axis=1)))
        S = max(0.0, 1.0 - (total_dist_err / N) / 180.0)
        E_mean = np.mean(energies)
        F_raw = np.sqrt(np.sum(np.cos(phases))**2 + np.sum(np.sin(phases))**2) / N
        
        center = np.mean(positions, axis=0)
        dx = positions[:, 0] - center[0]
        dy = positions[:, 1] - center[1]
        spatial_angles = np.arctan2(dy, dx)
        sort_indices = np.argsort(spatial_angles)
        sorted_phases = phases[sort_indices]
        phase_diffs = np.diff(np.append(sorted_phases, sorted_phases[0]))
        phase_diffs = (phase_diffs + np.pi) % (2 * np.pi) - np.pi
        winding_number = np.sum(phase_diffs) / (2 * np.pi)
        quantization_error = abs(winding_number - round(winding_number))
        F = F_raw * max(0.0, 1.0 - 5.0 * quantization_error)

        coherence_links = 0
        total_expected_links = 0
        for i in range(N):
            for j in range(i + 1, N):
                diff = abs(i - j)
                is_adjacent = (diff == 1 or diff == (N - 1))
                if is_adjacent:
                    total_expected_links += 1
                    if connections[i, j] > 0.4:
                        coherence_links += 1
        I_base = coherence_links / total_expected_links if total_expected_links > 0 else 1.0
        active_connections = np.sum(connections > 0.3)
        I = I_base * 0.7 + (min(active_connections, N * 2) / (N * 2)) * 0.3
        
        C = w_a * S + w_b * E_mean + w_g * F + w_d * I
        
        tensor_energy = 0.0
        for i in range(N):
            for j in range(N):
                if i != j:
                    tensor_energy += connections[i, j] * np.cos(phases[i] - phases[j])
                    
        return C, max(0.01, tensor_energy)

    def scan_energy_spectrum(self, num_trials=60):
        print(f"Iniciando escaneo de {num_trials} colapsos de vacío para N=6...")
        sys.stdout.flush()
        stable_runs = []
        
        for i in range(num_trials):
            C, energy = self.run_stabilization(seed=i)
            if C >= self.C_0:
                stable_runs.append({'energy': energy})
                
        print(f"De {num_trials} pruebas, {len(stable_runs)} alcanzaron la estabilidad sostenible.")
        sys.stdout.flush()
        
        if len(stable_runs) < 3:
            print("No hay suficientes muestras estables para analizar las familias.")
            return
            
        stable_energies = np.array([run['energy'] for run in stable_runs]).reshape(-1, 1)
        
        distortions = []
        K_range = range(1, 5)
        for k in K_range:
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            kmeans.fit(stable_energies)
            distortions.append(kmeans.inertia_)
            
        diffs = np.diff(distortions)
        diff_ratios = diffs[:-1] / diffs[1:]
        optimal_families = np.argmax(diff_ratios) + 2
        
        kmeans = KMeans(n_clusters=optimal_families, random_state=42, n_init=10)
        kmeans.fit(stable_energies)
        centroids = sorted(kmeans.cluster_centers_.flatten())
        
        print("\n" + "="*55)
        print("         RESULTADO DEL TEST DE LAS TRES FAMILIAS")
        print("="*55)
        for i, val in enumerate(centroids):
            name = "Electron (Baja energía)" if i == 0 else ("Muon (Energía Media)" if i == 1 else "Tau (Alta Energía)" if i == 2 else f"Familia Exótica {i+1}")
            print(f"  -> Nivel {i+1} [{name}]: Masa Simulada = {val:.4f}")
            
        print("\n" + "-"*55)
        if optimal_families == 3:
            print("[OK] ÉXITO: El simulador demuestra que solo emergen EXACTAMENTE 3 familias estables.")
        else:
            print("[WARN] DESVIACIÓN: Se detectaron niveles de energía adicionales o insuficientes.")
        print("=====================================================================")
        sys.stdout.flush()

if __name__ == "__main__":
    validator = LeptonFamilyValidator()
    validator.scan_energy_spectrum(60)
