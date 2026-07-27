"""
Automated Screenshot Capture
Programmatically captures screenshots of different app states
"""
import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QPixmap

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from main_window import MainWindow
from calculations.models import SolutionID

class ScreenshotCapture:
    def __init__(self):
        self.app = QApplication.instance() or QApplication(sys.argv)
        self.window = MainWindow()
        self.screenshot_count = 0
        self.screenshots = []
        
    def capture(self, name):
        """Capture a screenshot of the main window."""
        self.screenshot_count += 1
        filename = f"screenshot_{self.screenshot_count:02d}_{name}.png"
        
        # Give Qt time to render
        QApplication.processEvents()
        self.app.processEvents()
        
        # Capture the window
        pixmap = self.window.grab()
        success = pixmap.save(filename)
        
        if success:
            print(f"✓ Captured: {filename}")
            self.screenshots.append(filename)
        else:
            print(f"✗ Failed: {filename}")
        
        return success
    
    def run(self):
        """Run the automated screenshot capture sequence."""
        print("=" * 80)
        print("AUTOMATED SCREENSHOT CAPTURE")
        print("=" * 80)
        print()
        
        # Show window
        self.window.show()
        self.window.raise_()
        self.window.activateWindow()
        
        # Wait for window to fully render
        QTimer.singleShot(500, self.capture_home)
        
        return self.app.exec()
    
    def capture_home(self):
        """Capture 1: Home screen."""
        print("\n1. Capturing HOME screen...")
        self.capture("home")
        
        # Move to next capture
        QTimer.singleShot(500, self.open_module)
    
    def open_module(self):
        """Open the Plate Crack SIF Analysis module."""
        print("\n2. Opening Plate Crack SIF Analysis module...")
        
        # Get the module card and simulate click
        # The module should auto-open if it's the only one
        from modules.plate_crack import PlateCrackAnalysisModule
        
        module = PlateCrackAnalysisModule()
        self.window._content_stack.addWidget(module)
        self.window._content_stack.setCurrentWidget(module)
        
        # Store reference
        self.module = module
        
        QTimer.singleShot(500, self.capture_input_initial)
    
    def capture_input_initial(self):
        """Capture 2: Input screen with solution selected."""
        print("\n3. Capturing INPUT screen with solution selected...")
        
        # Select Through-Wall solution
        input_view = self.module._analysis_view._input_view
        input_view._solution_combo.setCurrentText("Through-Wall Crack — Membrane + Bending")
        
        QApplication.processEvents()
        QTimer.singleShot(300, lambda: self.capture("input_selected"))
        QTimer.singleShot(800, self.enter_valid_values)
    
    def enter_valid_values(self):
        """Enter valid geometry values."""
        print("\n4. Entering valid values and capturing live updates...")
        
        input_view = self.module._analysis_view._input_view
        
        # Enter values
        fields = input_view._fields
        fields['t'].set_value(50.0)
        fields['W'].set_value(200.0)
        fields['a'].set_value(20.0)
        fields['sigma_m'].set_value(100.0)
        fields['sigma_b'].set_value(30.0)
        
        QApplication.processEvents()
        QTimer.singleShot(300, lambda: self.capture("input_live_updates"))
        QTimer.singleShot(800, self.enter_invalid_values)
    
    def enter_invalid_values(self):
        """Enter invalid geometry to show error state."""
        print("\n5. Entering invalid value (a > t) and capturing error state...")
        
        input_view = self.module._analysis_view._input_view
        
        # Set a > t (invalid)
        fields = input_view._fields
        fields['a'].set_value(60.0)  # a > t
        
        # Trigger validation
        input_view._on_value_changed('a')
        
        QApplication.processEvents()
        QTimer.singleShot(300, lambda: self.capture("invalid_state"))
        QTimer.singleShot(800, self.run_analysis)
    
    def run_analysis(self):
        """Run analysis and capture results."""
        print("\n6. Running analysis and capturing results...")
        
        # First, fix the invalid value
        input_view = self.module._analysis_view._input_view
        fields = input_view._fields
        fields['a'].set_value(20.0)  # Valid again
        
        QApplication.processEvents()
        
        # Validate
        input_view._on_validate()
        QApplication.processEvents()
        
        # Run analysis
        QTimer.singleShot(300, self.trigger_run_analysis)
    
    def trigger_run_analysis(self):
        """Trigger the run analysis action."""
        analysis_view = self.module._analysis_view
        
        # Trigger run
        analysis_view._on_run()
        
        # Wait for analysis to complete
        QTimer.singleShot(2000, self.capture_results)
    
    def capture_results(self):
        """Capture the results screen."""
        print("\n7. Capturing RESULTS screen...")
        
        QApplication.processEvents()
        self.capture("results_completed")
        
        # Done
        QTimer.singleShot(500, self.finish)
    
    def finish(self):
        """Complete the capture session."""
        print("\n" + "=" * 80)
        print("SCREENSHOT CAPTURE COMPLETE")
        print("=" * 80)
        print(f"\nCaptured {self.screenshot_count} screenshots:")
        for fname in self.screenshots:
            print(f"  - {fname}")
        print("\n" + "=" * 80)
        
        self.app.quit()

def main():
    try:
        capturer = ScreenshotCapture()
        return capturer.run()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())
