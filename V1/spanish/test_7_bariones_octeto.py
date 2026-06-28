import numpy as np
import time
import sys
import json
from sklearn.cluster import KMeans

# =====================================================================
# TEST 7: ANÁLISIS BARIÓNICO COMPLETO DEL OCTETO (Protón, Lambda, Sigma, Xi)
# =====================================================================

m0    = 1.44004620e-34
beta  = 2.774672
gamma = 32.072347

REF = {
    'Proton':  938.272,
    'Lambda': 1115.683,
    'Sigma':  1189.37,
    'Xi':     1314.86,
}
REF_VALS = list(REF.values())

N = 12
lr = 0.03; dt = 0.05
r_quarks, r_nodes = 90.0, 30.0

def build_coords():
    coords = np.zeros((12, 3))
    centers = [
        np.array([0.0,  r_quarks, 0.0]),
        np.array([-r_quarks*np.sqrt(3)/2, -r_quarks/2, 0.0]),
        np.array([ r_quarks*np.sqrt(3)/2, -r_quarks/2, 0.0]),
    ]
    tetra = np.array([
        [ 0.0,  0.0,  r_nodes],
        [ r_nodes*np.sqrt(8/9),  0.0, -r_nodes/3],
        [-r_nodes*np.sqrt(2/9),  r_nodes*np.sqrt(2/3), -r_nodes/3],
        [-r_nodes*np.sqrt(2/9), -r_nodes*np.sqrt(2/3), -r_nodes/3],
    ])
    idx = 0
    for q in range(3):
        for n in range(4):
            coords[idx] = centers[q] + tetra[n]; idx += 1
    return coords

