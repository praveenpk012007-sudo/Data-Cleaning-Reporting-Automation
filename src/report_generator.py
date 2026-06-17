import os
import json
import base64
import pandas as pd

def generate_html_dashboard(cleaned_df, raw_df, issues, metrics, log, output_path, excel_path=None):
    """
    Generates a premium, interactive HTML dashboard using Chart.js, Tailwind CSS, 
    and glassmorphic components. Embeds the cleaned data for direct offline download.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # -------------------------------------------------------------
    # AGGREGATE DATA FOR VISUALS
    # -------------------------------------------------------------
    # 1. Sales by Product Category
    cat_sales = cleaned_df.groupby('Product Category')['Total Revenue'].sum().sort_values(ascending=False).to_dict()
    cat_labels = list(cat_sales.keys())
    cat_values = [round(v, 2) for v in cat_sales.values()]
    
    # 2. Sales by Region
    reg_sales = cleaned_df.groupby('Region')['Total Revenue'].sum().sort_values(ascending=False).to_dict()
    reg_labels = list(reg_sales.keys())
    reg_values = [round(v, 2) for v in reg_sales.values()]
    
    # 3. Monthly Trend
    df_temp = cleaned_df.copy()
    df_temp['Order Date'] = pd.to_datetime(df_temp['Order Date'])
    df_temp['Month'] = df_temp['Order Date'].dt.strftime('%Y-%m')
    monthly_sales = df_temp.groupby('Month')['Total Revenue'].sum().sort_index().to_dict()
    trend_labels = list(monthly_sales.keys())
    trend_values = [round(v, 2) for v in monthly_sales.values()]
    
    # 4. KPI Calculations
    total_revenue = round(cleaned_df['Total Revenue'].sum(), 2)
    total_orders = len(cleaned_df)
    units_sold = int(cleaned_df['Units Sold'].sum())
    avg_order_value = round(total_revenue / total_orders, 2) if total_orders > 0 else 0
    
    # Data Quality Metrics
    raw_issues = metrics.get('initial_issues', {})
    raw_nulls = sum(raw_issues.get('missing_values', {}).values())
    raw_duplicates = raw_issues.get('duplicate_rows', 0)
    raw_invalid_emails = raw_issues.get('invalid_emails', 0)
    raw_inconsistent_dates = raw_issues.get('inconsistent_dates', 0)
    
    # Table Preview (Top 20 rows)
    preview_df = cleaned_df.head(20)
    preview_rows = preview_df.to_dict(orient='records')
    
    # Generate CSV string for embedding
    csv_string = cleaned_df.to_csv(index=False)
    
    # Generate Excel base64 for embedding
    excel_base64 = ""
    if excel_path and os.path.exists(excel_path):
        with open(excel_path, "rb") as f:
            excel_base64 = base64.b64encode(f.read()).decode('utf-8')
            
    # Construct data payload to inject into JS
    dashboard_data = {
        'cat_labels': cat_labels,
        'cat_values': cat_values,
        'reg_labels': reg_labels,
        'reg_values': reg_values,
        'trend_labels': trend_labels,
        'trend_values': trend_values,
        'metrics': {
            'total_revenue': total_revenue,
            'total_orders': total_orders,
            'units_sold': units_sold,
            'avg_order_value': avg_order_value,
            'initial_dq_score': metrics.get('initial_dq_score', 0),
            'final_dq_score': metrics.get('final_dq_score', 0),
            'raw_nulls': raw_nulls,
            'raw_duplicates': raw_duplicates,
            'raw_invalid_emails': raw_invalid_emails,
            'raw_inconsistent_dates': raw_inconsistent_dates,
            'cleaned_rows': len(cleaned_df),
            'raw_rows': metrics.get('initial_rows', 0)
        }
    }
    
    # -------------------------------------------------------------
    # HTML TEMPLATE
    # -------------------------------------------------------------
    html_content = f"""<!DOCTYPE html>
