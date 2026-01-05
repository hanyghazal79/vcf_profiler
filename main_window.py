"""
Minimal main window implementation for the analyzer
"""

import sys
import json
from pathlib import Path

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFileDialog, QTextEdit,
    QTabWidget, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QProgressBar, QGroupBox,
    QSplitter, QListWidget, QListWidgetItem, QApplication
)
from PySide6.QtCore import Qt, QThread, Signal, QSize
from PySide6.QtGui import QFont, QColor, QIcon

class AnalysisWorker(QThread):
    """Worker thread for analysis"""
    progress = Signal(int, str)
    results = Signal(dict)
    error = Signal(str)
    
    def __init__(self, vcf_path, patient_id):
        super().__init__()
        self.vcf_path = vcf_path
        self.patient_id = patient_id
    
    def run(self):
        try:
            self.progress.emit(10, "Starting analysis...")
            
            # Import here to avoid issues
            from genetic_analyzer import analyze_vcf
            
            self.progress.emit(30, "Parsing VCF file...")
            results = analyze_vcf(self.vcf_path, self.patient_id)
            
            self.progress.emit(80, "Processing results...")
            self.progress.emit(100, "Analysis complete!")
            
            self.results.emit(results)
            
        except Exception as e:
            self.error.emit(str(e))

