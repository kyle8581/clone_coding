"""
Advanced features example for Spreadsheet SDK
"""

from spreadsheet_sdk import SpreadsheetClient
import random


def main():
    # Initialize and login
    client = SpreadsheetClient("http://localhost:8000")
    client.login("demo@example.com", "password123")
    
    # Create a spreadsheet for demonstration
    spreadsheet = client.create_spreadsheet("Advanced Features Demo")
    sheet = spreadsheet.sheets[0]
    sheet_id = sheet.id
    
    print(f"Created spreadsheet: {spreadsheet.title}")
    
    # 1. Batch Update Cells
    print("\n1. Batch updating cells...")
    cells_data = []
    
    # Add headers
    headers = ["Product", "Jan", "Feb", "Mar", "Apr", "Total"]
    for col, header in enumerate(headers, start=1):
        cells_data.append({
            "row": 1,
            "column": col,
            "value": header,
            "format": {
                "bold": True,
                "backgroundColor": "#2196F3",
                "color": "#FFFFFF"
            }
        })
    
    # Add product data
    products = ["Widget A", "Widget B", "Widget C", "Widget D"]
    for row, product in enumerate(products, start=2):
        cells_data.append({"row": row, "column": 1, "value": product})
        
        # Add sales figures
        for col in range(2, 6):
            cells_data.append({
                "row": row,
                "column": col,
                "value": str(random.randint(1000, 5000))
            })
        
        # Add total formula
        cells_data.append({
            "row": row,
            "column": 6,
            "formula": f"=SUM(B{row}:E{row})"
        })
    
    # Batch update
    updated_cells = client.batch_update_cells(sheet_id, cells_data)
    print(f"Updated {len(updated_cells)} cells in batch")
    
    # 2. Create Named Range
    print("\n2. Creating named range...")
    named_range = client.create_named_range(
        spreadsheet_id=spreadsheet.id,
        name="SalesData",
        sheet_id=sheet_id,
        start_row=2,
        start_column=2,
        end_row=5,
        end_column=5
    )
    print(f"Created named range: {named_range.name}")
    
    # 3. Create Chart
    print("\n3. Creating chart...")
    chart = client.create_chart(
        sheet_id=sheet_id,
        chart_type="bar",
        data_range={
            "start_row": 1,
            "start_column": 1,
            "end_row": 5,
            "end_column": 5
        },
        title="Monthly Sales by Product",
        options={
            "legend": {"position": "right"},
            "colors": ["#2196F3", "#4CAF50", "#FFC107", "#F44336"]
        },
        position={"x": 100, "y": 200, "width": 600, "height": 400}
    )
    print(f"Created chart: {chart.title}")
    
    # 4. Sort Data
    print("\n4. Sorting data...")
    client.sort_range(
        sheet_id=sheet_id,
        start_row=2,
        start_column=1,
        end_row=5,
        end_column=6,
        sort_column=1,  # Sort by product name
        ascending=True
    )
    print("Sorted data by product name")
    
    # 5. Conditional Formatting
    print("\n5. Creating conditional formatting...")
    conditional_format = client.create_conditional_format(
        sheet_id=sheet_id,
        start_row=2,
        start_column=2,
        end_row=5,
        end_column=5,
        rule_type="cellIs",
        rule_config={
            "operator": "greaterThan",
            "value": 3000,
            "format": {
                "backgroundColor": "#4CAF50",
                "color": "#FFFFFF"
            }
        },
        priority=1
    )
    print("Created conditional formatting rule")
    
    # 6. Add Another Sheet
    print("\n6. Creating additional sheet...")
    summary_sheet = client.create_sheet(
        spreadsheet_id=spreadsheet.id,
        title="Summary"
    )
    print(f"Created sheet: {summary_sheet.title}")
    
    # Add summary data
    client.update_cell(summary_sheet.id, 1, 1, value="Summary Statistics")
    client.update_cell(summary_sheet.id, 1, 1, format={
        "bold": True,
        "fontSize": 16,
        "color": "#2196F3"
    })
    
    client.update_cell(summary_sheet.id, 3, 1, value="Total Products:")
    client.update_cell(summary_sheet.id, 3, 2, value=str(len(products)))
    
    client.update_cell(summary_sheet.id, 4, 1, value="Report Date:")
    client.update_cell(summary_sheet.id, 4, 2, formula="=TODAY()")
    
    # 7. Update Row/Column Properties
    print("\n7. Updating row/column properties...")
    client.update_row_property(sheet_id, 1, height=30)
    client.update_column_property(sheet_id, 1, width=150)
    print("Updated row height and column width")
    
    # 8. Export Data
    print("\n8. Exporting data...")
    csv_data = client.export_data(sheet_id, "csv", "sales_report.csv")
    print(f"Exported {len(csv_data)} bytes to sales_report.csv")
    
    xlsx_data = client.export_data(sheet_id, "xlsx", "sales_report.xlsx")
    print(f"Exported {len(xlsx_data)} bytes to sales_report.xlsx")
    
    # 9. Share Spreadsheet (if another user exists)
    print("\n9. Sharing spreadsheet...")
    try:
        permission = client.add_permission(
            spreadsheet_id=spreadsheet.id,
            user_email="colleague@example.com",
            permission_level="viewer"
        )
        print(f"Shared with colleague@example.com as {permission.permission_level}")
    except Exception as e:
        print(f"Note: Could not share (user may not exist): {e}")
    
    # 10. Recalculate Formulas
    print("\n10. Recalculating formulas...")
    result = client.recalculate_formulas(sheet_id)
    print(f"Recalculation result: {result}")
    
    print(f"\n✅ Advanced features demo completed!")
    print(f"Spreadsheet ID: {spreadsheet.id}")
    print(f"Access at: http://localhost/spreadsheet/{spreadsheet.id}")


if __name__ == "__main__":
    main()

