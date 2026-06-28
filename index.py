"""
=====================================================================
QGS TEST SUITE INDEX - Quantum Geometrodynamics of Phase Synchronization
=====================================================================
Author: Yean F. Abadia | Qarz research group
Language: English (version en espanol en /spanish/)

This index registers all 12 validation tests of the QGS framework
and provides a unified runner to execute them all or individually.

STRUCTURE:
    /                          <- English tests (this folder)
    /spanish/                  <- Original Spanish tests
    /_backup/                  <- Full backup of original files

USAGE:
    python index.py              # Run all tests
    python index.py --test 10    # Run a specific test by number
    python index.py --list       # List all available tests
=====================================================================
"""

import subprocess
import sys
import os
import time

# ---------------------------------------------------------------------
# TEST REGISTRY - All 12 QGS validation tests
# ---------------------------------------------------------------------
TESTS = [
    {
        "id": 1,
        "file": "test_1_thermodynamic_limit.py",
        "title": "Thermodynamic Limit & Geometric Scaling (N=12, 24, 48)",
        "description": "Validates that the baryon mesh scales correctly as N increases "
                       "and that curvature fluctuations follow the 1/sqrt(N) law.",
        "key_result": "sigma_CFS(N) proportional to 1/sqrt(N) -> confirms thermodynamic universality class"
    },
    {
        "id": 2,
        "file": "test_2_omega_baryon_prediction.py",
        "title": "Omega Baryon Prediction (Omega-)",
        "description": "Predicts the mass of the Omega- baryon (SSS quark content) "
                       "using the analytical K_strange formula.",
        "key_result": "m_Omega approx 1672 MeV  (PDG: 1672.45 MeV)"
    },
    {
        "id": 3,
        "file": "test_3_symbolic_proof.py",
        "title": "Symbolic Proof (SymPy) - Coherence Law",
        "description": "Formally verifies the coherence threshold equation C >= 1/sqrt(2) "
                       "and the Kuramoto order parameter R = |Sum e^{i theta}| / N.",
        "key_result": "Symbolic identity verified for arbitrary N"
    },
    {
        "id": 4,
        "file": "test_4_three_lepton_families.py",
        "title": "Three Lepton Families (e, mu, tau)",
        "description": "Demonstrates that the N=6 hexagonal vacuum structure "
                       "spontaneously produces exactly 3 geodesic mass attractors "
                       "corresponding to the three lepton generations.",
        "key_result": "m_e approx 0.511 MeV | m_mu approx 105.66 MeV | m_tau approx 1776.8 MeV"
    },
    {
        "id": 5,
        "file": "test_5_confinement_and_photon.py",
        "title": "Quark Confinement & Photon Zero Mass",
        "description": "Shows that an isolated quark (N=4) has <C> < 0.707 "
                       "(collapses) and the photon (N=2, K=0) has exactly m=0.",
        "key_result": "<C>_quark = 0.6408 < 0.707 | m_photon = 0.000 MeV"
    },
    {
        "id": 6,
        "file": "test_6_higgs_w_z_bosons.py",
        "title": "Gauge Bosons (Higgs, W, Z)",
        "description": "Validates the N=8 cubic/cylindrical structure predicts "
                       "the three heavy gauge boson masses from the CP^7 attractor.",
        "key_result": "m_H approx 125.10 GeV | m_Z approx 91.190 GeV | m_W approx 80.380 GeV"
    },
    {
        "id": 7,
        "file": "test_7_baryon_octet.py",
        "title": "Baryon Octet (p, Lambda, Sigma, Xi)",
        "description": "Full validation of the baryon octet mass spectrum using "
                       "the analytical K_strange with SU(3) flavor breaking.",
        "key_result": "All 4 baryons within 0.20% of PDG values"
    },
    {
        "id": 8,
        "file": "test_8_calabi_yau_compactification.py",
        "title": "Calabi-Yau Compactification Radius",
        "description": "Derives R_c independently from the mass ratio (Mp/Me) "
                       "and the fine-structure constant (alpha), then measures GCI.",
        "key_result": "GCI = 99.847% -> R_c_mass approx R_c_gauge approx 2.274 l_P"
    },
    {
        "id": 9,
        "file": "test_9_exact_baryon_k_calibration.py",
        "title": "Exact Baryon K-Factor Calibration",
        "description": "Verifies the closed-form K_strange formula against direct "
                       "numerical optimization, confirming zero empirical parameters.",
        "key_result": "Analytical K matches optimized K with < 0.01% deviation"
    },
    {
        "id": 10,
        "file": "test_10_axiomatic_baryon_unification.py",
        "title": "Axiomatic Baryon Unification (100% First-Principles)",
        "description": "Master test: derives all baryon masses from Lie groups "
                       "SO(16)xSO(12), Gell-Mann lambda_8, and Planck units. "
                       "No empirical calibration.",
        "key_result": "Phi_0=128.6811 | m_0=1.589e-34 MeV | All errors < 0.2%"
    },
    {
        "id": 11,
        "file": "test_11_analytical_convergence_theorem.py",
        "title": "Analytical Convergence Theorem (Attractor Stability)",
        "description": "Demonstrates the SU(3) tricolor ground state is the unique "
                       "global attractor by loading pre-converged attractor configs "
                       "and confirming thermal stability.",
        "key_result": "All baryons stable at attractor with < 0.20% mass error"
    },
    {
        "id": 12,
        "file": "test_12_symbolic_convergence_theorem.py",
        "title": "Symbolic Convergence Theorem (SymPy) - Lyapunov & Perron-Frobenius",
        "description": "Formally proves: (1) dV/dt = -Sum(d theta_k/dt)^2 <= 0 for all N, "
                       "(2) lim_{N -> infinity} Delta_red(N) = 1, "
                       "(3) v_sync = [1,...,1]^T is the unique Perron-Frobenius eigenvector.",
        "key_result": "All 3 theorems proven symbolically via SymPy CAS"
    },
]


