# Breast Cancer Genetic Risk Analyzer

A professional desktop application for analyzing VCF files to assess genetic risk for breast cancer.

## Features

- **VCF File Analysis**: Process standard VCF files (including gzipped)
- **10 Cancer Gene Panel**: Analyzes BRCA1, BRCA2, PALB2, TP53, PTEN, CHEK2, ATM, CDH1, STK11, NF1
- **Risk Assessment**: Automatic variant classification and risk level determination
- **Beautiful UI**: Modern, professional interface with charts and tables
- **Report Generation**: Create comprehensive PDF reports
- **Data Export**: Export analysis results as JSON
- **Offline Operation**: No internet connection required

## Installation

### For End Users

**Windows:**
1. Download `BreastCancerRiskAnalyzer.exe` from the releases
2. Double-click to run (no installation required)

**Linux:**
1. Download `breast-cancer-risk-analyzer` executable
2. Make it executable: `chmod +x breast-cancer-risk-analyzer`
3. Run: `./breast-cancer-risk-analyzer`

### For Developers

1. Clone this repository
2. Install requirements:
   ```bash
   pip install -r requirements.txt