# run_qgs.py
import os
import sys
import subprocess
import importlib

# Obtener el directorio base donde se encuentra este script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Lista de dependencias requeridas
DEPENDENCIES = {
    'numpy': 'numpy',
    'sympy': 'sympy',
    'sklearn': 'scikit-learn',
    'matplotlib': 'matplotlib'
}

def check_and_install_dependencies():
    """Verifica si las librerías necesarias están instaladas; si no, las instala via pip."""
    missing_packages = []
    for module_name, pip_name in DEPENDENCIES.items():
        try:
            importlib.import_module(module_name)
        except ImportError:
            missing_packages.append(pip_name)
            
    if missing_packages:
        print("[*] Detectando librerias faltantes en el sistema: " + ", ".join(missing_packages))
        print("[*] Iniciando instalacion automatica de dependencias...")
        req_path = os.path.join(BASE_DIR, "requirements.txt")
        try:
            if os.path.exists(req_path):
                subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req_path])
            else:
                subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing_packages)
            print("[OK] Instalacion completada con exito.\n")
        except Exception as e:
            print(f"[!] Error durante la instalacion automatica: {e}")
            print("[!] Por favor, ejecuta manualmente: pip install numpy sympy scikit-learn matplotlib")
            sys.exit(1)
    else:
        print("[OK] Todas las dependencias (numpy, sympy, scikit-learn, matplotlib) estan instaladas.\n")

# Estructura de directorios y archivos de pruebas del framework QGS V2
# Todas las rutas son relativas al directorio donde se encuentra este script
TEST_SUITE = {
    "A": {
        "name": "Bloque A: Fundacion Matematica y Dinamica de Fases (LaSalle, Lyapunov)",
        "dir": "V2/Math_fundamental",
        "scripts": [
            "test_A1_verify_gradient_flow_identity_optimized.py",
            "test_A2_lyapunov_monotonicity.py",
            "test_A2a_lyapunov_proof.py",
            "test_A3a_lasalle_invariant_proof.py",
            "test_A3b_numerical_convergence.py",
            "test_A4a_perron_frobenius_proof.py",
            "test_A5_continuum_limit.py",
            "test_A6_kahler_s4_invariance.py",
            "test_A7_bell_chsh_and_decoherence.py"
        ]
    },
    "B": {
        "name": "Bloque B: Estructura Espectral y Clasificacion de Atractores (BIC)",
        "dir": "V2/Spectral_structure_and_numbers",
        "scripts": [
            "test_B1_emergent_energy_families.py",
            "test_B2_hierarchy_validation.py",
            "test_B3_struct_free_cluster.py",
            "test_B3a_topological_scaling.py",
            "test_B3b_BIC.py",
            "test_B4_topological_stress.py",
            "test_B5_structural_stability.py"
        ]
    },
    "C": {
        "name": "Bloque C/D: Correspondencia de Leptones y Bosones (N=6, N=8)",
        "dir": "V2/Leptonic_and_Bosonic_Correspondence",
        "scripts": [
            "test_C1_leptonic_generation_validator.py",
            "test_C2_leptonic_hierarchy_validator.py",
            "test_C3_leptonic_mapping.py"
        ]
    },
    "E": {
        "name": "Bloque E: Operador de Mass Gap Axiomatico y Unificacion (YM-type)",
        "dir": "V2/Axiomatic_Mass_Gap_Operator",
        "scripts": [
            "test_E1_fokker_planck_operator.py",
            "test_E1_spectre_ordering_diagnostics.py",
            "test_E2_obata_coupling.py",
            "test_E3_mass_bridge.py",
            "test_E4_orbit_space_gribov.py",
            "test_E5_operator_equivalence.py",
            "test_E6_osterwalder_schrader.py",
            "test_E7_final_mass_gap_proof.py",
            "test_E8_universal_isomorphism_validation.py",
            "test_E9_poincare_covariance_validation.py",
            "test_E10_final_spectrum_unification.py",
            "test_E11_hamiltonian_identity.py"
        ]
    },
    "F": {
        "name": "Bloque F: Gravedad Emergente y Relatividad de Fase (Métrica, Wilson)",
        "dir": "V2/Emergent_Gravity_and_Phase_Relativity",
        "scripts": [
            "test_F1_metric_emergence.py",
            "test_F1a_wilson_loop_area_law.py",
            "test_F2_relativistic_tensors.py",
            "test_F3_geodesics_singularity.py",
            "test_F4_geometry_strengthening.py",
            "test_F5_einstein_tensor_conservation.py"
        ]
    },
    "G": {
        "name": "Bloque G: Calabi-Yau y Unificacion Predictiva de Constantes",
        "dir": "V2/Calabi_Yau_and_Unification_of_Constants",
        "scripts": [
            "test_G1_vacuum_metric_master.py",
            "test_G2_product_manifold_master.py",
            "test_G3_calabi_yau_core_master.py",
            "test_G4_compactification_consistency_master.py",
            "test_G5_pure_prediction_master.py",
            "test_G6_discrete_calabi_flow.py",
            "test_G7_string_landscape_filter.py",
            "test_G8_uv_regularization.py"
        ]
    },
    "H": {
        "name": "Bloque H: Cosmologia, Ruido de Fase y Renormalizacion del Vacio",
        "dir": "V2/Cosmology_and_Astroparticle_Predictions",
        "scripts": [
            "test_H1_neutrino_seesaw_and_dark_energy.py",
            "test_H2_kuramoto_inflation.py",
            "test_H3_dark_matter_ratio.py",
            "test_H4_renormalization_group_flow.py",
            "test_H5_baryon_asymmetry_and_antimatter.py"
        ]
    },
    "M": {
        "name": "Benchmark: Motor de Resonancia Geodesica QGS",
        "dir": "benchmarks",
        "scripts": [
            "motor_of_resonance_geodesic.py"
        ]
    }
}