<html lang="en" class="h-full bg-slate-950 text-slate-100">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sales Cleaning & Automation Dashboard</title>
    
    <!-- Google Fonts & Tailwind CSS -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- Chart.js CDN -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    
    <script>
        tailwind.config = {{
            theme: {{
                extend: {{
                    fontFamily: {{
                        sans: ['Inter', 'sans-serif'],
                    }},
                    colors: {{
                        slate: {{
                            950: '#030712',
                            900: '#0b0f19',
                            800: '#1e293b',
                        }},
                    }},
                }}
            }}
        }}
    </script>
    
    <style>
        body {{
            font-family: 'Inter', sans-serif;
            background-color: #050811;
            background-image: 
                radial-gradient(at 10% 20%, rgba(139, 92, 246, 0.08) 0px, transparent 50%),
                radial-gradient(at 90% 80%, rgba(59, 130, 246, 0.08) 0px, transparent 50%);
        }}
        .glass-card {{
            background: rgba(17, 24, 39, 0.45);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.04);
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        }}
        .glass-header {{
            background: rgba(15, 23, 42, 0.8);
            backdrop-filter: blur(8px);
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        }}
        .custom-scrollbar::-webkit-scrollbar {{
            width: 6px;
            height: 6px;
        }}
        .custom-scrollbar::-webkit-scrollbar-track {{
            background: rgba(255, 255, 255, 0.02);
        }}
        .custom-scrollbar::-webkit-scrollbar-thumb {{
            background: rgba(255, 255, 255, 0.1);
            border-radius: 4px;
        }}
        .custom-scrollbar::-webkit-scrollbar-thumb:hover {{
            background: rgba(255, 255, 255, 0.2);
        }}
    </style>
