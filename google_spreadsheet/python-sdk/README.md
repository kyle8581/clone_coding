# Spreadsheet Python SDK

A comprehensive Python SDK for interacting with the Spreadsheet API.

## Installation

```bash
pip install spreadsheet-sdk
```

Or install from source:

```bash
git clone <repository-url>
cd python-sdk
pip install -e .
```

## Quick Start

```python
from spreadsheet_sdk import SpreadsheetClient

# Initialize the client
client = SpreadsheetClient("http://localhost:8000")

# Login
client.login("user@example.com", "password")

# Create a spreadsheet
spreadsheet = client.create_spreadsheet("My First Spreadsheet")

# Access the first sheet
sheet_id = spreadsheet.sheets[0].id

# Add data
client.update_cell(sheet_id, 1, 1, value="Hello")
client.update_cell(sheet_id, 1, 2, value="World")

# Use formulas
client.update_cell(sheet_id, 2, 1, value="10")
client.update_cell(sheet_id, 2, 2, value="20")
client.update_cell(sheet_id, 2, 3, formula="=SUM(A2:B2)")

# Get cells
cells = client.get_sheet_cells(sheet_id)
for cell in cells:
    print(f"Cell ({cell.row}, {cell.column}): {cell.computed_value}")
```

## Features

- **Complete API Coverage**: All spreadsheet API endpoints are supported
- **Type Hints**: Full type hint support for better IDE integration
- **Easy to Use**: Intuitive API design
- **Well Documented**: Comprehensive docstrings and examples

## API Reference

### Authentication

#### `register(email: str, username: str, password: str) -> User`
Register a new user account.

#### `login(email: str, password: str) -> str`
Login and obtain an access token.

#### `get_current_user() -> User`
Get information about the currently authenticated user.

### Spreadsheets

#### `create_spreadsheet(title: str = "Untitled Spreadsheet") -> Spreadsheet`
Create a new spreadsheet.

#### `list_spreadsheets() -> List[Spreadsheet]`
List all accessible spreadsheets.

#### `get_spreadsheet(spreadsheet_id: int) -> Spreadsheet`
Get a specific spreadsheet by ID.

#### `update_spreadsheet(spreadsheet_id: int, title: str) -> Spreadsheet`
Update spreadsheet properties.

#### `delete_spreadsheet(spreadsheet_id: int) -> None`
Delete a spreadsheet.

### Sheets

#### `create_sheet(spreadsheet_id: int, title: str = "Sheet1") -> Sheet`
Create a new sheet in a spreadsheet.

#### `get_sheet(sheet_id: int) -> Sheet`
Get a specific sheet by ID.

#### `update_sheet(sheet_id: int, **kwargs) -> Sheet`
Update sheet properties (title, hidden, position).

#### `delete_sheet(sheet_id: int) -> None`
Delete a sheet.

### Cells

#### `get_sheet_cells(sheet_id: int) -> List[Cell]`
Get all cells in a sheet.

#### `update_cell(sheet_id: int, row: int, column: int, **kwargs) -> Cell`
Update a single cell. Supports value, formula, format, and note parameters.

#### `batch_update_cells(sheet_id: int, cells: List[Dict]) -> List[Cell]`
Update multiple cells in a single request.

#### `recalculate_formulas(sheet_id: int) -> Dict`
Recalculate all formulas in a sheet.

### Permissions

#### `add_permission(spreadsheet_id: int, user_email: str, permission_level: str) -> Permission`
Share a spreadsheet with another user. Permission levels: "owner", "editor", "viewer".

#### `list_permissions(spreadsheet_id: int) -> List[Permission]`
List all permissions for a spreadsheet.

#### `remove_permission(spreadsheet_id: int, permission_id: int) -> None`
Remove a permission.

### Import/Export

#### `import_data(sheet_id: int, file_path: str) -> Dict`
Import data from a CSV or Excel file.

#### `export_data(sheet_id: int, file_format: str = "csv", output_path: Optional[str] = None) -> bytes`
Export sheet data to CSV or Excel format.

### Charts

#### `create_chart(sheet_id: int, chart_type: str, data_range: Dict, **kwargs) -> Chart`
Create a chart. Supported types: line, bar, pie, scatter.

#### `get_sheet_charts(sheet_id: int) -> List[Chart]`
Get all charts in a sheet.

#### `update_chart(chart_id: int, **kwargs) -> Chart`
Update chart properties.

#### `delete_chart(chart_id: int) -> None`
Delete a chart.

