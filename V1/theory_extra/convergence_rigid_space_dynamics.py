"""
Quantum Geometrodynamics of Phase Synchronization (QGS) vs. Rigid Holographic Codes
Proof of Concept: Non-Linear Phase Attractor Convergence and Dispersed Phase Storage.
Author: Yean F. Abadia
Date: June 2026
"""
# Note on Conceptual Convergence: 
# This simulation's behavior (non-linear phase flexibility and information storage in defects) 
# correlates with recent theoretical insights by Charles Cao et al. (Virginia Tech) 
# on how "quantum magic" and code imperfections allow spacetime to bend and generate gravity.

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

# ---------------------------------------------------------
# 1. PARAMETERS & INITIAL CONDITIONS (Baryon Topology)
# ---------------------------------------------------------
N = 12  # Number of vacuum nodes (N=12 for the baryon mesh)
t_span = (0, 20)
t_eval = np.linspace(t_span[0], t_span[1], 300)

# Stochastic initial phase distribution (Vacuum noise floor simulation)
np.random.seed(42)
initial_phases = np.random.uniform(0, 2 * np.pi, N)

# Establish primordial topological distances D_ij on a metric ring
coords = np.array([[np.cos(2 * np.pi * i / N), np.sin(2 * np.pi * i / N)] for i in range(N)])
D = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        D[i, j] = np.linalg.norm(coords[i] - coords[j]) + 0.1  # Prevent division by zero

# ---------------------------------------------------------
# 2. MODEL A: RIGID QUANTUM CODE (Standard Clifford / No "Magic")
# ---------------------------------------------------------
# Represents standard static holographic entanglement without non-linear flexibility.
def rigid_space_dynamics(t, y):
    return np.zeros(N)  # Phases remain frozen in structural rigidity

# ---------------------------------------------------------
# 3. MODEL B: QGS ENGINE (Non-Linear Hebbian Phase Flow)
# ---------------------------------------------------------
# Implements: \dot{\theta}_i = -(K/N) * \sum W_ij * sin(\theta_i - \theta_j)
# Steady-state equilibrium Hebbian tensor: W_ij* = 2\eta / (\delta * D_ij)
K = 5.0
eta = 0.03    # Quantum learning rate
delta = 0.005  # Metric decay factor

W_qgs = (2 * eta) / (delta * D)
np.fill_diagonal(W_qgs, 0)  # Zero self-coupling

def qgs_dynamics(t, y):
    dydt = np.zeros(N)
    for i in range(N):
        # Non-linear phase coupling rule (Analogous to Quantum Magic flex)
        interaction = W_qgs[i, :] * np.sin(y - y[i])
        dydt[i] = -(K / N) * np.sum(interaction)
    return dydt

# ---------------------------------------------------------
# 4. SIMULATION EXECUTION & OBSERVABLES
# ---------------------------------------------------------
sol_rigid = solve_ivp(rigid_space_dynamics, t_span, initial_phases, t_eval=t_eval)
sol_qgs = solve_ivp(qgs_dynamics, t_span, initial_phases, t_eval=t_eval)

# Compute Kuramoto Global Order Parameter R(t)
# R = (1/N) * | \sum e^{i\theta_j} |
R_rigid = [np.abs(np.mean(np.exp(1j * sol_rigid.y[:, t_idx]))) for t_idx in range(len(t_eval))]
R_qgs = [np.abs(np.mean(np.exp(1j * sol_qgs.y[:, t_idx]))) for t_idx in range(len(t_eval))]

# ---------------------------------------------------------
# 5. VISUALIZATION & GEOMETRIC RENDERING
# ---------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Plot 1: QGS Phase Attractor Convergence
for i in range(N):
    axes[0].plot(t_eval, np.mod(sol_qgs.y[i, :], 2 * np.pi), alpha=0.6, linewidth=1.5)
axes[0].set_title("Phase Evolution in QGS (Convergence to Attractor)", fontsize=12, fontweight='bold')
axes[0].set_xlabel("Time (t)", fontsize=10)
axes[0].set_ylabel("Phase (Rad)", fontsize=10)
axes[0].grid(True, linestyle=':', alpha=0.6)

# Plot 2: Global Order Parameter R(t) Comparison
axes[1].plot(t_eval, R_rigid, 'r--', label="Rigid Clifford Code (Static R)", linewidth=2)
axes[1].plot(t_eval, R_qgs, 'b-', label="QGS Engine (Topological Phase Transition R -> 0)", linewidth=2)
axes[1].set_title("Global Order Parameter R(t) (Vacuum Coherence)", fontsize=12, fontweight='bold')
axes[1].set_xlabel("Time (t)", fontsize=10)
axes[1].set_ylabel("Global Order (R)", fontsize=10)
axes[1].legend(loc="center right")
axes[1].grid(True, linestyle=':', alpha=0.6)

plt.tight_layout()

# Save output to disk due to non-interactive environment fallback
output_path = "qgs_simulation_output.png"
plt.savefig(output_path, dpi=300)
print(f"[SUCCESS] Simulation completed. Visual output saved to: '{output_path}'")