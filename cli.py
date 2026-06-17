import os
import argparse
from src.cleaner import DataCleaner
from src.excel_generator import create_excel_report
from src.report_generator import generate_html_dashboard

def main():
    parser = argparse.ArgumentParser(description="Automated Data Cleaning & Reporting Pipeline")
    parser.add_argument(
        "--input", 
        type=str, 
        default="data/raw_sales_data.csv", 
        help="Path to the raw input CSV file"
    )
    parser.add_argument(
        "--output-dir", 
        type=str, 
        default="output", 
        help="Directory to save the cleaned CSV, Excel workbook, and HTML dashboard"
    )
    
    args = parser.parse_args()
    
    input_path = args.input
    output_dir = args.output_dir
    
    # Resolve absolute paths
    input_abs = os.path.abspath(input_path)
    output_dir_abs = os.path.abspath(output_dir)
    
    os.makedirs(output_dir_abs, exist_ok=True)
    
    cleaned_csv_path = os.path.join(output_dir_abs, "cleaned_sales_data.csv")
    excel_path = os.path.join(output_dir_abs, "sales_report.xlsx")
    html_path = os.path.join(output_dir_abs, "dashboard.html")
    
    print("=" * 60)
    print("      ANTIGRAVITY DATA CLEANING & REPORTING AUTOMATION")
    print("=" * 60)
    print(f"Loading Raw Dataset: {input_abs}")
    
    cleaner = DataCleaner()
    try:
        raw_df = cleaner.load_data(input_abs)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return
        
    print(f"Records Loaded: {len(raw_df)}")
    print("Detecting Raw Data Quality issues...")
    issues = cleaner.detect_issues()
    
    raw_nulls = sum(issues['missing_values'].values())
    print(f" -> Found {issues['duplicate_rows']} duplicate records.")
    print(f" -> Found {raw_nulls} missing cell values.")
    print(f" -> Found {issues['negative_units']} negative quantities.")
    print(f" -> Found {issues['negative_prices']} negative prices.")
    print(f" -> Found {issues['invalid_emails']} invalid emails.")
    print(f" -> Found {issues['inconsistent_dates']} inconsistent date formats.")
    print(f" -> Initial Data Quality Score: {cleaner.metrics.get('initial_dq_score')}%")
    print("-" * 60)
    
    print("Executing Cleaning & Imputation Pipeline...")
    cleaned_df, log = cleaner.clean()
    
    print("\nActions Taken:")
    for entry in log:
        print(f" • {entry}")
        
    print("-" * 60)
    print("Validating Cleaned Dataset...")
    is_valid, validation_errors = cleaner.validate()
    
    if is_valid:
        print(" -> SUCCESS: Cleaned dataset passed all validation checks.")
    else:
        print(" -> WARNING: Validation checks reported errors:")
        for err in validation_errors:
            print(f"    × {err}")
            
    print(f" -> Final Data Quality Score: {cleaner.metrics.get('final_dq_score')}%")
    print("-" * 60)
    
    # Export files
    print(f"Saving Cleaned CSV:  {cleaned_csv_path}")
    cleaner.export(cleaned_csv_path)
    
    print(f"Saving Excel Report: {excel_path}")
    create_excel_report(raw_df, cleaned_df, issues, cleaner.metrics, log, excel_path)
    
    print(f"Saving HTML Report:  {html_path}")
    generate_html_dashboard(cleaned_df, raw_df, issues, cleaner.metrics, log, html_path)
    
    print("=" * 60)
    print("                  PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 60)

if __name__ == "__main__":
    main()
