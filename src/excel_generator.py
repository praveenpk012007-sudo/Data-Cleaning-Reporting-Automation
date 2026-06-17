import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def create_excel_report(raw_df, cleaned_df, issues, metrics, log, output_path):
    """
    Generates a professionally styled Excel workbook containing:
    1. Executive Dashboard (KPIs & Summary Tables)
    2. Cleaned Data (formatted rows, zebra striping, currency/date formats)
    3. Audit & Data Quality Log
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    wb = openpyxl.Workbook()
    # Remove default sheet
    default_sheet = wb.active
    wb.remove(default_sheet)
    
    # -------------------------------------------------------------
    # STYLING DEFINITIONS (Modern Slate Theme)
    # -------------------------------------------------------------
    font_family = "Segoe UI"
    
    # Fonts
    title_font = Font(name=font_family, size=16, bold=True, color="FFFFFF")
    section_font = Font(name=font_family, size=12, bold=True, color="1E293B")
    header_font = Font(name=font_family, size=11, bold=True, color="FFFFFF")
    kpi_label_font = Font(name=font_family, size=9, bold=True, color="475569")
    kpi_value_font = Font(name=font_family, size=18, bold=True, color="0F172A")
    data_font = Font(name=font_family, size=10, color="334155")
    total_font = Font(name=font_family, size=10, bold=True, color="1E293B")
    bold_data_font = Font(name=font_family, size=10, bold=True, color="334155")
    
    # Fills
    banner_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid") # Dark Charcoal
    header_fill = PatternFill(start_color="334155", end_color="334155", fill_type="solid") # Lighter Slate
    zebra_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid") # Soft Off-White
    kpi_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid") # Soft Grey
    accent_fill = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid") # Accent Grey
    
    # Alignments
    left_align = Alignment(horizontal="left", vertical="center")
    right_align = Alignment(horizontal="right", vertical="center")
    center_align = Alignment(horizontal="center", vertical="center")
    kpi_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    
    # Borders
    thin_border_side = Side(style='thin', color='CBD5E1')
    thick_border_side = Side(style='medium', color='94A3B8')
    double_border_side = Side(style='double', color='1E293B')
    
    cell_border = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)
    kpi_border = Border(left=thick_border_side, right=thick_border_side, top=thick_border_side, bottom=thick_border_side)
    header_border = Border(left=thin_border_side, right=thin_border_side, top=thick_border_side, bottom=thick_border_side)
    total_border = Border(top=thin_border_side, bottom=double_border_side)
    
    # Number Formats
    currency_fmt = '"$"#,##0.00'
    integer_fmt = '#,##0'
    percent_fmt = '0.0%'
    
    # -------------------------------------------------------------
    # SHEET 1: EXECUTIVE DASHBOARD
    # -------------------------------------------------------------
    ws_dash = wb.create_sheet(title="Executive Dashboard")
    ws_dash.views.sheetView[0].showGridLines = True
    
    # Title Banner (Rows 1-2, merged A-G)
    ws_dash.merge_cells('A1:G2')
    banner_cell = ws_dash['A1']
    banner_cell.value = "SALES PERFORMANCE & EXECUTIVE DASHBOARD"
    banner_cell.font = title_font
    banner_cell.fill = banner_fill
    banner_cell.alignment = center_align
    
    # Set heights for banner
    ws_dash.row_dimensions[1].height = 20
    ws_dash.row_dimensions[2].height = 20
    
    # Calculations for KPIs
    total_revenue = cleaned_df['Total Revenue'].sum()
    total_orders = len(cleaned_df)
    units_sold = cleaned_df['Units Sold'].sum()
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    
    # Write KPI Cards (Row 4 to 6)
    # KPI 1: Total Revenue (A4:B5)
    ws_dash.merge_cells('A4:B4')
    ws_dash['A4'] = "TOTAL REVENUE"
    ws_dash['A4'].font = kpi_label_font
    ws_dash['A4'].alignment = center_align
    ws_dash.merge_cells('A5:B5')
    ws_dash['A5'] = total_revenue
    ws_dash['A5'].font = kpi_value_font
    ws_dash['A5'].number_format = currency_fmt
    ws_dash['A5'].alignment = center_align
    
    # KPI 2: Total Orders (C4:D5)
    ws_dash.merge_cells('C4:D4')
    ws_dash['C4'] = "TOTAL ORDERS"
    ws_dash['C4'].font = kpi_label_font
    ws_dash['C4'].alignment = center_align
    ws_dash.merge_cells('C5:D5')
    ws_dash['C5'] = total_orders
    ws_dash['C5'].font = kpi_value_font
    ws_dash['C5'].number_format = integer_fmt
    ws_dash['C5'].alignment = center_align
    
    # KPI 3: Units Sold (E4:E5)
    ws_dash['E4'] = "UNITS SOLD"
    ws_dash['E4'].font = kpi_label_font
    ws_dash['E4'].alignment = center_align
    ws_dash['E5'] = units_sold
    ws_dash['E5'].font = kpi_value_font
    ws_dash['E5'].number_format = integer_fmt
    ws_dash['E5'].alignment = center_align
    
    # KPI 4: Avg Order Value (F4:G5)
    ws_dash.merge_cells('F4:G4')
    ws_dash['F4'] = "AVERAGE ORDER VALUE"
    ws_dash['F4'].font = kpi_label_font
    ws_dash['F4'].alignment = center_align
    ws_dash.merge_cells('F5:G5')
    ws_dash['F5'] = avg_order_value
    ws_dash['F5'].font = kpi_value_font
    ws_dash['F5'].number_format = currency_fmt
    ws_dash['F5'].alignment = center_align
    
    # Apply KPI card styling and borders
    kpi_ranges = [('A4', 'B5'), ('C4', 'D5'), ('E4', 'E5'), ('F4', 'G5')]
    for r_start, r_end in kpi_ranges:
        start_col, start_row = openpyxl.utils.coordinate_to_tuple(r_start)
        end_col, end_row = openpyxl.utils.coordinate_to_tuple(r_end)
        for r in range(start_row, end_row + 1):
            for c in range(start_col, end_col + 1):
                ws_dash.cell(row=r, column=c).fill = kpi_fill
                ws_dash.cell(row=r, column=c).border = cell_border
                
    ws_dash.row_dimensions[4].height = 18
    ws_dash.row_dimensions[5].height = 28
    
    # -------------------------------------------------------------
    # KPI Tables (Row 7 Downwards)
    # -------------------------------------------------------------
    
    # Section Header: Sales by Product Category
    ws_dash.cell(row=8, column=1, value="Sales by Product Category").font = section_font
    
    headers_cat = ["Product Category", "Units Sold", "Total Revenue", "% of Revenue"]
    for idx, h in enumerate(headers_cat):
        cell = ws_dash.cell(row=9, column=idx+1, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        cell.border = header_border
        
    cat_summary = cleaned_df.groupby('Product Category').agg({
        'Units Sold': 'sum',
        'Total Revenue': 'sum'
    }).reset_index()
    cat_summary = cat_summary.sort_values(by='Total Revenue', ascending=False)
    
    current_row = 10
    for idx, row in cat_summary.iterrows():
        c_name = ws_dash.cell(row=current_row, column=1, value=row['Product Category'])
        c_units = ws_dash.cell(row=current_row, column=2, value=row['Units Sold'])
        c_rev = ws_dash.cell(row=current_row, column=3, value=row['Total Revenue'])
        c_pct = ws_dash.cell(row=current_row, column=4, value=f"=C{current_row}/C{current_row + len(cat_summary) - idx}") # Will correct division formula below
        
        # We will reference the Total cell instead (Total row is current_row + len(cat_summary) - index)
        # Better: Hardcode reference to total row formula total
        total_cat_row = 10 + len(cat_summary)
        c_pct.value = f"=C{current_row}/C{total_cat_row}"
        
        c_name.font = data_font
        c_name.alignment = left_align
        c_units.font = data_font
        c_units.number_format = integer_fmt
        c_units.alignment = right_align
        c_rev.font = data_font
        c_rev.number_format = currency_fmt
        c_rev.alignment = right_align
        c_pct.font = data_font
        c_pct.number_format = percent_fmt
        c_pct.alignment = right_align
        
        # Apply borders & zebra striping
        for c in range(1, 5):
            cell = ws_dash.cell(row=current_row, column=c)
            cell.border = cell_border
            if current_row % 2 == 1:
                cell.fill = zebra_fill
                
        current_row += 1
        
    # Total row for Category Table
    ws_dash.cell(row=current_row, column=1, value="Total").font = total_font
    ws_dash.cell(row=current_row, column=1).alignment = left_align
    ws_dash.cell(row=current_row, column=2, value=f"=SUM(B10:B{current_row-1})").font = total_font
    ws_dash.cell(row=current_row, column=2).number_format = integer_fmt
    ws_dash.cell(row=current_row, column=2).alignment = right_align
    ws_dash.cell(row=current_row, column=3, value=f"=SUM(C10:C{current_row-1})").font = total_font
    ws_dash.cell(row=current_row, column=3).number_format = currency_fmt
    ws_dash.cell(row=current_row, column=3).alignment = right_align
    ws_dash.cell(row=current_row, column=4, value=f"=SUM(D10:D{current_row-1})").font = total_font
    ws_dash.cell(row=current_row, column=4).number_format = percent_fmt
    ws_dash.cell(row=current_row, column=4).alignment = right_align
    
    for c in range(1, 5):
        cell = ws_dash.cell(row=current_row, column=c)
        cell.border = total_border
        
    # -------------------------------------------------------------
    # Region Table (Columns F-I, Rows 8-15 side-by-side)
    # -------------------------------------------------------------
    ws_dash.cell(row=8, column=6, value="Sales by Region").font = section_font
    
    headers_reg = ["Region", "Units Sold", "Total Revenue", "% of Revenue"]
    for idx, h in enumerate(headers_reg):
        cell = ws_dash.cell(row=9, column=idx+6, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        cell.border = header_border
        
    reg_summary = cleaned_df.groupby('Region').agg({
        'Units Sold': 'sum',
        'Total Revenue': 'sum'
    }).reset_index()
    reg_summary = reg_summary.sort_values(by='Total Revenue', ascending=False)
    
    reg_current_row = 10
    total_reg_row = 10 + len(reg_summary)
    
    for idx, row in reg_summary.iterrows():
        c_name = ws_dash.cell(row=reg_current_row, column=6, value=row['Region'])
        c_units = ws_dash.cell(row=reg_current_row, column=7, value=row['Units Sold'])
        c_rev = ws_dash.cell(row=reg_current_row, column=8, value=row['Total Revenue'])
        c_pct = ws_dash.cell(row=reg_current_row, column=9, value=f"=H{reg_current_row}/H{total_reg_row}")
        
        c_name.font = data_font
        c_name.alignment = left_align
        c_units.font = data_font
        c_units.number_format = integer_fmt
        c_units.alignment = right_align
        c_rev.font = data_font
        c_rev.number_format = currency_fmt
        c_rev.alignment = right_align
        c_pct.font = data_font
        c_pct.number_format = percent_fmt
        c_pct.alignment = right_align
        
        # Apply borders & zebra striping
        for c in range(6, 10):
            cell = ws_dash.cell(row=reg_current_row, column=c)
            cell.border = cell_border
            if reg_current_row % 2 == 1:
                cell.fill = zebra_fill
                
        reg_current_row += 1
        
    # Total row for Region Table
    ws_dash.cell(row=reg_current_row, column=6, value="Total").font = total_font
    ws_dash.cell(row=reg_current_row, column=6).alignment = left_align
    ws_dash.cell(row=reg_current_row, column=7, value=f"=SUM(G10:G{reg_current_row-1})").font = total_font
    ws_dash.cell(row=reg_current_row, column=7).number_format = integer_fmt
    ws_dash.cell(row=reg_current_row, column=7).alignment = right_align
    ws_dash.cell(row=reg_current_row, column=8, value=f"=SUM(H10:H{reg_current_row-1})").font = total_font
    ws_dash.cell(row=reg_current_row, column=8).number_format = currency_fmt
    ws_dash.cell(row=reg_current_row, column=8).alignment = right_align
    ws_dash.cell(row=reg_current_row, column=9, value=f"=SUM(I10:I{reg_current_row-1})").font = total_font
    ws_dash.cell(row=reg_current_row, column=9).number_format = percent_fmt
    ws_dash.cell(row=reg_current_row, column=9).alignment = right_align
    
    for c in range(6, 10):
        cell = ws_dash.cell(row=reg_current_row, column=c)
        cell.border = total_border
        
    # -------------------------------------------------------------
    # SHEET 2: CLEANED DATA
    # -------------------------------------------------------------
    ws_clean = wb.create_sheet(title="Cleaned Data")
    ws_clean.views.sheetView[0].showGridLines = True
    
    # Write columns headers
    cols = list(cleaned_df.columns)
    for c_idx, col_name in enumerate(cols):
        cell = ws_clean.cell(row=1, column=c_idx+1, value=col_name)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        cell.border = cell_border
        
    ws_clean.row_dimensions[1].height = 24
    
    # Write data rows
    for r_idx, row in cleaned_df.iterrows():
        row_num = r_idx + 2
        ws_clean.row_dimensions[row_num].height = 18
        for c_idx, col_name in enumerate(cols):
            val = row[col_name]
            cell = ws_clean.cell(row=row_num, column=c_idx+1, value=val)
            cell.font = data_font
            cell.border = cell_border
            
            # Apply Zebra striping
            if row_num % 2 == 1:
                cell.fill = zebra_fill
                
            # Formats & alignments
            if col_name in ['Units Sold']:
                cell.number_format = integer_fmt
                cell.alignment = right_align
            elif col_name in ['Unit Price', 'Total Revenue']:
                cell.number_format = currency_fmt
                cell.alignment = right_align
            elif col_name in ['Order Date', 'Transaction ID']:
                cell.alignment = center_align
            else:
                cell.alignment = left_align
                
    # -------------------------------------------------------------
    # SHEET 3: AUDIT & DATA QUALITY LOG
    # -------------------------------------------------------------
    ws_audit = wb.create_sheet(title="Audit & Data Quality Log")
    ws_audit.views.sheetView[0].showGridLines = True
    
    # Title Banner
    ws_audit.merge_cells('A1:D2')
    a_banner = ws_audit['A1']
    a_banner.value = "DATA QUALITY AUDIT REPORT"
    a_banner.font = title_font
    a_banner.fill = banner_fill
    a_banner.alignment = center_align
    
    ws_audit.row_dimensions[1].height = 20
    ws_audit.row_dimensions[2].height = 20
    
    # Summary Metrics Table
    ws_audit.cell(row=4, column=1, value="Dataset Summary Metrics").font = section_font
    
    summary_headers = ["Metric", "Raw Value", "Cleaned Value", "Improvement"]
    for idx, h in enumerate(summary_headers):
        cell = ws_audit.cell(row=5, column=idx+1, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        cell.border = header_border
        
    initial_issues = metrics.get('initial_issues', {})
    total_raw_nulls = sum(initial_issues.get('missing_values', {}).values())
    
    summary_data = [
        ("Total Records (Rows)", metrics.get('initial_rows', 0), metrics.get('final_rows', 0), 
         f"Removed {metrics.get('initial_rows', 0) - metrics.get('final_rows', 0)} duplicates/nulls"),
        ("Missing Values (Nulls)", total_raw_nulls, 0, f"Fixed {total_raw_nulls} missing entries"),
        ("Duplicate Records", initial_issues.get('duplicate_rows', 0), 0, f"Removed {initial_issues.get('duplicate_rows', 0)} exact duplicates"),
        ("Invalid Email Formats", initial_issues.get('invalid_emails', 0), 0, f"Corrected {initial_issues.get('invalid_emails', 0)} email schemas"),
        ("Inconsistent Date Formats", initial_issues.get('inconsistent_dates', 0), 0, f"Standardized {initial_issues.get('inconsistent_dates', 0)} dates"),
        ("Data Quality Score", f"{metrics.get('initial_dq_score', 0)}%", f"{metrics.get('final_dq_score', 0)}%", 
         f"+{round(metrics.get('final_dq_score', 0) - metrics.get('initial_dq_score', 0), 2)}% Quality Gain")
    ]
    
    audit_row = 6
    for item in summary_data:
        m_name = ws_audit.cell(row=audit_row, column=1, value=item[0])
        m_raw = ws_audit.cell(row=audit_row, column=2, value=item[1])
        m_clean = ws_audit.cell(row=audit_row, column=3, value=item[2])
        m_imp = ws_audit.cell(row=audit_row, column=4, value=item[3])
        
        m_name.font = bold_data_font
        m_name.alignment = left_align
        m_raw.font = data_font
        m_raw.alignment = right_align
        m_clean.font = data_font
        m_clean.alignment = right_align
        m_imp.font = data_font
        m_imp.alignment = left_align
        
        # Apply zebra striping & borders
        for col_idx in range(1, 5):
            c = ws_audit.cell(row=audit_row, column=col_idx)
            c.border = cell_border
            if audit_row % 2 == 1:
                c.fill = zebra_fill
                
        # Highlight Quality Score
        if item[0] == "Data Quality Score":
            m_name.fill = accent_fill
            m_raw.fill = accent_fill
            m_clean.fill = accent_fill
            m_imp.fill = accent_fill
            
        audit_row += 1
        
    # Write Audit Logs
    ws_audit.cell(row=audit_row+2, column=1, value="Cleaning Action Log").font = section_font
    ws_audit.merge_cells(start_row=audit_row+3, start_column=1, end_row=audit_row+3, end_column=4)
    cell_log_hdr = ws_audit.cell(row=audit_row+3, column=1, value="Description of Automated Action Taken")
    cell_log_hdr.font = header_font
    cell_log_hdr.fill = header_fill
    cell_log_hdr.alignment = center_align
    cell_log_hdr.border = header_border
    
    log_idx = audit_row + 4
    for entry in log:
        ws_audit.merge_cells(start_row=log_idx, start_column=1, end_row=log_idx, end_column=4)
        c_log = ws_audit.cell(row=log_idx, column=1, value=f"• {entry}")
        c_log.font = data_font
        c_log.alignment = left_align
        
        # Apply borders and formatting to the merged log cell
        for c_c in range(1, 5):
            ws_audit.cell(row=log_idx, column=c_c).border = cell_border
            if log_idx % 2 == 1:
                ws_audit.cell(row=log_idx, column=c_c).fill = zebra_fill
        log_idx += 1
        
    # -------------------------------------------------------------
    # AUTO-FIT COLUMN WIDTHS & GRIDLINES ACROSS SHETS
    # -------------------------------------------------------------
    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            
            # Avoid using merged cells to auto-fit since they distort width
            for cell in col:
                # Skip merged range checks if the cell coordinates are merged (especially banner)
                is_merged = False
                for merged_range in sheet.merged_cells.ranges:
                    if cell.coordinate in merged_range and cell.coordinate != merged_range.start_cell.coordinate:
                        is_merged = True
                        break
                if is_merged:
                    continue
                    
                val_str = str(cell.value or '')
                # Handle formula values lengths roughly
                if val_str.startswith('='):
                    val_str = "Total Value"
                if len(val_str) > max_len:
                    max_len = len(val_str)
            
            sheet.column_dimensions[col_letter].width = max(max_len + 3, 12)
            
    # Save Workbook
    wb.save(output_path)
    print(f"Generated formatted Excel report at: {output_path}")
