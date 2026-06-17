import os
import sys
import re
import pandas as pd
import openpyxl

# Ensure project root is in python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.cleaner import DataCleaner
from src.excel_generator import create_excel_report
from src.report_generator import generate_html_dashboard

def run_tests():
    print("=" * 60)
    print("         RUNNING AUTOMATED VERIFICATION TESTS")
    print("=" * 60)
    
    raw_path = "data/raw_sales_data.csv"
    output_dir = "output"
    
    # 1. Check if raw data exists
    if not os.path.exists(raw_path):
        print(f"[-] Raw dataset not found at {raw_path}. Generating mock dataset...")
        from scripts.generate_messy_data import generate_messy_data
        generate_messy_data(raw_path, 1000)
        
    print("[+] Verified raw data exists.")
    
    # 2. Test Cleaner Initialization
    cleaner = DataCleaner()
    raw_df = cleaner.load_data(raw_path)
    print(f"[+] Loaded raw dataset: {len(raw_df)} rows, {len(raw_df.columns)} columns.")
    
    # 3. Test Issue Detection
    issues = cleaner.detect_issues()
    print(f"[+] Issues detected:")
    print(f"    - Duplicates: {issues['duplicate_rows']}")
    print(f"    - Missing values (cells): {sum(issues['missing_values'].values())}")
    print(f"    - Raw quality score: {cleaner.metrics['initial_dq_score']}%")
    
    # 4. Test Cleaning Pipeline
    cleaned_df, log = cleaner.clean()
    print(f"[+] Pipeline executed cleaning logic. Cleaned rows remaining: {len(cleaned_df)}")
    
    # 5. Test Schema Validation
    is_valid, errors = cleaner.validate()
    if is_valid:
        print("[+] Cleaned dataset passed all validation checks!")
    else:
        print("[-] Cleaned dataset failed validation:")
        for err in errors:
            print(f"    × {err}")
        assert False, "Validation errors detected!"
        
    # Check null values (none should be left)
    assert cleaned_df.isnull().sum().sum() == 0, "Null values remain in cleaned dataframe!"
    print("[+] Confirmed: Zero null values remain.")
    
    # Check duplicate IDs (none should be left)
    assert not cleaned_df['Transaction ID'].duplicated().any(), "Duplicate Transaction IDs remain!"
    print("[+] Confirmed: Transaction IDs are unique.")
    
    # Check Units Sold (all must be integers and > 0)
    assert (cleaned_df['Units Sold'] <= 0).sum() == 0, "Non-positive units sold found!"
    assert cleaned_df['Units Sold'].dtype == 'int32' or cleaned_df['Units Sold'].dtype == 'int64', "Units Sold is not integer!"
    print("[+] Confirmed: 'Units Sold' contains only positive integers.")
    
    # Check Unit Price (all must be > 0)
    assert (cleaned_df['Unit Price'] <= 0).sum() == 0, "Non-positive unit prices found!"
    print("[+] Confirmed: 'Unit Price' contains only positive numbers.")
    
    # Check Revenue Math (Revenue = Units * Price)
    diff = (cleaned_df['Total Revenue'] - (cleaned_df['Units Sold'] * cleaned_df['Unit Price'])).abs()
    assert (diff > 0.01).sum() == 0, "Revenue mismatch found!"
    print("[+] Confirmed: Total Revenue is mathematically consistent.")
    
    # Check email formatting
    email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    invalid_emails = sum(1 for e in cleaned_df['Customer Email'] if not email_pattern.match(str(e)))
    assert invalid_emails == 0, "Invalid emails remain!"
    print("[+] Confirmed: Customer Email formats are standardized.")
    
    # 6. Test File Exporting
    os.makedirs(output_dir, exist_ok=True)
    cleaned_csv_path = os.path.join(output_dir, "cleaned_sales_data.csv")
    excel_path = os.path.join(output_dir, "sales_report.xlsx")
    html_path = os.path.join(output_dir, "dashboard.html")
    
    cleaner.export(cleaned_csv_path)
    assert os.path.exists(cleaned_csv_path), "Cleaned CSV not exported!"
    print(f"[+] Verified cleaned CSV exported to {cleaned_csv_path}")
    
    create_excel_report(raw_df, cleaned_df, issues, cleaner.metrics, log, excel_path)
    assert os.path.exists(excel_path), "Excel report not exported!"
    print(f"[+] Verified Excel report exported to {excel_path}")
    
    # Load workbook using openpyxl to verify integrity
    wb = openpyxl.load_workbook(excel_path)
    assert "Executive Dashboard" in wb.sheetnames, "Excel missing dashboard sheet!"
    assert "Cleaned Data" in wb.sheetnames, "Excel missing cleaned data sheet!"
    assert "Audit & Data Quality Log" in wb.sheetnames, "Excel missing audit log sheet!"
    print("[+] Verified Excel workbook sheets and structure.")
    
    generate_html_dashboard(cleaned_df, raw_df, issues, cleaner.metrics, log, html_path, excel_path=excel_path)
    assert os.path.exists(html_path), "HTML dashboard not exported!"
    print(f"[+] Verified HTML dashboard exported to {html_path}")
    
    # Check HTML contains embedded data
    with open(html_path, 'r', encoding='utf-8') as f:
        html_text = f.read()
        assert "rawCsvContent = `" in html_text, "HTML missing embedded CSV content!"
        assert "rawExcelBase64 = \"" in html_text, "HTML missing embedded Excel content!"
    print("[+] Verified HTML dashboard contains embedded CSV and Excel datasets for offline download.")
    
    print("=" * 60)
    print("            ALL VERIFICATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()