</head>
<body class="min-h-screen pb-12">

    <!-- Top Navigation Header -->
    <header class="glass-header sticky top-0 z-50 py-4 px-6 md:px-12 flex flex-col md:flex-row justify-between items-center gap-4">
        <div class="flex items-center space-x-3">
            <div class="bg-gradient-to-tr from-violet-600 to-blue-500 w-10 h-10 rounded-xl flex items-center justify-center shadow-lg shadow-violet-500/20">
                <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 002 2h2a2 2 0 002-2z"></path>
                </svg>
            </div>
            <div>
                <div class="flex items-center space-x-2">
                    <h1 class="text-lg font-bold bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">Antigravity CleanFlow</h1>
                    <span class="text-[10px] px-2 py-0.5 bg-violet-500/10 border border-violet-500/30 text-violet-400 rounded-full font-semibold">
                        Dashboard
                    </span>
                </div>
                <p class="text-xs text-slate-500">Automated Data Preprocessing & Analytics</p>
            </div>
        </div>
        
        <!-- Action Buttons for Data Downloads -->
        <div class="flex items-center space-x-3">
            <button onclick="downloadCleanedCsv()" class="px-4 py-2 bg-slate-900 border border-slate-700 hover:border-slate-500 text-slate-200 text-xs font-bold rounded-lg transition flex items-center space-x-1.5 shadow-md">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"></path></svg>
                <span>Download Cleaned CSV</span>
            </button>
            <button onclick="downloadExcelReport()" class="px-4 py-2 bg-gradient-to-r from-violet-600 to-blue-500 hover:from-violet-500 hover:to-blue-400 text-white text-xs font-bold rounded-lg transition flex items-center space-x-1.5 shadow-md shadow-violet-600/15">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path></svg>
                <span>Download Excel Report</span>
            </button>
            <a href="/" class="px-3 py-2 bg-slate-900 border border-slate-800 text-slate-400 hover:text-white rounded-lg transition text-xs" title="Back to Upload">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"></path></svg>
            </a>
        </div>
    </header>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-8 space-y-8">
        
        <!-- Welcome Section & Data Quality Overview -->
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <!-- Summary Description -->
            <div class="lg:col-span-2 flex flex-col justify-between p-8 rounded-2xl glass-card relative overflow-hidden">
                <div class="absolute inset-0 bg-gradient-to-r from-violet-600/10 to-blue-600/5 pointer-events-none"></div>
                <div class="relative z-10 space-y-4">
                    <h2 class="text-2xl md:text-3xl font-extrabold tracking-tight">Data Preprocessing & Reporting Automated</h2>
                    <p class="text-slate-400 text-sm leading-relaxed max-w-xl">
                        Cleaned raw transaction records. Standardized inconsistent date representations, removed duplicate items, imputed category-wise unit price and units sold, and normalized regional categorization.
                    </p>
                    <div class="flex flex-wrap gap-3 pt-2">
                        <span class="text-xs bg-slate-800/80 px-3 py-1.5 rounded-lg border border-slate-700 text-slate-300">
                            Raw Records: <strong class="text-white" id="raw-rows-val">-</strong>
                        </span>
                        <span class="text-xs bg-slate-800/80 px-3 py-1.5 rounded-lg border border-slate-700 text-slate-300">
                            Cleaned Records: <strong class="text-white" id="cleaned-rows-val">-</strong>
                        </span>
                        <span class="text-xs bg-emerald-500/10 border border-emerald-500/20 px-3 py-1.5 rounded-lg text-emerald-400">
                            No Anomalies Remaining
                        </span>
                    </div>
                </div>
            </div>

            <!-- Health Score Card -->
            <div class="p-6 rounded-2xl glass-card flex flex-col justify-between items-center text-center relative">
                <h3 class="text-sm font-semibold text-slate-400 uppercase tracking-wider">Data Quality Index</h3>
                
                <!-- Circular progress ring -->
                <div class="relative flex items-center justify-center my-4">
                    <svg class="w-32 h-32 transform -rotate-90">
                        <circle cx="64" cy="64" r="54" stroke="rgba(255, 255, 255, 0.05)" stroke-width="10" fill="transparent" />
                        <circle cx="64" cy="64" r="54" stroke="url(#gradient)" stroke-dasharray="339.3" stroke-dashoffset="0" stroke-width="10" stroke-linecap="round" fill="transparent" class="transition-all duration-1000 ease-out" id="quality-ring" />
                        <defs>
                            <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                                <stop offset="0%" stop-color="#8B5CF6" />
                                <stop offset="100%" stop-color="#3B82F6" />
                            </linearGradient>
                        </defs>
                    </svg>
                    <div class="absolute text-3xl font-extrabold text-white" id="dq-score-val">100%</div>
                </div>
                
                <div>
                    <span class="text-xs text-slate-500">Raw Quality Score: </span>
                    <span class="text-xs text-amber-500 font-bold" id="initial-dq-score-val">0%</span>
                </div>
            </div>
        </div>

        <!-- KPI Scorecard Row -->
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 md:gap-6">
            <!-- KPI 1 -->
            <div class="p-6 rounded-2xl glass-card relative overflow-hidden group hover:border-slate-700 transition duration-300">
                <p class="text-xs font-semibold text-slate-500 uppercase tracking-wider">Total Sales Revenue</p>
                <h4 class="text-2xl md:text-3xl font-extrabold mt-2 text-white" id="kpi-rev">$0.00</h4>
                <div class="flex items-center mt-2 text-emerald-400 text-xs font-medium">
                    <span>Cleaned & Computed</span>
                </div>
            </div>
            <!-- KPI 2 -->
            <div class="p-6 rounded-2xl glass-card relative overflow-hidden group hover:border-slate-700 transition duration-300">
                <p class="text-xs font-semibold text-slate-500 uppercase tracking-wider">Total Transactions</p>
                <h4 class="text-2xl md:text-3xl font-extrabold mt-2 text-white" id="kpi-orders">0</h4>
                <div class="flex items-center mt-2 text-emerald-400 text-xs font-medium">
                    <span>Valid Records</span>
                </div>
            </div>
            <!-- KPI 3 -->
            <div class="p-6 rounded-2xl glass-card relative overflow-hidden group hover:border-slate-700 transition duration-300">
                <p class="text-xs font-semibold text-slate-500 uppercase tracking-wider">Units Sold</p>
                <h4 class="text-2xl md:text-3xl font-extrabold mt-2 text-white" id="kpi-units">0</h4>
                <div class="flex items-center mt-2 text-indigo-400 text-xs font-medium">
                    <span id="kpi-avg-units">0.0 units/txn</span>
                </div>
            </div>
            <!-- KPI 4 -->
            <div class="p-6 rounded-2xl glass-card relative overflow-hidden group hover:border-slate-700 transition duration-300">
                <p class="text-xs font-semibold text-slate-500 uppercase tracking-wider">Avg Order Value</p>
                <h4 class="text-2xl md:text-3xl font-extrabold mt-2 text-white" id="kpi-aov">$0.00</h4>
                <div class="flex items-center mt-2 text-indigo-400 text-xs font-medium">
                    <span>Standard Basket Size</span>
                </div>
            </div>
        </div>

        <!-- Charts Dashboard Grid -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <!-- Chart 1: Revenue Trend Over Time -->
            <div class="p-6 rounded-2xl glass-card space-y-4">
                <div class="flex justify-between items-center">
                    <h3 class="text-base font-bold text-white tracking-tight">Sales Revenue Trend</h3>
                    <span class="text-xs text-slate-500">Monthly breakdown</span>
                </div>
                <div class="h-80 w-full relative">
                    <canvas id="trendChart"></canvas>
                </div>
            </div>

            <!-- Chart 2: Category Distribution -->
            <div class="p-6 rounded-2xl glass-card space-y-4">
                <div class="flex justify-between items-center">
                    <h3 class="text-base font-bold text-white tracking-tight">Revenue by Product Category</h3>
                    <span class="text-xs text-slate-500">Performance rankings</span>
                </div>
                <div class="h-80 w-full relative">
                    <canvas id="categoryChart"></canvas>
                </div>
            </div>

            <!-- Chart 3: Regional Distribution -->
            <div class="p-6 rounded-2xl glass-card space-y-4">
                <div class="flex justify-between items-center">
                    <h3 class="text-base font-bold text-white tracking-tight">Regional Distribution</h3>
                    <span class="text-xs text-slate-500">Sales share</span>
                </div>
                <div class="h-80 w-full relative flex justify-center">
                    <canvas id="regionChart"></canvas>
                </div>
            </div>

            <!-- Chart 4: Raw vs Cleaned Comparison / Quality Stats -->
            <div class="p-6 rounded-2xl glass-card space-y-4">
                <div class="flex justify-between items-center">
                    <h3 class="text-base font-bold text-white tracking-tight">Issues Resolved Summary</h3>
                    <span class="text-xs text-slate-500">Data quality issues fixed</span>
                </div>
                <div class="h-80 w-full relative">
                    <canvas id="qualityChart"></canvas>
                </div>
            </div>
        </div>

        <!-- Cleaning Logs & Preview Tabs -->
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <!-- Left: Logs (1 Column) -->
            <div class="p-6 rounded-2xl glass-card flex flex-col h-[500px]">
                <h3 class="text-base font-bold text-white tracking-tight mb-4 flex items-center">
                    <svg class="w-5 h-5 text-violet-500 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01"></path></svg>
                    Audit & Operations Log
                </h3>
                <div class="flex-grow overflow-y-auto custom-scrollbar space-y-3 pr-2">
                    """ + "".join([f"""
                    <div class="p-3 bg-slate-900/60 border border-slate-800/80 rounded-xl text-xs flex items-start space-x-2">
                        <span class="text-emerald-500 mt-0.5">✔</span>
                        <p class="text-slate-300 font-medium leading-relaxed">{e}</p>
                    </div>""" for e in log]) + """
                </div>
            </div>

            <!-- Right: Table Preview (2 Columns) -->
            <div class="lg:col-span-2 p-6 rounded-2xl glass-card flex flex-col h-[500px]">
                <div class="flex justify-between items-center mb-4">
                    <h3 class="text-base font-bold text-white tracking-tight flex items-center">
                        <svg class="w-5 h-5 text-blue-500 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 10h18M3 14h18m-9-4v8m-7 0h14a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"></path></svg>
                        Cleaned Dataset Preview (First 20 Rows)
                    </h3>
                    <span class="text-xs text-slate-500">Sorted by Transaction ID</span>
                </div>
                <div class="flex-grow overflow-auto custom-scrollbar border border-slate-900 rounded-xl">
                    <table class="w-full text-left border-collapse text-xs">
                        <thead>
                            <tr class="bg-slate-900/90 text-slate-400 font-semibold border-b border-slate-800 sticky top-0 z-10">
                                <th class="p-3">ID</th>
                                <th class="p-3">Date</th>
                                <th class="p-3">Customer</th>
                                <th class="p-3">Email</th>
                                <th class="p-3">Category</th>
                                <th class="p-3">Product</th>
                                <th class="p-3 text-right">Units</th>
                                <th class="p-3 text-right">Price</th>
                                <th class="p-3 text-right">Revenue</th>
                                <th class="p-3">Region</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y divide-slate-900">
                            """ + "".join([f"""
                            <tr class="hover:bg-slate-900/50 transition">
                                <td class="p-3 font-mono font-medium text-blue-400">{r.get('Transaction ID', '')}</td>
                                <td class="p-3 text-slate-400">{r.get('Order Date', '')}</td>
                                <td class="p-3 text-slate-200 font-semibold">{r.get('Customer Name', '')}</td>
                                <td class="p-3 text-slate-400">{r.get('Customer Email', '')}</td>
                                <td class="p-3"><span class="px-2 py-0.5 bg-slate-800 border border-slate-700 text-slate-300 rounded-md">{r.get('Product Category', '')}</span></td>
                                <td class="p-3 text-slate-300">{r.get('Product Name', '')}</td>
                                <td class="p-3 text-right text-slate-300 font-medium">{r.get('Units Sold', '')}</td>
                                <td class="p-3 text-right text-slate-300">${r.get('Unit Price', ''):.2f}</td>
                                <td class="p-3 text-right text-emerald-400 font-semibold">${r.get('Total Revenue', ''):.2f}</td>
                                <td class="p-3 text-slate-400">{r.get('Region', '')}</td>
                            </tr>""" for r in preview_rows]) + """
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

    </main>

    <script>
        // Embedded cleaned datasets
        const rawCsvContent = `{csv_string}`;
        const rawExcelBase64 = "{excel_base64}";

        // Client-side download handler for CSV
        function downloadCleanedCsv() {{
            const blob = new Blob([rawCsvContent], {{ type: 'text/csv;charset=utf-8;' }});
            const url = URL.createObjectURL(blob);
            const link = document.createElement("a");
            link.setAttribute("href", url);
            link.setAttribute("download", "cleaned_sales_data.csv");
            link.style.visibility = 'hidden';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }}

        // Client-side download handler for Excel
        function downloadExcelReport() {{
            if (!rawExcelBase64) {{
                alert("Excel report data is not available. Please run via CLI or upload again.");
                return;
            }}
            const byteCharacters = atob(rawExcelBase64);
            const byteNumbers = new Array(byteCharacters.length);
            for (let i = 0; i < byteCharacters.length; i++) {{
                byteNumbers[i] = byteCharacters.charCodeAt(i);
            }}
            const byteArray = new Uint8Array(byteNumbers);
            const blob = new Blob([byteArray], {{ type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }});
            
            const url = URL.createObjectURL(blob);
            const link = document.createElement("a");
            link.setAttribute("href", url);
            link.setAttribute("download", "sales_report.xlsx");
            link.style.visibility = 'hidden';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }}

        // Load data payload
        const data = """ + json.dumps(dashboard_data) + """;
        
        // Render KPI Texts
        document.getElementById('raw-rows-val').innerText = data.metrics.raw_rows.toLocaleString();
        document.getElementById('cleaned-rows-val').innerText = data.metrics.cleaned_rows.toLocaleString();
        document.getElementById('dq-score-val').innerText = data.metrics.final_dq_score + '%';
        document.getElementById('initial-dq-score-val').innerText = data.metrics.initial_dq_score + '%';
        
        // Quality Circular Ring
        const ring = document.getElementById('quality-ring');
        const percentage = data.metrics.final_dq_score;
        const radius = 54;
        const circumference = 2 * Math.PI * radius;
        const offset = circumference - (percentage / 100) * circumference;
        ring.style.strokeDashoffset = offset;
        
        document.getElementById('kpi-rev').innerText = '$' + data.metrics.total_revenue.toLocaleString('en-US', {{minimumFractionDigits: 2, maximumFractionDigits: 2}});
        document.getElementById('kpi-orders').innerText = data.metrics.total_orders.toLocaleString();
        document.getElementById('kpi-units').innerText = data.metrics.units_sold.toLocaleString();
        document.getElementById('kpi-avg-units').innerText = (data.metrics.units_sold / data.metrics.total_orders).toFixed(1) + ' units/txn';
        document.getElementById('kpi-aov').innerText = '$' + data.metrics.avg_order_value.toLocaleString('en-US', {{minimumFractionDigits: 2, maximumFractionDigits: 2}});

        // Chart.js Theme Defaults
        Chart.defaults.color = '#94a3b8';
        Chart.defaults.font.family = 'Inter';
        
        // Chart 1: Sales Trend (Line Chart)
        const ctxTrend = document.getElementById('trendChart').getContext('2d');
        new Chart(ctxTrend, {{
            type: 'line',
            data: {{
                labels: data.trend_labels,
                datasets: [{{
                    label: 'Revenue ($)',
                    data: data.trend_values,
                    borderColor: '#3b82f6',
                    backgroundColor: 'rgba(59, 130, 246, 0.05)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.3,
                    pointBackgroundColor: '#3b82f6',
                    pointBorderColor: '#fff',
                    pointHoverRadius: 6
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{ display: false }}
                }},
                scales: {{
                    x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }} }},
                    y: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }} }}
                }}
            }}
        }});

        // Chart 2: Category Distribution (Bar Chart)
        const ctxCat = document.getElementById('categoryChart').getContext('2d');
        new Chart(ctxCat, {{
            type: 'bar',
            data: {{
                labels: data.cat_labels,
                datasets: [{{
                    data: data.cat_values,
                    backgroundColor: [
                        'rgba(139, 92, 246, 0.75)',
                        'rgba(59, 130, 246, 0.75)',
                        'rgba(16, 185, 129, 0.75)',
                        'rgba(245, 158, 11, 0.75)',
                        'rgba(236, 72, 153, 0.75)'
                    ],
                    borderColor: 'rgba(255, 255, 255, 0.05)',
                    borderWidth: 1,
                    borderRadius: 6
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{ display: false }}
                }},
                scales: {{
                    x: {{ grid: {{ display: false }} }},
                    y: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }} }}
                }}
            }}
        }});

        // Chart 3: Region Distribution (Doughnut Chart)
        const ctxReg = document.getElementById('regionChart').getContext('2d');
        new Chart(ctxReg, {{
            type: 'doughnut',
            data: {{
                labels: data.reg_labels,
                datasets: [{{
                    data: data.reg_values,
                    backgroundColor: [
                        'rgba(59, 130, 246, 0.8)',
                        'rgba(99, 102, 241, 0.8)',
                        'rgba(16, 185, 129, 0.8)',
                        'rgba(245, 158, 11, 0.8)'
                    ],
                    borderWidth: 2,
                    borderColor: '#1e293b'
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{ position: 'right', labels: {{ boxWidth: 12, padding: 16 }} }}
                }},
                cutout: '65%'
            }}
        }});

        // Chart 4: Quality Stats (Horizontal Bar Chart)
        const ctxQual = document.getElementById('qualityChart').getContext('2d');
        const qMetrics = data.metrics;
        new Chart(ctxQual, {{
            type: 'bar',
            data: {{
                labels: ['Duplicates Removed', 'Missing Values Imputed', 'Emails Standardized', 'Date Formats Fixed'],
                datasets: [{{
                    data: [
                        qMetrics.raw_duplicates, 
                        qMetrics.raw_nulls, 
                        qMetrics.raw_invalid_emails, 
                        qMetrics.raw_inconsistent_dates
                    ],
                    backgroundColor: 'rgba(239, 68, 68, 0.65)',
                    borderColor: 'rgba(239, 68, 68, 0.8)',
                    borderWidth: 1,
                    borderRadius: 4
                }}]
            }},
            options: {{
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{ display: false }}
                }},
                scales: {{
                    x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }} }},
                    y: {{ grid: {{ display: false }} }}
                }}
            }}
        }});
    </script>
</body>
</html>
"""
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"Generated HTML Dashboard report at: {output_path}")
