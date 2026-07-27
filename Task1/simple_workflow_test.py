"""Simple workflow test"""
print("Starting workflow test...")

try:
    from calculations.models import CrackInputs, SolutionID
    print("✓ Models imported")
    
    from calculations.engine import SIFEngine
    print("✓ Engine imported")
    
    from calculations.validator import validate_inputs
    print("✓ Validator imported")
    
    # Create inputs
    inputs = CrackInputs(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=50.0,
        W=200.0,
        a=20.0,
        sigma_m=100.0,
        sigma_b=30.0
    )
    print("✓ Inputs created")
    
    # Validate
    validation = validate_inputs(inputs)
    print(f"✓ Validation: {validation.is_valid()}")
    
    # Calculate
    engine = SIFEngine()
    result = engine.calculate(inputs)
    print(f"✓ Calculation: {result.calculated}")
    
    if result.calculated:
        print(f"  KI = {result.KI_mpa_sqrt_mm:.4f} MPa√mm")
        print(f"  KI = {result.KI_mpa_sqrt_m:.4f} MPa√m")
        
        # Save to file
        with open('WORKFLOW_RESULT.txt', 'w') as f:
            f.write("WORKFLOW VERIFICATION SUCCESS\n")
            f.write(f"KI = {result.KI_mpa_sqrt_mm:.4f} MPa√mm\n")
            f.write(f"KI = {result.KI_mpa_sqrt_m:.4f} MPa√m\n")
        print("\n✓ Result saved to WORKFLOW_RESULT.txt")
    else:
        print("✗ Calculation failed")
        with open('WORKFLOW_RESULT.txt', 'w') as f:
            f.write("WORKFLOW VERIFICATION FAILED\n")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
    with open('WORKFLOW_RESULT.txt', 'w') as f:
        f.write(f"ERROR: {e}\n")
        f.write(traceback.format_exc())
