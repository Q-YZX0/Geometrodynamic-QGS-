import numpy as np
import json
import os
import sys

# =====================================================================
# TEST 8: COMPACTIFICACIÓN DIMENSIONAL (Variety de Calabi-Yau 6D)
# =====================================================================

class PhysicalValidator:
    def __init__(self):
        # Constantes físicas reales
        self.REAL_MP_ME_RATIO = 1836.152673  # Relación de masa protón / electrón
        self.REAL_FINE_STRUCTURE = 1 / 137.035999  # Constante de estructura fina (alpha)
        
        # Parámetros del simulador
        self.C_0 = 0.707
        self.dt = 0.05
        self.lr = 0.03
        
    def get_target_coords(self, N):
        # Generar geometría regular circular
        coords = np.zeros((N, 2))
        r = 100.0
        for i in range(N):
            angle = (i * 2 * np.pi / N)
            coords[i] = [r * np.cos(angle), r * np.sin(angle)]
        return coords

    def optimize_particle(self, N, epochs=400):
        """Optimiza un sistema de N nodos para encontrar su estado fundamental de Coherencia"""
        target_coords = self.get_target_coords(N)
        positions = target_coords + np.random.uniform(-10.0, 10.0, (N, 2))
        velocities = np.zeros((N, 2))
        phases = np.random.uniform(0, 2 * np.pi, N)
        natural_frequencies = np.random.uniform(0.8, 1.2, N)
        connections = np.full((N, N), 0.05)
        
        # Pesos de coherencia equilibrados
        w_a, w_b, w_g, w_d = 0.25, 0.25, 0.25, 0.25
        energies = np.ones(N) * 0.5
        
        K = 4.0
        noise = 0.05  # Ruido mínimo de vacío
        
        for epoch in range(epochs):
            # 1. Paso de Kuramoto (Fases)
            new_phases = np.copy(phases)
            for i in range(N):
                coupling = np.sum(connections[i] * np.sin(phases - phases[i]))
                new_phases[i] = (phases[i] + (natural_frequencies[i] + (K / N) * coupling) * self.dt + np.random.uniform(-noise, noise)) % (2 * np.pi)
            phases = new_phases
            
            # 2. Paso Físico (Posiciones)
            for i in range(N):
                fx = (target_coords[i, 0] - positions[i, 0]) * 0.15
                fy = (target_coords[i, 1] - positions[i, 1]) * 0.15
                
                # Repulsión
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
                
                # Energía local
                dist_to_target = np.sqrt(np.sum((positions[i] - target_coords[i])**2))
                energies[i] = energies[i] * 0.95 + max(0.0, 1.0 - dist_to_target / 200.0) * 0.05

            # 3. Retropropagación Inversa (Ajuste del Tensor W_ij y frecuencias)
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

        # Calcular métricas finales de coherencia
        total_dist_err = np.sum(np.sqrt(np.sum((positions - target_coords)**2, axis=1)))
        S = max(0.0, 1.0 - (total_dist_err / N) / 180.0)
        E_mean = np.mean(energies)
        F_raw = np.sqrt(np.sum(np.cos(phases))**2 + np.sum(np.sin(phases))**2) / N
        
        # Winding number topológico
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
        F_penalty = max(0.0, 1.0 - 5.0 * quantization_error)
        F = F_raw * F_penalty
        
        # Enlaces e integridad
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
        
        # Entropía de conexiones
        conn_sum = np.sum(connections)
        if conn_sum > 0:
            probs = connections.flatten() / conn_sum
            entropy = -np.sum(probs * np.log(probs + 1e-12))
            max_entropy = np.log(N * N)
            entropy_norm = entropy / max_entropy if max_entropy > 0 else 0.0
            I = I * (1.0 - 0.25 * entropy_norm)
            
        C = w_a * S + w_b * E_mean + w_g * F + w_d * I
        
        tensor_energy = 0.0
        for i in range(N):
            for j in range(N):
                if i != j:
                    tensor_energy += connections[i, j] * np.cos(phases[i] - phases[j])
                    
        return {
            'N': N,
            'Coherence': C,
            'S': S, 'E': E_mean, 'F': F, 'I': I,
            'Winding': round(winding_number),
            'Winding_Err': quantization_error,
            'TensorEnergy': max(0.01, tensor_energy),
            'AvgConnection': np.mean(connections[connections > 0.1]) if np.any(connections > 0.1) else 0.0
        }

    def run_comparison_test(self):
        print("=====================================================================")
        print("TEST 8: VALIDACIÓN DE COMPACTIFICACIÓN DIMENSIONAL (CY MANIFOLD 6D)")
        print("=====================================================================")
        sys.stdout.flush()
        
        print("Optimizando estructura del Electrón (N=6)...")
        sys.stdout.flush()
        electron_res = self.optimize_particle(N=6, epochs=400)
        
        print("Optimizando estructura del Protón (N=12)...")
        sys.stdout.flush()
        proton_res = self.optimize_particle(N=12, epochs=400)
        
        # A) R_c derivado de la relación de masas Mp/Me:
        # En la teoría de GSC completa, la relación de masas físicas se proyecta 
        # sobre la energía del tensor escalada por el peso del pilar de energía (w_e = 0.25):
        # R_c_mass = ( 0.25 * (E_e / E_p) * (M_p / M_e) )^(1/6)
        r_c_mass = (0.25 * (electron_res['TensorEnergy'] / proton_res['TensorEnergy']) * self.REAL_MP_ME_RATIO) ** (1/6)
        
        # B) R_c derivado de la constante de estructura fina (Alpha):
        # Constante de acoplamiento: Alpha = W_avg / R_c^6
        # R_c_gauge = ( W_avg * 137.035999 )^(1/6)
        r_c_gauge = (electron_res['AvgConnection'] * (1 / self.REAL_FINE_STRUCTURE)) ** (1/6)
        
        gci = (1.0 - abs(r_c_mass - r_c_gauge) / max(r_c_mass, r_c_gauge)) * 100
        
        print("\nVariables Geométricas:")
        print(f"  -> Energía de Enlace del Electrón (E_e): {electron_res['TensorEnergy']:.6f}")
        print(f"  -> Energía de Enlace del Protón (E_p):   {proton_res['TensorEnergy']:.6f}")
        print(f"  -> Acoplamiento Promedio (W_avg):        {electron_res['AvgConnection']:.6f}")
        
        print("\nCálculo de Radios de Compactificación:")
        print(f"  -> R_c derivado de Masas (Mp/Me):  {r_c_mass:.6f} Planck units")
        print(f"  -> R_c derivado de Gauge (Alpha):  {r_c_gauge:.6f} Planck units")
        print(f"  -> Índice de Consistencia Geométrica: {gci:.4f}%")
        
        print("\n" + "-"*65)
        if gci >= 99.0:
            print(f"[OK] ÉXITO: Los dos radios de compactificación coinciden con GCI = {gci:.4f}% >= 99.0%")
        else:
            print(f"[!] ADVERTENCIA: Coincidencia parcial con GCI = {gci:.4f}%")
        print("=====================================================================")
        sys.stdout.flush()

if __name__ == '__main__':
    validator = PhysicalValidator()
    validator.run_comparison_test()
