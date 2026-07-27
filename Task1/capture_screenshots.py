"""
Screenshot Capture Helper
Launches the app and provides instructions for manual screenshot capture
"""
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer
import time

def main():
    print("=" * 80)
    print("SCREENSHOT CAPTURE SESSION")
    print("=" * 80)
    print()
    print("This script will launch the Pythagoras Professional application.")
    print("Please capture the following screenshots manually:")
    print()
    print("1. HOME SCREEN (screenshot_01_home.png)")
    print("   - Launch app, capture the home dashboard with module cards")
    print()
    print("2. INPUT SCREEN - Solution Selected (screenshot_02_input_selected.png)")
    print("   - Click 'Plate Crack SIF Analysis' module")
    print("   - Select 'Through-Wall Crack' from solution dropdown")
    print("   - Show the live geometry preview with placeholder/initial state")
    print()
    print("3. INPUT SCREEN - Live Updates (screenshot_03_input_live_updates.png)")
    print("   - Enter values: t=50, W=200, a=20, sigma_m=100, sigma_b=30")
    print("   - Capture showing the diagram updating with real dimensions")
    print()
    print("4. INVALID STATE (screenshot_04_invalid_state.png)")
    print("   - Change 'a' to 60 (a > t, invalid geometry)")
    print("   - Capture showing red field highlight and amber/red diagram cue")
    print("   - Status should show 'Input Invalid'")
    print()
    print("5. COMPLETED RESULTS (screenshot_05_results_completed.png)")
    print("   - Set valid values: t=50, W=200, a=20, sigma_m=100, sigma_b=30")
    print("   - Click 'Validate', then 'Run Analysis'")
    print("   - Capture the Results screen with real KI values and plots")
    print()
    print("=" * 80)
    print()
    print("Launching application in 3 seconds...")
    print("Press Ctrl+C to cancel")
    print()
    
    for i in range(3, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    
    print("\nLaunching...")
    
    # Import and launch main app
    from main_window import PythagorasMainWindow
    
    app = QApplication.instance() or QApplication(sys.argv)
    window = PythagorasMainWindow()
    window.show()
    
    print("\n" + "=" * 80)
    print("APPLICATION LAUNCHED")
    print("=" * 80)
    print("Please capture the screenshots as described above.")
    print("Use Windows Snipping Tool (Win+Shift+S) or similar.")
    print("Save screenshots in the project root directory.")
    print()
    print("Close the application window when done.")
    print("=" * 80)
    
    sys.exit(app.exec())

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nCancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
