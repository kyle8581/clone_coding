"""
Basic usage example for Spreadsheet SDK
"""

from spreadsheet_sdk import SpreadsheetClient


def main():
    # Initialize client
    client = SpreadsheetClient("http://localhost:8000")
    
    # Register a new user (or skip if already registered)
    try:
        user = client.register("demo@example.com", "demouser", "password123")
        print(f"Registered user: {user.username}")
    except Exception as e:
        print(f"User already exists or error: {e}")
    
    # Login
    token = client.login("demo@example.com", "password123")
    print(f"Logged in successfully")
    
    # Get current user
    user = client.get_current_user()
    print(f"Current user: {user.username} ({user.email})")
    
    # Create a spreadsheet
    spreadsheet = client.create_spreadsheet("My First Spreadsheet")
    print(f"Created spreadsheet: {spreadsheet.title} (ID: {spreadsheet.id})")
    
    # Get the first sheet
    sheet = spreadsheet.sheets[0]
    print(f"First sheet: {sheet.title} (ID: {sheet.id})")
    
    # Add some data
    print("\nAdding data to cells...")
    client.update_cell(sheet.id, 1, 1, value="Name")
    client.update_cell(sheet.id, 1, 2, value="Age")
    client.update_cell(sheet.id, 1, 3, value="City")
    
    client.update_cell(sheet.id, 2, 1, value="Alice")
    client.update_cell(sheet.id, 2, 2, value="30")
    client.update_cell(sheet.id, 2, 3, value="New York")
    
    client.update_cell(sheet.id, 3, 1, value="Bob")
    client.update_cell(sheet.id, 3, 2, value="25")
    client.update_cell(sheet.id, 3, 3, value="Los Angeles")
    
    # Format headers
    print("Formatting headers...")
    header_format = {
        "bold": True,
        "fontSize": 12,
        "backgroundColor": "#4CAF50",
        "color": "#FFFFFF",
        "horizontalAlignment": "center"
    }
    
    for col in range(1, 4):
        client.update_cell(sheet.id, 1, col, format=header_format)
    
    # Add a formula
    print("Adding formula...")
    client.update_cell(sheet.id, 5, 1, value="Average Age:")
    client.update_cell(sheet.id, 5, 2, formula="=AVERAGE(B2:B3)")
    
    # Get all cells
    print("\nRetrieving all cells...")
    cells = client.get_sheet_cells(sheet.id)
    print(f"Total cells: {len(cells)}")
    
    for cell in cells:
        display_value = cell.computed_value or cell.value
        if display_value:
            print(f"Cell ({cell.row}, {cell.column}): {display_value}")
    
    # List all spreadsheets
    print("\nListing all spreadsheets...")
    spreadsheets = client.list_spreadsheets()
    for ss in spreadsheets:
        print(f"- {ss.title} (ID: {ss.id})")
    
    print("\n✅ Example completed successfully!")


if __name__ == "__main__":
    main()

