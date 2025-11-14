"""
Comprehensive formula examples for Spreadsheet SDK
"""

from spreadsheet_sdk import SpreadsheetClient


def main():
    # Initialize and login
    client = SpreadsheetClient("http://localhost:8000")
    client.login("demo@example.com", "password123")
    
    # Create a spreadsheet
    spreadsheet = client.create_spreadsheet("Formula Examples")
    sheet_id = spreadsheet.sheets[0].id
    
    print(f"Created spreadsheet: {spreadsheet.title}")
    
    # Mathematical Formulas
    print("\n=== Mathematical Formulas ===")
    
    client.update_cell(sheet_id, 1, 1, value="Mathematical Functions")
    client.update_cell(sheet_id, 1, 1, format={"bold": True, "fontSize": 14})
    
    # Sample data
    client.update_cell(sheet_id, 2, 1, value="10")
    client.update_cell(sheet_id, 2, 2, value="20")
    client.update_cell(sheet_id, 2, 3, value="30")
    client.update_cell(sheet_id, 2, 4, value="40")
    client.update_cell(sheet_id, 2, 5, value="50")
    
    formulas = [
        ("SUM", "=SUM(A2:E2)", "Sum of values"),
        ("AVERAGE", "=AVERAGE(A2:E2)", "Average of values"),
        ("COUNT", "=COUNT(A2:E2)", "Count of numbers"),
        ("MIN", "=MIN(A2:E2)", "Minimum value"),
        ("MAX", "=MAX(A2:E2)", "Maximum value"),
        ("ROUND", "=ROUND(A2/3, 2)", "Round to 2 decimals"),
        ("ABS", "=ABS(-25)", "Absolute value"),
        ("SQRT", "=SQRT(A2)", "Square root"),
        ("POWER", "=POWER(2, 8)", "2 to power of 8"),
        ("MOD", "=MOD(A2, 3)", "Modulo operation"),
    ]
    
    row = 4
    for name, formula, description in formulas:
        client.update_cell(sheet_id, row, 1, value=name)
        client.update_cell(sheet_id, row, 2, formula=formula)
        client.update_cell(sheet_id, row, 3, value=description)
        row += 1
    
    # Logical Formulas
    print("\n=== Logical Formulas ===")
    
    row += 2
    client.update_cell(sheet_id, row, 1, value="Logical Functions")
    client.update_cell(sheet_id, row, 1, format={"bold": True, "fontSize": 14})
    row += 1
    
    logical_formulas = [
        ("IF", "=IF(A2>25, 'High', 'Low')", "Conditional logic"),
        ("AND", "=AND(A2>5, A2<100)", "All conditions true"),
        ("OR", "=OR(A2=10, A2=20)", "Any condition true"),
        ("NOT", "=NOT(A2>100)", "Negation"),
    ]
    
    for name, formula, description in logical_formulas:
        client.update_cell(sheet_id, row, 1, value=name)
        client.update_cell(sheet_id, row, 2, formula=formula)
        client.update_cell(sheet_id, row, 3, value=description)
        row += 1
    
    # Text Formulas
    print("\n=== Text Formulas ===")
    
    row += 2
    client.update_cell(sheet_id, row, 1, value="Text Functions")
    client.update_cell(sheet_id, row, 1, format={"bold": True, "fontSize": 14})
    row += 1
    
    # Sample text data
    client.update_cell(sheet_id, row, 1, value="Hello World")
    row += 1
    
    text_formulas = [
        ("CONCATENATE", "=CONCATENATE('Hello', ' ', 'World')", "Join text"),
        ("LEFT", f"=LEFT(A{row-1}, 5)", "First 5 characters"),
        ("RIGHT", f"=RIGHT(A{row-1}, 5)", "Last 5 characters"),
        ("MID", f"=MID(A{row-1}, 7, 5)", "Middle substring"),
        ("LEN", f"=LEN(A{row-1})", "Text length"),
        ("UPPER", f"=UPPER(A{row-1})", "Convert to uppercase"),
        ("LOWER", f"=LOWER(A{row-1})", "Convert to lowercase"),
    ]
    
    for name, formula, description in text_formulas:
        client.update_cell(sheet_id, row, 1, value=name)
        client.update_cell(sheet_id, row, 2, formula=formula)
        client.update_cell(sheet_id, row, 3, value=description)
        row += 1
    
    # Statistical Formulas
    print("\n=== Statistical Formulas ===")
    
    row += 2
    client.update_cell(sheet_id, row, 1, value="Statistical Functions")
    client.update_cell(sheet_id, row, 1, format={"bold": True, "fontSize": 14})
    row += 1
    
    statistical_formulas = [
        ("MEDIAN", "=MEDIAN(A2:E2)", "Median value"),
        ("STDEV", "=STDEV(A2:E2)", "Standard deviation"),
        ("VAR", "=VAR(A2:E2)", "Variance"),
    ]
    
    for name, formula, description in statistical_formulas:
        client.update_cell(sheet_id, row, 1, value=name)
        client.update_cell(sheet_id, row, 2, formula=formula)
        client.update_cell(sheet_id, row, 3, value=description)
        row += 1
    
    # Date Formulas
    print("\n=== Date Formulas ===")
    
    row += 2
    client.update_cell(sheet_id, row, 1, value="Date Functions")
    client.update_cell(sheet_id, row, 1, format={"bold": True, "fontSize": 14})
    row += 1
    
    date_formulas = [
        ("TODAY", "=TODAY()", "Current date"),
        ("NOW", "=NOW()", "Current date and time"),
    ]
    
    for name, formula, description in date_formulas:
        client.update_cell(sheet_id, row, 1, value=name)
        client.update_cell(sheet_id, row, 2, formula=formula)
        client.update_cell(sheet_id, row, 3, value=description)
        row += 1
    
    # Lookup Example
    print("\n=== Lookup Example ===")
    
    # Create a lookup table in another sheet
    lookup_sheet = client.create_sheet(spreadsheet.id, "Lookup Table")
    
    # Product lookup data
    products = [
        ("Product", "Price"),
        ("Widget A", "100"),
        ("Widget B", "150"),
        ("Widget C", "200"),
    ]
    
    for i, (product, price) in enumerate(products, start=1):
        client.update_cell(lookup_sheet.id, i, 1, value=product)
        client.update_cell(lookup_sheet.id, i, 2, value=price)
    
    print("\n✅ Formula examples completed!")
    print(f"Spreadsheet ID: {spreadsheet.id}")
    print(f"Access at: http://localhost/spreadsheet/{spreadsheet.id}")
    
    # Display some results
    print("\n=== Sample Results ===")
    cells = client.get_sheet_cells(sheet_id)
    for cell in cells[:20]:  # Show first 20 cells
        if cell.computed_value:
            print(f"Cell ({cell.row}, {cell.column}): {cell.computed_value}")


if __name__ == "__main__":
    main()

