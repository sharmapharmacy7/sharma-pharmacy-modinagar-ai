#!/usr/bin/env python3
"""Daily stock update script for Sharma Pharmacy website.

This script:
1. Reads stock data from Excel file
2. Generates HTML/JS code to display stock on website
3. Can be run daily to update stock levels

Usage:
    python update_stock_daily.py

Requires:
    - openpyxl (preinstalled)
    - pandas (preinstalled)
"""

import os
import sys
import json
from datetime import datetime

# Try to import required libraries
try:
    import openpyxl
    import pandas as pd
except ImportError as e:
    print(f"Missing required library: {e}")
    print("Installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl", "pandas"])
    import openpyxl
    import pandas as pd


def read_excel_stock_file(filepath):
    """Read stock data from Excel file using pandas."""
    try:
        # Read all sheets
        xl = pd.ExcelFile(filepath)
        sheet_names = xl.sheet_names
        print(f"📊 Found {len(sheet_names)} sheet(s): {sheet_names}")

        stock_data = []

        for sheet_name in sheet_names:
            df = pd.read_excel(filepath, sheet_name=sheet_name)
            print(f"\n📋 Sheet: '{sheet_name}'")
            print(f"   Rows: {len(df)}, Columns: {len(df.columns)}")
            print(f"   Columns: {list(df.columns)}")

            # Convert to dict records
            for _, row in df.iterrows():
                record = {}
                for col in df.columns:
                    val = row[col]
                    # Handle NaN/None
                    if pd.isna(val):
                        val = ""
                    record[col] = val
                stock_data.append(record)

        return stock_data, sheet_names

    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")
        import traceback
        traceback.print_exc()
        return [], []


def generate_html_stock_display(stock_data, max_items=50):
    """Generate HTML code to display stock on pharmacy website."""
    if not stock_data:
        return "<p>No stock data available</p>"

    # Limit items for display
    display_data = stock_data[:max_items]

    html = '''<!-- Stock Display Section -->
<section id="stock" class="card">
    <h2>💊 Current Stock <span id="stock-count">''' + str(len(display_data)) + '''</span> Items</h2>
    <div class="grid">
'''

    for i, item in enumerate(display_data):
        # Get values safely
        product_name = item.get('Product Name', item.get('Medicine', item.get('Name', 'Unknown'))) or 'Unknown'
        quantity = item.get('Quantity', item.get('Stock', item.get('Stock Qty', ''))) or ''
        min_stock = item.get('Min Stock', item.get('Reorder Level', '')) or ''
        location = item.get('Location', item.get('Branch', '')) or ''
        status = item.get('Status', item.get('Status', item.get('Available', ''))) or ''

        # Determine status class
        if status and str(status).lower() in ['in stock', 'available', 'yes']:
            status_class = "in-stock"
            status_text = "✅ In Stock"
        elif status and str(status).lower() in ['out of stock', 'no', 'unavailable']:
            status_class = "out-stock"
            status_text = "❌ Out of Stock"
        else:
            # Check quantity
            try:
                qty = float(quantity) if quantity else 0
                if qty <= 0:
                    status_class = "out-stock"
                    status_text = "❌ Out of Stock"
                elif qty < 10:
                    status_class = "low-stock"
                    status_text = "⚠️ Low Stock"
                else:
                    status_class = "in-stock"
                    status_text = "✅ In Stock"
            except (ValueError, TypeError):
                status_class = "unknown"
                status_text = "? Unknown"

        html += f'''    <div class="item">
        <div class="label">{product_name}</div>
        <div>
            <span class="qty">Stock: ''' + str(quantity) + '''</span>
            <span class="status ''' + status_class + '''">''' + status_text + '''</span>
        </div>
        ''' + (f'<div class="small">Min: {min_stock}</div>' if min_stock else '') + '''
        ''' + (f'<div class="small">Loc: {location}</div>' if location else '') + '''
    </div>'''

    html += '''    </div>
    <div class="notice">
        <b>Note:</b> Stock levels change frequently. Please contact the pharmacy for real-time availability of specific medicines.
    </div>
</section>'''

    return html


def generate_update_script():
    """Generate a cron job script for daily updates."""
    html = '''<!-- Daily Update Script -->
<script>
function updateStockFromExcel() {
    // This function can be called to refresh stock data
    // In a real implementation, this would fetch updated data from server
    console.log('Stock update triggered');
    // Reload or fetch new data
    location.reload();
}
</script>
<button onclick="updateStockFromExcel()" style="margin:10px;padding:8px;">
    🔄 Update Stock
</button>'''

    return html


def main():
    """Main function to process stock data and generate output."""
    print("=" * 60)
    print("🏥 Sharma Pharmacy - Daily Stock Update Tool")
    print("=" * 60)
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Find the Excel file
    uploads_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'uploads')
    excel_file = os.path.join(uploads_dir, "Current_Stock_Products_with_Value-SHARMA_PHARMACY-2026-12-06_to_2026-12-13.xlsx")

    # Also check relative paths
    if not os.path.exists(excel_file):
        # Try current directory
        excel_file = "Current_Stock_Products_with_Value-SHARMA_PHARMACY-2026-12-06_to_2026-12-13.xlsx"

    if not os.path.exists(excel_file):
        # List files in uploads
        if os.path.exists(uploads_dir):
            files = os.listdir(uploads_dir)
            print(f"📁 Files in uploads directory: {files}")
            # Find xlsx files
            xlsx_files = [f for f in files if f.endswith('.xlsx')]
            if xlsx_files:
                excel_file = os.path.join(uploads_dir, xlsx_files[0])
                print(f"📋 Using: {excel_file}")
            else:
                print("❌ No Excel file found")
                return
        else:
            print("❌ Uploads directory not found")
            return
    else:
        print("❌ Excel file not found in uploads directory or current directory")
        return

    print(f"\n📂 Reading: {excel_file}")
    print("-" * 60)

    # Read stock data
    stock_data, sheet_names = read_excel_stock_file(excel_file)

    if not stock_data:
        print("⚠️ No stock data found in the Excel file")
        return

    print(f"\n✅ Successfully read {len(stock_data)} stock records")
    print(f"📊 Sheets: {', '.join(sheet_names)}")

    # Generate HTML stock display
    print("\n🔨 Generating HTML stock display...")
    html_stock = generate_html_stock_display(stock_data, max_items=100)

    # Generate update script
    html_update = generate_update_script()

    # Write output files
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'outputs')
    os.makedirs(output_dir, exist_ok=True)

    # Write stock HTML
    stock_html_path = os.path.join(output_dir, "stock_display.html")
    with open(stock_html_path, 'w', encoding='utf-8') as f:
        f.write(html_stock)
    print(f"✅ Stock HTML written to: {stock_html_path}")

    # Write update script
    update_script_path = os.path.join(output_dir, "stock_update.html")
    with open(update_script_path, 'w', encoding='utf-8') as f:
        f.write(html_update)
    print(f"✅ Update script written to: {update_script_path}")

    # Summary
    print("\n" + "=" * 60)
    print("📈 SUMMARY")
    print("=" * 60)
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d')}")
    print(f"📦 Total Records: {len(stock_data)}")
    print(f"🖥️ Items Displayed: Up to 100 on website")
    print(f"📄 HTML File: stock_display.html")
    print(f"🔄 Update Script: stock_update.html")
    print("\n💡 NEXT STEPS:")
    print("1. Copy stock_display.html to your website")
    print("2. Add the Update Stock button to your site")
    print("3. Schedule this script to run daily (cron job)")
    print("4. Update Excel file when new stock arrives")
    print("=" * 60)


if __name__ == "__main__":
    main()