# Antigravity CleanFlow - Data Cleaning & Reporting Automation

Antigravity CleanFlow is a fully automated, corporate-grade data cleaning and business intelligence reporting pipeline. The project takes raw, messy sales transaction datasets (which contain duplicate transaction IDs, negative quantities/prices, mixed casing, missing cells, and non-standard date formats), cleanses them with mathematical and type consistency checks, and generates styled multi-sheet Excel reports and a premium, responsive dark-mode dashboard.

It features two interaction modes:
1. **Command Line Interface (CLI)**: For batch scripting, data jobs, and automated schedulers.
2. **Local Web Interface (Flask Server)**: A modern drag-and-drop web application where users can upload any messy CSV sales data, view data quality metrics before/after, inspect interactive charts, and download the outputs.

---

## 📂 Project Architecture

```text
Data Cleaning & Reporting Automation/
├── data/
│   └── raw_sales_data.csv            # Pre-generated messy sales dataset
├── output/
│   ├── cleaned_sales_data.csv        # The final cleansed, validated dataset
│   ├── sales_report.xlsx             # Stylized Excel workbook with KPI & summary sheets
│   └── dashboard.html                # Premium standalone dark-mode HTML dashboard
├── src/
│   ├── __init__.py
│   ├── cleaner.py                    # Data cleaner engine (DataCleaner class)
│   ├── excel_generator.py            # Styles & layouts Excel sheets using openpyxl
│   ├── report_generator.py           # Builds interactive dashboard with Chart.js
│   ├── web_app.py                    # Local Flask web application server
│   └── templates/
│       └── index.html                # Landing page upload form UI
├── scripts/
│   ├── generate_messy_data.py        # Programmatically creates raw_sales_data.csv
│   └── test_pipeline.py              # Test script checking cleaning validity
├── cli.py                            # CLI entry point
├── run_app.bat                       # One-click Windows batch file to start Web UI
├── run_cli.bat                       # One-click Windows batch file to run CLI pipeline
├── requirements.txt                  # Python external library dependencies
└── README.md                         # Documentation
```

---

## 🧹 Automated Data Cleaning Steps

The data engine (`src/cleaner.py`) performs the following data cleaning operations:

1. **Header Cleanup**: Standardizes columns by removing leading/trailing spaces and aligning cases.
2. **Duplicate Removal**: Drops exact duplicate rows. Resolves duplicate transaction IDs by sorting on revenue to preserve the highest-value transaction and deduplicating.
3. **Primary Key Enforcement**: Drops any rows where the critical `Transaction ID` is null or blank.
4. **Text Case & Spaces Standardization**: Strips whitespaces and converts columns like `Customer Name`, `Product Name`, `Product Category`, `Region`, and `Payment Method` into standard Title Case.
5. **Synonym & Typo Consolidation**: Maps abbreviations/typos to canonical names:
   - Category: `Elec.` / `ELECTRONICS` &rarr; `Electronics`, `Home And Kitchen` &rarr; `Home & Kitchen`, `Sports` &rarr; `Sports & Outdoors`.
   - Region: `Suoth` &rarr; `South`, `Northeast` &rarr; `North`.
   - Payment: `Cc` / `CC` &rarr; `Credit Card`, `Paypal` &rarr; `PayPal`.
6. **Data Imputation (Missing Values)**:
   - Imputes missing `Product Category` or `Region` using columns' statistical mode.
   - Imputes missing `Units Sold` and `Unit Price` values using category-wise medians (retaining typical figures per class).
   - Standardizes customer names to "Anonymous Customer" and generates valid fallback emails (`first_last@example.com`) if missing or syntactically invalid.
   - Imputes missing `Order Date` with the median date of the dataset.
7. **Numeric Cleaning**: Strips currency characters (`$`, `,`) and converts string formats to float/integer. Corrects negative values to positive absolute values.
8. **Mathematical Verification**: Automatically recalculates `Total Revenue = Units Sold * Unit Price` for every single row to resolve calculation discrepancies and fill in blanks.
9. **Date Normalization**: Parses various dates (`YYYY-MM-DD`, `MM/DD/YYYY`, `DD-MM-YYYY`, text formats like `"Date: Jun 12, 2026"`) and converts them to standard ISO `YYYY-MM-DD` strings.
10. **Data Quality Score**: Calculates a baseline quality score representing the percentage of defect-free cells in the raw data, highlighting the quality improvement from before to after.

---

## 📊 Automated Reports & Deliverables

After running the pipeline, the outputs are exported:

### 1. Cleaned Dataset (`output/cleaned_sales_data.csv`)
A fully cleansed and structured CSV file containing zero null cells, unique transaction IDs, validated math, and standardized formatting.

### 2. Multi-Sheet Styled Excel Report (`output/sales_report.xlsx`)
A professionally designed workbook featuring:
- **`Executive Dashboard`**: Merged slate header banners, formatted KPI cards (Total Revenue, Total Transactions, Avg Order Value, Units Sold), and aggregated summary tables (Sales by Product Category, Sales by Region) with percentage formulas, zebra-striping, double-accounting underlines, and auto-fitted columns.
- **`Cleaned Data`**: The clean dataset with correct formatting (dates, integer quantities, currency prices/revenues).
- **`Audit & Data Quality Log`**: Before/after data metrics (null counts, duplicate metrics, format repairs), quality score gains, and a log of the automated cleaning actions.

### 3. Premium Standalone HTML Dashboard (`output/dashboard.html`)
An animated, interactive dashboard built using Tailwind CSS and Chart.js featuring:
- **Glassmorphic Cards**: Translucent cards, dark-mode design (`#050811`), and gradients.
- **Chart.js Animations**:
  - *Monthly Revenue Trend* (smooth animated line chart).
  - *Product Category Distribution* (horizontal rank-sorted bar chart).
  - *Region Share* (doughnut chart).
  - *Issues Resolved Summary* (bar chart displaying nulls/duplicates fixed).
- **Audit Logging & Previews**: Contains the full cleaning action logs and a scrollable table preview of the first 20 records.
- **Offline Data Delivery**: The cleaned CSV and Excel workbook are encoded (CSV as string, Excel as base64) directly inside the HTML file. Clicking the **"Download Cleaned CSV"** and **"Download Excel Report"** buttons triggers offline browser-side downloads. No backend server is required to extract the datasets once the HTML file is opened.

---

## 🚀 How to Run the Project

### Prerequisites
Make sure Python (3.10+) is installed. Install dependencies using:
```bash
pip install -r requirements.txt
```

### 1. Running the Command Line Interface (CLI)
You can run the pipeline on the generated raw sales data with a single click using **`run_cli.bat`** on Windows, or from your terminal:
```bash
python cli.py --input data/raw_sales_data.csv --output-dir output
```
This runs the pipeline, outputs stats directly to the console, and generates the reports in `output/`.

### 2. Running the Local Web UI
You can start the interactive Web application with a single click using **`run_app.bat`** on Windows, or from your terminal:
```bash
python src/web_app.py
```
Open your web browser and go to:
**`http://127.0.0.1:5000/`**

Here you can drop your own messy sales CSV files, process them, and download the finished CSV and Excel workbooks directly from the visual dashboard.

### 3. Running Verification Tests
Execute the test suite to verify module integrations and pipeline logic:
```bash
python scripts/test_pipeline.py
```
If successful, it will print `ALL VERIFICATION TESTS PASSED SUCCESSFULLY!`.
