#!/usr/bin/env python3
"""
Breast Cancer Genetic Risk Analyzer - Main Application
Optimized for PyInstaller
"""

import sys
import os

# Fix for PyInstaller
if getattr(sys, 'frozen', False):
    # Running as compiled executable
    BASE_DIR = sys._MEIPASS
else:
    # Running as script
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Add to path
sys.path.insert(0, BASE_DIR)

def main():
    """Main entry point"""
    print("=" * 60)
    print("Breast Cancer Genetic Risk Analyzer")
    print("=" * 60)
    
    try:
        # Import Qt
        from PySide6.QtWidgets import QApplication
        
        # Import main window
        try:
            # Try to import from main_window.py
            from main_window import MainWindow
        except ImportError:
            print("Warning: main_window.py not found, using simple UI")
            # Create a simple window
            from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton
            
            class SimpleWindow(QMainWindow):
                def __init__(self):
                    super().__init__()
                    self.setWindowTitle("Breast Cancer Analyzer")
                    self.setGeometry(100, 100, 600, 400)
                    
                    central = QWidget()
                    self.setCentralWidget(central)
                    
                    layout = QVBoxLayout(central)
                    label = QLabel(
                        "<h1>Breast Cancer Genetic Risk Analyzer</h1>"
                        "<p>This application analyzes VCF files for breast cancer risk.</p>"
                        "<p>Please ensure main_window.py is in the same directory.</p>"
                    )
                    label.setWordWrap(True)
                    
                    quit_btn = QPushButton("Exit")
                    quit_btn.clicked.connect(self.close)
                    
                    layout.addWidget(label)
                    layout.addStretch()
                    layout.addWidget(quit_btn)
            
            MainWindow = SimpleWindow
        
        # Create application
        app = QApplication(sys.argv)
        app.setApplicationName("Breast Cancer Genetic Risk Analyzer")
        
        # Create and show window
        window = MainWindow()
        window.show()
        
        print("✓ Application started")
        
        # Run event loop
        return app.exec()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        
        # Try to show error dialog
        try:
            from PySide6.QtWidgets import QApplication, QMessageBox
            app = QApplication.instance() or QApplication([])
            QMessageBox.critical(
                None,
                "Startup Error",
                f"Failed to start application:\n\n{str(e)}\n\n"
                "Please check that PySide6 is installed."
            )
        except:
            pass
        
        input("\nPress Enter to exit...")
        return 1

if __name__ == "__main__":
    sys.exit(main())