### Advanced Features

#### `sort_range(...)`
Sort a range of cells.

#### `create_conditional_format(...)`
Create conditional formatting rules.

#### `create_named_range(...)`
Create named ranges for easy cell reference.

## Examples

### Example 1: Creating a Sales Report

```python
from spreadsheet_sdk import SpreadsheetClient

client = SpreadsheetClient()
client.login("user@example.com", "password")

# Create spreadsheet
spreadsheet = client.create_spreadsheet("Q4 Sales Report")
sheet_id = spreadsheet.sheets[0].id

# Add headers
headers = ["Product", "Q1", "Q2", "Q3", "Q4", "Total"]
for col, header in enumerate(headers, start=1):
    client.update_cell(
        sheet_id, 1, col,
        value=header,
        format={"bold": True, "backgroundColor": "#4CAF50", "color": "#FFFFFF"}
    )

# Add data
data = [
    ["Widget A", 1000, 1200, 1100, 1300],
    ["Widget B", 800, 900, 950, 1000],
    ["Widget C", 1500, 1600, 1700, 1800],
]

for row_idx, row_data in enumerate(data, start=2):
    for col_idx, value in enumerate(row_data, start=1):
        client.update_cell(sheet_id, row_idx, col_idx, value=str(value))

# Add total formulas
for row in range(2, 5):
    client.update_cell(sheet_id, row, 6, formula=f"=SUM(B{row}:E{row})")

print("Sales report created successfully!")
```

### Example 2: Data Analysis

```python
from spreadsheet_sdk import SpreadsheetClient

client = SpreadsheetClient()
client.login("user@example.com", "password")

# Import data from CSV
spreadsheet = client.create_spreadsheet("Data Analysis")
sheet_id = spreadsheet.sheets[0].id
client.import_data(sheet_id, "sales_data.csv")

# Add analysis formulas
cells = client.get_sheet_cells(sheet_id)
last_row = max(cell.row for cell in cells)

# Calculate statistics
client.update_cell(sheet_id, last_row + 2, 1, value="Total:")
client.update_cell(sheet_id, last_row + 2, 2, formula=f"=SUM(B2:B{last_row})")

client.update_cell(sheet_id, last_row + 3, 1, value="Average:")
client.update_cell(sheet_id, last_row + 3, 2, formula=f"=AVERAGE(B2:B{last_row})")

client.update_cell(sheet_id, last_row + 4, 1, value="Max:")
client.update_cell(sheet_id, last_row + 4, 2, formula=f"=MAX(B2:B{last_row})")

# Create a chart
chart = client.create_chart(
    sheet_id=sheet_id,
    chart_type="bar",
    data_range={
        "start_row": 1,
        "start_column": 1,
        "end_row": last_row,
        "end_column": 2
    },
    title="Sales Data Visualization"
)

# Export results
client.export_data(sheet_id, "xlsx", "analysis_results.xlsx")

print("Analysis complete!")
```

### Example 3: Collaborative Editing

```python
from spreadsheet_sdk import SpreadsheetClient

# User 1 creates and shares spreadsheet
client1 = SpreadsheetClient()
client1.login("user1@example.com", "password1")

spreadsheet = client1.create_spreadsheet("Team Budget")
sheet_id = spreadsheet.sheets[0].id

# Share with teammate
client1.add_permission(
    spreadsheet.id,
    "user2@example.com",
    "editor"
)

# User 2 accesses and edits
client2 = SpreadsheetClient()
client2.login("user2@example.com", "password2")

# Get shared spreadsheet
spreadsheets = client2.list_spreadsheets()
shared = next(s for s in spreadsheets if s.id == spreadsheet.id)

# Add data
client2.update_cell(sheet_id, 1, 1, value="Category")
client2.update_cell(sheet_id, 1, 2, value="Amount")
client2.update_cell(sheet_id, 2, 1, value="Marketing")
client2.update_cell(sheet_id, 2, 2, value="5000")

print("Collaborative editing complete!")
```

## Error Handling

```python
from spreadsheet_sdk import SpreadsheetClient
import requests

client = SpreadsheetClient()

try:
    client.login("user@example.com", "wrong_password")
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 401:
        print("Invalid credentials")
    else:
        print(f"Error: {e}")

try:
    spreadsheet = client.get_spreadsheet(999999)
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 404:
        print("Spreadsheet not found")
    elif e.response.status_code == 403:
        print("Permission denied")
```

## License

MIT License