def run_script(dir_path, script_name):
    """Ejecuta un script individual pasándole la salida directamente a la consola."""
    script_path = os.path.join(BASE_DIR, dir_path, script_name)
    if not os.path.exists(script_path):
        print(f"[!] Archivo no encontrado: {script_path}")
        return False
        
    print(f"\n>>> EJECUTANDO: {script_name}...")
    sys.stdout.flush()
    
    # stdout=None y stderr=None permiten que el subproceso escriba directamente 
    # en la consola del sistema, evitando cualquier decodificación intermedia en el padre.
    # El Cwd se establece en el directorio del propio script para que resuelva dependencias locales de forma correcta.
    script_dir = os.path.dirname(script_path)
    result = subprocess.run([sys.executable, script_path], stdout=None, stderr=None, cwd=script_dir)
    
    if result.returncode == 0:
        print(f"[OK] {script_name} finalizo correctamente.")
        return True
    else:
        print(f"[ERROR] {script_name} fallo con codigo de salida: {result.returncode}")
        return False

def run_block(block_key):
    """Ejecuta todos los scripts de un bloque seleccionado."""
    block = TEST_SUITE[block_key]
    print("\n" + "="*80)
    print(f" INICIANDO: {block['name']}")
    print("="*80)
    
    success = True
    for script in block['scripts']:
        if not run_script(block['dir'], script):
            success = False
            
    print("\n" + "="*80)
    if success:
        print(f" [OK] TODOS LOS TESTS DEL {block_key} COMPLETADOS CON EXITO.")
    else:
        print(f" [WARN] ALGUNOS TESTS DEL {block_key} HAN FALLADO. REVISA LOS ERRORES.")
    print("="*80 + "\n")
    sys.stdout.flush()

def main():
    print("=========================================================================")
    print("          GEOMETRODINAMICA DE SINCRONIZACION DE FASES (QGS)")
    print("               ENTORNO DE VALIDACION INTEGRAL V2")
    print("=========================================================================")
    sys.stdout.flush()
    
    # 1. Verificar e instalar dependencias
    check_and_install_dependencies()
    
    while True:
        print("SELECCIONE EL BLOQUE DE PRUEBAS A EJECUTAR:")
        print("-------------------------------------------------------------------------")
        for key, block in TEST_SUITE.items():
            print(f"  [{key}] {block['name']}")
        print("  [ALL] Ejecutar todo el framework QGS secuencialmente")
        print("  [0]   Salir del Entorno")
        print("-------------------------------------------------------------------------")
        sys.stdout.flush()
        
        try:
            choice = input("Ingrese su seleccion: ").strip().upper()
        except KeyboardInterrupt:
            print("\nSaliendo del entorno...")
            break
            
        if choice == '0':
            print("Saliendo del entorno. ¡Buen viaje geodesico!")
            break
        elif choice == 'ALL':
            print("\nIniciando ejecucion de todo el framework QGS...")
            for key in sorted(TEST_SUITE.keys()):
                run_block(key)
        elif choice in TEST_SUITE:
            run_block(choice)
        else:
            print("[!] Seleccion invalida. Por favor intente de nuevo.\n")
            sys.stdout.flush()

if __name__ == "__main__":
    main()
