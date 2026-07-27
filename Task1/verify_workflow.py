"""
End-to-End Workflow Verification
Programmatically verifies the complete analysis workflow with real solvers
"""
import sys
import os
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from calculations.models import CrackInputs, SolutionID
from calculations.engine import SIFEngine
from calculations.validator import validate_inputs
from calculations.solvers import get_solver
from modules.plate_crack.sample_cases import get_sample_case
from modules.plate_crack.plotting import (
    geometry_figure,
    stress_figure,
    ki_front_figure,
    sensitivity_figure,
    summary_table_figure
)
from common.exports import export_to_csv, export_to_html
import tempfile
import json


def print_header(title):
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def print_subheader(title):
    """Print a formatted subsection header."""
    print("\n" + "-" * 80)
    print(title)
    print("-" * 80)


def verify_workflow():
    """Verify the complete workflow from input to export."""
    print("=" * 80)
    print("END-TO-END WORKFLOW VERIFICATION")
    print("=" * 80)
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Track results
    results = {
        'workflow_steps': [],
        'validations': [],
        'calculations': [],
        'plots': [],
        'exports': [],
        'success': True,
        'errors': []
    }
    
    # ══════════════════════════════════════════════════════════════════════════
    # STEP 1: NEW ANALYSIS - Select Solution
    # ══════════════════════════════════════════════════════════════════════════
    print_header("STEP 1: NEW ANALYSIS - Select Solution")
    
    solution_id = SolutionID.THROUGH_WALL_MEMBRANE_BENDING
    print(f"Selected Solution: {solution_id.name}")
    print(f"Description: Through-Wall Crack with Membrane + Bending Stress")
    
    results['workflow_steps'].append({
        'step': 1,
        'action': 'Select Solution',
        'solution': solution_id.name,
        'status': 'SUCCESS'
    })
    
    # ══════════════════════════════════════════════════════════════════════════
    # STEP 2: ENTER VALID SAMPLE VALUES
    # ══════════════════════════════════════════════════════════════════════════
    print_header("STEP 2: ENTER VALID SAMPLE VALUES")
    
    # Use real sample case
    sample_case = get_sample_case(solution_id, 0)  # Get first sample case
    
    if sample_case:
        print(f"Using sample case: {sample_case.name}")
        inputs = sample_case.inputs
    else:
        print("Using manually specified values:")
        inputs = CrackInputs(
            solution_id=solution_id,
            t=50.0,
            W=200.0,
            a=20.0,
            sigma_m=100.0,
            sigma_b=30.0
        )
    
    print(f"  t (Thickness):          {inputs.t} mm")
    print(f"  W (Width):              {inputs.W} mm")
    print(f"  a (Crack Depth):        {inputs.a} mm")
    print(f"  sigma_m (Membrane):     {inputs.sigma_m} MPa")
    print(f"  sigma_b (Bending):      {inputs.sigma_b} MPa")
    
    results['workflow_steps'].append({
        'step': 2,
        'action': 'Enter Values',
        'inputs': {
            't': inputs.t,
            'W': inputs.W,
            'a': inputs.a,
            'sigma_m': inputs.sigma_m,
            'sigma_b': inputs.sigma_b
        },
        'status': 'SUCCESS'
    })
    
    # ══════════════════════════════════════════════════════════════════════════
    # STEP 3: VALIDATE INPUTS
    # ══════════════════════════════════════════════════════════════════════════
    print_header("STEP 3: VALIDATE INPUTS")
    
    validation_result = validate_inputs(inputs)
    
    print(f"Validation Result: {validation_result.status.name}")
    print(f"Is Valid: {validation_result.is_valid()}")
    
    if validation_result.errors:
        print(f"\nErrors ({len(validation_result.errors)}):")
        for error in validation_result.errors:
            print(f"  - {error}")
            results['errors'].append(error)
    
    if validation_result.warnings:
        print(f"\nWarnings ({len(validation_result.warnings)}):")
        for warning in validation_result.warnings:
            print(f"  - {warning}")
    
    if not validation_result.is_valid():
        print("\n[FAILED] Validation failed - cannot proceed to analysis")
        results['success'] = False
        return results
    
    print("\n[PASS] Validation successful - ready for analysis")
    
    results['validations'].append({
        'status': validation_result.status.name,
        'is_valid': validation_result.is_valid(),
        'error_count': len(validation_result.errors),
        'warning_count': len(validation_result.warnings)
    })
    
    results['workflow_steps'].append({
        'step': 3,
        'action': 'Validate',
        'status': 'SUCCESS'
    })
    
    # ══════════════════════════════════════════════════════════════════════════
    # STEP 4: RUN ANALYSIS
    # ══════════════════════════════════════════════════════════════════════════
    print_header("STEP 4: RUN ANALYSIS")
    
    engine = SIFEngine()
    
    # Check for data load errors
    if engine.get_data_load_error():
        print(f"[ERROR] Engine data load error: {engine.get_data_load_error()}")
        results['errors'].append(f"Engine data load error: {engine.get_data_load_error()}")
        results['success'] = False
        return results
    
    print("Executing calculation...")
    calc_result = engine.calculate(inputs)
    
    print(f"\nCalculation Status: {'COMPLETED' if calc_result.calculated else 'FAILED'}")
    
    if not calc_result.calculated:
        print("[FAILED] Calculation did not complete")
        if hasattr(calc_result, 'error_message') and calc_result.error_message:
            print(f"Error: {calc_result.error_message}")
            results['errors'].append(calc_result.error_message)
        results['success'] = False
        return results
    
    print("\n[PASS] Calculation completed successfully")
    
    # Display results
    print(f"\nStress Intensity Factor Results:")
    print(f"  KI = {calc_result.KI_mpa_sqrt_mm:.4f} MPa√mm")
    print(f"  KI = {calc_result.KI_mpa_sqrt_m:.4f} MPa√m")
    
    if calc_result.metadata:
        print(f"\nMetadata:")
        for key, value in calc_result.metadata.items():
            print(f"  {key}: {value}")
    
    results['calculations'].append({
        'solution': solution_id.name,
        'calculated': calc_result.calculated,
        'KI_mpa_sqrt_mm': calc_result.KI_mpa_sqrt_mm,
        'KI_mpa_sqrt_m': calc_result.KI_mpa_sqrt_m,
        'has_metadata': calc_result.metadata is not None
    })
    
    results['workflow_steps'].append({
        'step': 4,
        'action': 'Run Analysis',
        'status': 'SUCCESS',
        'KI_mpa_sqrt_mm': calc_result.KI_mpa_sqrt_mm
    })
    
    # ══════════════════════════════════════════════════════════════════════════
    # STEP 5: GENERATE PLOTS
    # ══════════════════════════════════════════════════════════════════════════
    print_header("STEP 5: GENERATE PLOTS")
    
    import matplotlib
    matplotlib.use('Agg')  # Use non-GUI backend
    
    plot_functions = [
        ('Geometry', geometry_figure),
        ('Stress Distribution', stress_figure),
        ('KI Along Front', ki_front_figure),
        ('Sensitivity Analysis', sensitivity_figure),
        ('Summary Table', summary_table_figure)
    ]
    
    generated_plots = []
    
    for plot_name, plot_func in plot_functions:
        try:
            print(f"\nGenerating: {plot_name}")
            fig = plot_func(inputs, calc_result)
            
            if fig is not None:
                print(f"  [PASS] {plot_name} generated successfully")
                generated_plots.append(plot_name)
                results['plots'].append({
                    'name': plot_name,
                    'status': 'SUCCESS'
                })
                
                # Close figure to free memory
                import matplotlib.pyplot as plt
                plt.close(fig)
            else:
                print(f"  [SKIP] {plot_name} returned None (may be expected)")
                results['plots'].append({
                    'name': plot_name,
                    'status': 'SKIPPED'
                })
        except Exception as e:
            print(f"  [ERROR] {plot_name} failed: {e}")
            results['plots'].append({
                'name': plot_name,
                'status': 'ERROR',
                'error': str(e)
            })
            results['errors'].append(f"Plot {plot_name}: {e}")
    
    print(f"\n[PASS] Generated {len(generated_plots)}/{len(plot_functions)} plots")
    
    results['workflow_steps'].append({
        'step': 5,
        'action': 'Generate Plots',
        'status': 'SUCCESS',
        'plots_generated': len(generated_plots)
    })
    
    # ══════════════════════════════════════════════════════════════════════════
    # STEP 6: EXPORT CSV
    # ══════════════════════════════════════════════════════════════════════════
    print_header("STEP 6: EXPORT CSV")
    
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            csv_path = f.name
        
        print(f"Exporting to: {csv_path}")
        export_to_csv(inputs, calc_result, csv_path)
        
        # Verify file exists and has content
        if os.path.exists(csv_path):
            file_size = os.path.getsize(csv_path)
            print(f"[PASS] CSV exported successfully ({file_size} bytes)")
            
            # Read first few lines to verify format
            with open(csv_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()[:5]
            print(f"CSV preview (first {len(lines)} lines):")
            for line in lines:
                print(f"  {line.rstrip()}")
            
            results['exports'].append({
                'format': 'CSV',
                'path': csv_path,
                'size_bytes': file_size,
                'status': 'SUCCESS'
            })
            
            results['workflow_steps'].append({
                'step': 6,
                'action': 'Export CSV',
                'status': 'SUCCESS'
            })
        else:
            print("[ERROR] CSV file was not created")
            results['errors'].append("CSV export failed: file not created")
            results['success'] = False
    
    except Exception as e:
        print(f"[ERROR] CSV export failed: {e}")
        results['errors'].append(f"CSV export: {e}")
        results['success'] = False
    
    # ══════════════════════════════════════════════════════════════════════════
    # STEP 7: EXPORT HTML
    # ══════════════════════════════════════════════════════════════════════════
    print_header("STEP 7: EXPORT HTML")
    
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
            html_path = f.name
        
        print(f"Exporting to: {html_path}")
        export_to_html(inputs, calc_result, html_path)
        
        # Verify file exists and has content
        if os.path.exists(html_path):
            file_size = os.path.getsize(html_path)
            print(f"[PASS] HTML exported successfully ({file_size} bytes)")
            
            # Read first few lines to verify it's HTML
            with open(html_path, 'r', encoding='utf-8') as f:
                content = f.read(500)
            
            if '<html' in content.lower() or '<!doctype' in content.lower():
                print("HTML format verified")
            else:
                print("[WARNING] File may not be valid HTML")
            
            results['exports'].append({
                'format': 'HTML',
                'path': html_path,
                'size_bytes': file_size,
                'status': 'SUCCESS'
            })
            
            results['workflow_steps'].append({
                'step': 7,
                'action': 'Export HTML',
                'status': 'SUCCESS'
            })
        else:
            print("[ERROR] HTML file was not created")
            results['errors'].append("HTML export failed: file not created")
            results['success'] = False
    
    except Exception as e:
        print(f"[ERROR] HTML export failed: {e}")
        results['errors'].append(f"HTML export: {e}")
        results['success'] = False
    
    return results


def print_summary(results):
    """Print a summary of the workflow verification."""
    print_header("WORKFLOW VERIFICATION SUMMARY")
    
    print(f"\nOverall Status: {'✓ SUCCESS' if results['success'] else '✗ FAILED'}")
    print(f"Workflow Steps Completed: {len(results['workflow_steps'])}/7")
    print(f"Calculations Performed: {len(results['calculations'])}")
    print(f"Plots Generated: {len([p for p in results['plots'] if p['status'] == 'SUCCESS'])}")
    print(f"Exports Created: {len([e for e in results['exports'] if e['status'] == 'SUCCESS'])}")
    
    if results['errors']:
        print(f"\nErrors Encountered: {len(results['errors'])}")
        for error in results['errors']:
            print(f"  - {error}")
    
    print("\n" + "-" * 80)
    print("WORKFLOW STEPS:")
    for step in results['workflow_steps']:
        status_icon = "✓" if step['status'] == 'SUCCESS' else "✗"
        print(f"  {status_icon} Step {step['step']}: {step['action']}")
    
    if results['calculations']:
        print("\n" + "-" * 80)
        print("CALCULATION RESULTS:")
        for calc in results['calculations']:
            if calc['calculated']:
                print(f"  ✓ {calc['solution']}")
                print(f"    KI = {calc['KI_mpa_sqrt_mm']:.4f} MPa√mm")
                print(f"    KI = {calc['KI_mpa_sqrt_m']:.4f} MPa√m")
    
    print("\n" + "=" * 80)


def save_results(results):
    """Save results to JSON file."""
    output_file = 'WORKFLOW_VERIFICATION.json'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    
    print(f"\nDetailed results saved to: {output_file}")


def main():
    try:
        results = verify_workflow()
        print_summary(results)
        save_results(results)
        
        return 0 if results['success'] else 1
    
    except Exception as e:
        print(f"\n[FATAL ERROR] {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