def print_header():
    print("=" * 69)
    print("  QGS TEST SUITE - Quantum Geometrodynamics of Phase Synchronization")
    print("  Author: Yean F. Abadia | Qarz research group")
    print("=" * 69)


def list_tests():
    print_header()
    print(f"\n  {'ID':<4} {'File':<45} {'Title'}")
    print("  " + "-" * 65)
    for t in TESTS:
        print(f"  {t['id']:<4} {t['file']:<45} {t['title']}")
        print(f"       Key result: {t['key_result']}")
        print()


def run_test(test_entry):
    fpath = os.path.join(os.path.dirname(__file__), "V1", test_entry["file"])
    if not os.path.exists(fpath):
        print(f"  [!] File not found: {fpath}")
        return False
    print(f"\n{'-'*69}")
    print(f"  TEST {test_entry['id']:02d}: {test_entry['title']}")
    print(f"  {test_entry['description']}")
    print(f"{'-'*69}")
    t0 = time.time()
    result = subprocess.run([sys.executable, fpath], capture_output=False)
    elapsed = time.time() - t0
    status = "PASSED" if result.returncode == 0 else "FAILED"
    print(f"\n  [{status}] Test {test_entry['id']:02d} finished in {elapsed:.2f}s")
    return result.returncode == 0


def run_all():
    print_header()
    passed, failed = 0, 0
    failed_ids = []
    for t in TESTS:
        ok = run_test(t)
        if ok:
            passed += 1
        else:
            failed += 1
            failed_ids.append(t["id"])
    print(f"\n{'='*69}")
    print(f"  RESULTS: {passed} PASSED | {failed} FAILED")
    if failed_ids:
        print(f"  Failed tests: {failed_ids}")
    print(f"{'='*69}")


def main():
    args = sys.argv[1:]
    if not args or "--all" in args:
        run_all()
    elif "--list" in args:
        list_tests()
    elif "--test" in args:
        idx = args.index("--test")
        if idx + 1 < len(args):
            try:
                tid = int(args[idx + 1])
                match = [t for t in TESTS if t["id"] == tid]
                if match:
                    print_header()
                    run_test(match[0])
                else:
                    print(f"[!] No test with id={tid}. Use --list to see available tests.")
            except ValueError:
                print("[!] --test requires a numeric test ID.")
        else:
            print("[!] --test requires a numeric argument.")
    else:
        print("Usage:")
        print("  python index.py              # Run all tests")
        print("  python index.py --test 10   # Run a specific test")
        print("  python index.py --list      # List all tests")


if __name__ == "__main__":
    main()