class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.results = None
        self.current_vcf_path = None
        self.init_ui()
        self.setWindowIcon(self.create_icon())
    
    def create_icon(self):
        """Create a simple icon"""
        try:
            icon_path = Path("icons") / "app_icon.png"
            if icon_path.exists():
                return QIcon(str(icon_path))
        except:
            pass
        return QIcon()
    
    def init_ui(self):
        """Initialize the UI"""
        self.setWindowTitle("Breast Cancer Genetic Risk Analyzer")
        self.setGeometry(100, 100, 1200, 800)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        
        # Main layout
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Header
        header = QLabel("Breast Cancer Genetic Risk Analyzer")
        header.setStyleSheet("""
            QLabel {
                background-color: #1E40AF;
                color: white;
                font-size: 20px;
                font-weight: bold;
                padding: 15px;
            }
        """)
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)
        
        # Content splitter
        splitter = QSplitter(Qt.Horizontal)
        
        # Left panel - Controls
        left_panel = self.create_left_panel()
        splitter.addWidget(left_panel)
        
        # Right panel - Results
        right_panel = self.create_right_panel()
        splitter.addWidget(right_panel)
        
        splitter.setSizes([300, 900])
        layout.addWidget(splitter)
        
        # Status bar
        self.statusBar().showMessage("Ready")
    
    def create_left_panel(self):
        """Create left control panel"""
        panel = QWidget()
        panel.setStyleSheet("background-color: #F8FAFC;")
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # File selection
        file_group = QGroupBox("VCF File Selection")
        file_layout = QVBoxLayout(file_group)
        
        self.file_label = QLabel("No file selected")
        self.file_label.setStyleSheet("""
            QLabel {
                border: 1px solid #D1D5DB;
                border-radius: 4px;
                padding: 8px;
                background-color: white;
                min-height: 40px;
            }
        """)
        
        browse_btn = QPushButton("Browse VCF File")
        browse_btn.setStyleSheet(self.get_button_style("#3B82F6"))
        browse_btn.clicked.connect(self.browse_vcf)
        
        file_layout.addWidget(self.file_label)
        file_layout.addWidget(browse_btn)
        
        # Patient ID
        id_group = QGroupBox("Patient Information")
        id_layout = QVBoxLayout(id_group)
        
        self.patient_id = QTextEdit()
        self.patient_id.setMaximumHeight(40)
        self.patient_id.setPlaceholderText("Patient ID (e.g., P001)")
        self.patient_id.setText("P001")
        self.patient_id.setStyleSheet("""
            QTextEdit {
                border: 1px solid #D1D5DB;
                border-radius: 4px;
                padding: 5px;
                background-color: white;
            }
        """)
        
        id_layout.addWidget(self.patient_id)
        
        # Analyze button
        self.analyze_btn = QPushButton("Start Analysis")
        self.analyze_btn.setStyleSheet(self.get_button_style("#10B981", large=True))
        self.analyze_btn.clicked.connect(self.start_analysis)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        
        # Report buttons
        report_group = QGroupBox("Reports")
        report_layout = QVBoxLayout(report_group)
        
        self.pdf_btn = QPushButton("Generate PDF Report")
        self.pdf_btn.setStyleSheet(self.get_button_style("#8B5CF6"))
        self.pdf_btn.clicked.connect(self.generate_pdf)
        self.pdf_btn.setEnabled(False)
        
        self.json_btn = QPushButton("Export JSON Data")
        self.json_btn.setStyleSheet(self.get_button_style("#F59E0B"))
        self.json_btn.clicked.connect(self.export_json)
        self.json_btn.setEnabled(False)
        
        report_layout.addWidget(self.pdf_btn)
        report_layout.addWidget(self.json_btn)
        
        # Add all to layout
        layout.addWidget(file_group)
        layout.addWidget(id_group)
        layout.addWidget(self.analyze_btn)
        layout.addWidget(self.progress_bar)
        layout.addWidget(report_group)
        layout.addStretch()
        
        return panel
    
    def create_right_panel(self):
        """Create right results panel"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Tabs
        self.tabs = QTabWidget()
        
        # Summary tab
        summary_tab = QWidget()
        summary_layout = QVBoxLayout(summary_tab)
        
        self.risk_label = QLabel("No analysis performed")
        self.risk_label.setAlignment(Qt.AlignCenter)
        self.risk_label.setStyleSheet("""
            QLabel {
                font-size: 20px;
                font-weight: bold;
                color: #6B7280;
                padding: 20px;
                border: 2px dashed #D1D5DB;
                border-radius: 8px;
                margin: 10px;
            }
        """)
        
        summary_layout.addWidget(self.risk_label)
        summary_layout.addStretch()
        
        # Variants tab
        variants_tab = QWidget()
        variants_layout = QVBoxLayout(variants_tab)
        
        self.variants_table = QTableWidget()
        self.variants_table.setColumnCount(5)
        self.variants_table.setHorizontalHeaderLabels(["Gene", "Position", "Change", "Risk", "AF"])
        
        variants_layout.addWidget(self.variants_table)
        
        # Recommendations tab
        rec_tab = QWidget()
        rec_layout = QVBoxLayout(rec_tab)
        
        self.rec_list = QListWidget()
        rec_layout.addWidget(self.rec_list)
        
        # Add tabs
        self.tabs.addTab(summary_tab, "Summary")
        self.tabs.addTab(variants_tab, "Variants")
        self.tabs.addTab(rec_tab, "Recommendations")
        
        layout.addWidget(self.tabs)
        return panel
    
    def get_button_style(self, color, large=False):
        """Get button style"""
        padding = "12px" if large else "8px"
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                padding: {padding};
                border-radius: 6px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {self.darken_color(color)};
            }}
            QPushButton:disabled {{
                background-color: #9CA3AF;
            }}
        """
    
    def darken_color(self, hex_color):
        """Darken hex color"""
        hex_color = hex_color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        darkened = tuple(max(0, c - 30) for c in rgb)
        return f"#{darkened[0]:02x}{darkened[1]:02x}{darkened[2]:02x}"
    
    def browse_vcf(self):
        """Browse for VCF file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select VCF File",
            "",
            "VCF Files (*.vcf *.vcf.gz);;All Files (*.*)"
        )
        
        if file_path:
            self.current_vcf_path = file_path
            self.file_label.setText(Path(file_path).name)
    
    def start_analysis(self):
        """Start analysis"""
        if not self.current_vcf_path:
            QMessageBox.warning(self, "No File", "Please select a VCF file first.")
            return
        
        # Disable UI
        self.analyze_btn.setEnabled(False)
        self.analyze_btn.setText("Analyzing...")
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        # Create worker thread
        patient_id = self.patient_id.toPlainText().strip() or "P001"
        self.worker = AnalysisWorker(self.current_vcf_path, patient_id)
        self.worker.progress.connect(self.update_progress)
        self.worker.results.connect(self.handle_results)
        self.worker.error.connect(self.handle_error)
        self.worker.start()
    
    def update_progress(self, value, message):
        """Update progress"""
        self.progress_bar.setValue(value)
        self.statusBar().showMessage(message)
    
    def handle_results(self, results):
        """Handle analysis results"""
        self.results = results
        
        # Update UI
        self.update_summary(results)
        self.update_variants(results.get('variants', []))
        self.update_recommendations(results.get('recommendations', []))
        
        # Enable buttons
        self.pdf_btn.setEnabled(True)
        self.json_btn.setEnabled(True)
        
        # Reset UI
        self.analyze_btn.setEnabled(True)
        self.analyze_btn.setText("Start Analysis")
        self.progress_bar.setVisible(False)
        
        QMessageBox.information(self, "Success", 
                              f"Analysis complete!\nFound {results['variant_count']} variants.")
    
    def handle_error(self, error):
        """Handle error"""
        self.analyze_btn.setEnabled(True)
        self.analyze_btn.setText("Start Analysis")
        self.progress_bar.setVisible(False)
        
        QMessageBox.critical(self, "Error", f"Analysis failed:\n\n{error}")
    
    def update_summary(self, results):
        """Update summary tab"""
        risk = results.get('overall_risk', 'Unknown')
        self.risk_label.setText(risk)
        
        # Color based on risk
        if 'high' in risk.lower():
            color = "#DC2626"
            bg_color = "#FEE2E2"
        elif 'vus' in risk.lower():
            color = "#D97706"
            bg_color = "#FEF3C7"
        else:
            color = "#059669"
            bg_color = "#D1FAE5"
        
        self.risk_label.setStyleSheet(f"""
            QLabel {{
                font-size: 20px;
                font-weight: bold;
                color: {color};
                padding: 20px;
                background-color: {bg_color};
                border: 2px solid {color};
                border-radius: 8px;
                margin: 10px;
            }}
        """)
    
    def update_variants(self, variants):
        """Update variants table"""
        self.variants_table.setRowCount(len(variants))
        
        for i, var in enumerate(variants):
            # Gene
            self.variants_table.setItem(i, 0, QTableWidgetItem(var.get('gene', 'N/A')))
            
            # Position
            pos = f"{var.get('chromosome', '')}:{var.get('position', '')}"
            self.variants_table.setItem(i, 1, QTableWidgetItem(pos))
            
            # Change
            change = f"{var.get('ref', '')}→{var.get('alt', '')}"
            self.variants_table.setItem(i, 2, QTableWidgetItem(change))
            
            # Risk
            risk = var.get('risk_level', 'Unknown')
            risk_item = QTableWidgetItem(risk)
            
            if 'high' in risk.lower():
                risk_item.setForeground(QColor('#DC2626'))
            elif 'vus' in risk.lower():
                risk_item.setForeground(QColor('#D97706'))
            
            self.variants_table.setItem(i, 3, risk_item)
            
            # AF
            af = var.get('gnomad_af', 0)
            af_str = f"{af:.6f}" if isinstance(af, (int, float)) and af > 0 else "N/A"
            self.variants_table.setItem(i, 4, QTableWidgetItem(af_str))
        
        self.variants_table.resizeColumnsToContents()
    
    def update_recommendations(self, recommendations):
        """Update recommendations list"""
        self.rec_list.clear()
        
        for rec in recommendations:
            text = f"[{rec.get('priority', 'medium').upper()}] {rec.get('recommendation', '')}"
            item = QListWidgetItem(text)
            
            priority = rec.get('priority', 'medium').lower()
            if priority == 'high':
                item.setForeground(QColor('#DC2626'))
            elif priority == 'medium':
                item.setForeground(QColor('#D97706'))
            
            self.rec_list.addItem(item)
    
    def generate_pdf(self):
        """Generate PDF report"""
        if not self.results:
            QMessageBox.warning(self, "No Data", "Please run analysis first.")
            return
        
        try:
            from report_generator import PDFReportGenerator
            
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save PDF Report",
                f"{self.results['patient_id']}_report.pdf",
                "PDF Files (*.pdf)"
            )
            
            if file_path:
                generator = PDFReportGenerator(self.results)
                generator.generate_pdf_report(file_path)
                QMessageBox.information(self, "Success", f"PDF saved to:\n{file_path}")
        
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate PDF:\n{str(e)}")
    
    def export_json(self):
        """Export JSON data"""
        if not self.results:
            QMessageBox.warning(self, "No Data", "Please run analysis first.")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save JSON Data",
            f"{self.results['patient_id']}_data.json",
            "JSON Files (*.json)"
        )
        
        if file_path:
            with open(file_path, 'w') as f:
                json.dump(self.results, f, indent=2)
            QMessageBox.information(self, "Success", f"JSON saved to:\n{file_path}")