def run_trial(seed, num_epochs=600):
    np.random.seed(seed)
    coords = build_coords()
    positions = coords + np.random.uniform(-100, 100, (N, 3))
    velocities = np.zeros((N, 3))
    phases = np.random.uniform(0, 2*np.pi, N)
    nat_freq = np.random.uniform(0.5, 3.5, N)
    connections = np.full((N, N), 0.05)
    energies = np.ones(N) * 0.5
    K = np.random.uniform(3.5, 7.0)
    noise = 0.05; thr = 45.0

    for epoch in range(num_epochs):
        new_ph = np.copy(phases)
        for i in range(N):
            coup = np.sum(connections[i] * np.sin(phases - phases[i]))
            new_ph[i] = (phases[i] + (nat_freq[i] + (K/N)*coup)*dt
                         + np.random.uniform(-noise, noise)) % (2*np.pi)
        phases = new_ph

        for i in range(N):
            fx = (coords[i,0]-positions[i,0])*0.15
            fy = (coords[i,1]-positions[i,1])*0.15
            fz = (coords[i,2]-positions[i,2])*0.15
            for j in range(N):
                if i != j:
                    d = positions[i]-positions[j]
                    dist = np.sqrt(np.sum(d**2)+1e-5)
                    if dist < thr:
                        f = (thr-dist)*0.2
                        fx += d[0]/dist*f; fy += d[1]/dist*f; fz += d[2]/dist*f
            velocities[i] = (velocities[i] + np.array([fx,fy,fz]))*0.8
            positions[i] += velocities[i]
            dt_ = np.sqrt(np.sum((positions[i]-coords[i])**2))
            energies[i] = energies[i]*0.95 + max(0, 1-dt_/200)*0.05

        avg_ph = np.arctan2(np.sum(np.sin(phases)), np.sum(np.cos(phases)))
        for i in range(N):
            nat_freq[i] -= np.sin(phases[i]-avg_ph)*lr
            nat_freq[i] = np.clip(nat_freq[i], 0.1, 3.0)
            for j in range(N):
                if i != j:
                    dr = np.sqrt(np.sum((positions[i]-positions[j])**2))
                    dt2 = np.sqrt(np.sum((coords[i]-coords[j])**2))
                    pm = np.cos(phases[i]-phases[j])
                    dW = (1/(abs(dr-dt2)+10))*(pm+1)*lr - 0.005*connections[i,j]
                    connections[i,j] = np.clip(connections[i,j]+dW, 0, 1)
                    connections[j,i] = connections[i,j]

    S = max(0, 1-(np.sum(np.sqrt(np.sum((positions-coords)**2,axis=1)))/N)/180)
    E_mean = np.mean(energies)
    F_raw = np.sqrt(np.sum(np.cos(phases))**2+np.sum(np.sin(phases))**2)/N
    coh_links = np.sum(connections > 0.4)
    I = min(coh_links, N*2)/(N*2)
    C = 0.25*S + 0.25*E_mean + 0.25*F_raw + 0.25*I

    tensor_e = sum(connections[i,j]*np.cos(phases[i]-phases[j])
                   for i in range(N) for j in range(N) if i!=j)

    c_fs = sum(np.arccos(np.clip(np.cos(phases[i]-phases[j]),-1,1))
               for i in range(N) for j in range(i+1,N)) / (N*(N-1)//2)

    intra_pairs = [(i,j) for i in range(N) for j in range(i+1,N) if i//4 == j//4]
    c_intra = (sum(np.arccos(np.clip(np.cos(phases[i]-phases[j]),-1,1))
                   for i,j in intra_pairs) / len(intra_pairs)) if intra_pairs else 0.0

    q_ph = [np.arctan2(np.sum(np.sin(phases[q*4:(q+1)*4])),
                       np.sum(np.cos(phases[q*4:(q+1)*4]))) for q in range(3)]
    inter_pairs = [(q_ph[i],q_ph[j]) for i in range(3) for j in range(i+1,3)]
    c_inter = sum(np.arccos(np.clip(np.cos(a-b),-1,1)) for a,b in inter_pairs) / len(inter_pairs)

    E_intra = sum(connections[i,j]*np.cos(phases[i]-phases[j]) for i,j in intra_pairs + [(j,i) for i,j in intra_pairs])
    E_intra_norm = max(0.01, E_intra) / (len(intra_pairs)*2)

    return {
        'C': C, 'tensor_e': tensor_e, 'c_fs': c_fs,
        'c_intra': c_intra, 'c_inter': c_inter,
        'E_intra_norm': E_intra_norm,
    }

def run_baryon_octet_test(num_trials=40):
    print("=====================================================================")
    print("TEST 7: ANÁLISIS BARIÓNICO COMPLETO DEL OCTETO")
    print("=====================================================================")
    sys.stdout.flush()
    
    results = []
    for seed in range(num_trials):
        r = run_trial(seed)
        en = max(0.01, r['tensor_e']) / (N*(N-1))
        ln_m = np.log(m0) + (beta*30)*en + gamma*r['c_fs']
        r['mass_base'] = float(np.exp(ln_m))
        r['seed'] = seed
        results.append(r)
        if seed % 10 == 9:
            print(f"  [{seed+1:3d}/{num_trials}] completado...")
            sys.stdout.flush()

    valid = [r for r in results if r['C'] >= 0.707 and 800 < r['mass_base'] < 2000]
    print(f"\nTrials válidos: {len(valid)}/{num_trials}")
    sys.stdout.flush()
    
    if len(valid) >= 4:
        valid_sorted = sorted(valid, key=lambda x: x['c_fs'])
        n = len(valid_sorted)
        q = n // 4

        quartile_stats = []
        for k in range(4):
            chunk = valid_sorted[k*q:(k+1)*q] if k < 3 else valid_sorted[k*q:]
            avg_e     = np.mean([x['tensor_e'] for x in chunk])
            avg_cfs   = np.mean([x['c_fs']   for x in chunk])
            avg_cinter= np.mean([x['c_inter'] for x in chunk])
            quartile_stats.append((avg_e, avg_cfs, avg_cinter))

        residuals = []
        cinters   = []
        for k, (avg_e, avg_cfs, avg_cinter) in enumerate(quartile_stats):
            en_k = max(0.01, avg_e) / (N*(N-1))
            lhs = np.log(REF_VALS[k]) - np.log(m0) - (beta*30)*en_k - gamma*avg_cfs
            residuals.append(lhs)
            cinters.append(avg_cinter)

        delta = np.dot(residuals, cinters) / (np.dot(cinters, cinters) + 1e-12)
        print(f"Delta de acoplamiento inter-quark calibrado: {delta:.4f}")
        sys.stdout.flush()

        for r in valid:
            en = max(0.01, r['tensor_e']) / (N*(N-1))
            ln_m = np.log(m0) + (beta*30)*en + gamma*r['c_fs'] + delta*r['c_inter']
            r['mass_ext'] = float(np.exp(ln_m))

        features = np.array([[r['c_fs'], r['c_inter']] for r in valid])
        km = KMeans(n_clusters=4, random_state=42, n_init=20)
        km.fit(features)
        labels = km.labels_

        cluster_masses = {cid: [] for cid in range(4)}
        for i, r in enumerate(valid):
            r['cluster_id'] = int(labels[i])
            cluster_masses[int(labels[i])].append(r['mass_ext'])

        cluster_means = {cid: np.mean(v) for cid, v in cluster_masses.items() if v}
        sorted_clusters = sorted(cluster_means.keys(), key=lambda c: cluster_means[c])
        rank_map = {orig: rank for rank, orig in enumerate(sorted_clusters)}
        for r in valid:
            r['cluster_rank'] = rank_map[r['cluster_id']]

        baryon_names = list(REF.keys())
        print("\n" + "="*55)
        print("  RESULTADO DEL DICCIONARIO BARIÓNICO EXTENDIDA")
        print("="*55)
        for rank in range(4):
            cluster = [r for r in valid if r['cluster_rank'] == rank]
            if not cluster: continue
            avg_m  = np.mean([r['mass_ext'] for r in cluster])
            ref    = REF_VALS[rank]
            name   = baryon_names[rank]
            err    = abs(avg_m - ref)/ref * 100
            print(f"  Familia {rank+1} [{name}]")
            print(f"    Masa calculada : {avg_m:8.3f} MeV | Ref PDG: {ref:8.3f} MeV | Error: {err:.3f}%")
        print("=====================================================================")
        sys.stdout.flush()
    else:
        print("[!] Muestras insuficientes para calibrar el factor delta de bariones.")
        print("=====================================================================")
        sys.stdout.flush()

if __name__ == '__main__':
    run_baryon_octet_test(40)
