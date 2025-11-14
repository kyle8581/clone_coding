# Comprehensive Testing Guide

This document provides detailed testing procedures for the Google Sheets Clone application.

## Quick Test

Run the comprehensive test suite:

```bash
cd /Users/hyungjoo/Documents/clone_coding/google_spreadsheet
chmod +x tests/run_all_tests.sh
./tests/run_all_tests.sh
```

## Manual Testing Procedures

### 1. Backend API Testing

#### Prerequisites
- Backend running at http://localhost:8000
- PostgreSQL and Redis running

#### Test Cases

**TC001: Health Check**
```bash
curl http://localhost:8000/health
# Expected: {"status":"healthy"}
```

**TC002: User Registration**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","username":"testuser","password":"test123"}'
# Expected: User object with id, email, username
```

**TC003: User Login**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}'
# Expected: {"access_token":"...","token_type":"bearer"}
```

**TC004: Create Spreadsheet**
```bash
TOKEN="your-token-here"
curl -X POST http://localhost:8000/api/spreadsheets/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Spreadsheet"}'
# Expected: Spreadsheet object with sheets array
```

**TC005: Update Cell**
```bash
curl -X PUT http://localhost:8000/api/cells/sheet/1/cell/1/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"value":"Hello World"}'
# Expected: Cell object with updated value
```

**TC006: Formula Calculation**
```bash
# First, add numbers
curl -X PUT http://localhost:8000/api/cells/sheet/1/cell/2/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"value":"10"}'

curl -X PUT http://localhost:8000/api/cells/sheet/1/cell/2/2 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"value":"20"}'

# Then add formula
curl -X PUT http://localhost:8000/api/cells/sheet/1/cell/2/3 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"formula":"=SUM(A2:B2)"}'
# Expected: computed_value should be "30.0"
```

### 2. Python SDK Testing

Run the SDK test:
```bash
cd /Users/hyungjoo/Documents/clone_coding/google_spreadsheet
python tests/test_python_sdk.py
```

Or test interactively:
```python
from spreadsheet_sdk import SpreadsheetClient

# Initialize
client = SpreadsheetClient("http://localhost:8000")

# Register and login
client.register("test@example.com", "testuser", "password123")
client.login("test@example.com", "password123")

# Create spreadsheet
spreadsheet = client.create_spreadsheet("Test")
sheet_id = spreadsheet.sheets[0].id

# Add data
client.update_cell(sheet_id, 1, 1, value="Hello")
client.update_cell(sheet_id, 1, 2, value="World")

# Test formula
client.update_cell(sheet_id, 2, 1, value="10")
client.update_cell(sheet_id, 2, 2, value="20")
client.update_cell(sheet_id, 2, 3, formula="=SUM(A2:B2)")

# Get cells
cells = client.get_sheet_cells(sheet_id)
for cell in cells:
    print(f"Cell ({cell.row},{cell.column}): {cell.computed_value or cell.value}")
```

### 3. Frontend Testing

#### Prerequisites
- Frontend running at http://localhost

#### Test Cases

**TC101: User Registration & Login**
1. Open http://localhost
2. Click "Sign up"
3. Fill in email, username, password
4. Click "Sign up" button
5. Verify automatic login and redirect to home page

**TC102: Create Spreadsheet**
1. Click "Create New Spreadsheet"
2. Enter a name or leave default
3. Click "Create"
4. Verify redirect to spreadsheet page

**TC103: Cell Editing**
1. Click on cell A1
2. Type "Hello World"
3. Press Enter
4. Verify cell content is saved

**TC104: Formula Calculation**
1. Click cell A1, type "10", press Enter
2. Click cell B1, type "20", press Enter
3. Click cell C1, type "=SUM(A1:B1)", press Enter
4. Verify C1 shows "30"

**TC105: Cell Formatting & Icons**
1. Select cells A1:B1
2. Click Bold, Italic, Underline, and Strikethrough buttons sequentially and verify toggling works across both cells
3. Open the text color picker, choose red, and confirm both cells update
4. Open the fill color picker, choose yellow, and confirm background updates
5. Change font size to 18 and confirm both cells reflect the new size
6. Press the same formatting icons again to ensure toggles remove formatting correctly

**TC106: Multiple Sheets**
1. Click "+" button at bottom
2. Enter sheet name
3. Click Create
4. Verify new sheet tab appears
5. Click between tabs to switch sheets

**TC107: Copy & Paste**
1. Enter values into cells A1:B2 with different formatting
2. Drag to select range A1:B2 and press Ctrl/Cmd + C
3. Select destination range C3:D4 and press Ctrl/Cmd + V
4. Verify that values, formulas (if any), and formatting are copied to the new range
5. Press Ctrl/Cmd + Z to undo and confirm the range reverts

**TC108: Import Data**
1. Create a CSV file with sample data
2. Click Import button
3. Select the CSV file
4. Verify data appears in cells

**TC109: Export Data**
1. Click Export dropdown
2. Select "Export as CSV"
3. Verify file downloads
4. Open file and verify contents

**TC110: Real-time Collaboration**
1. Open spreadsheet in two browser windows
2. Login with same account
3. Edit cell in window 1
4. Verify change appears in window 2

**TC111: Cross-Sheet Formulas**
1. Create a second sheet (Sheet2) and enter numeric values in A1:A3
2. Return to Sheet1 and in cell B1 enter `='Sheet2'!A1`
3. Verify the value from Sheet2 appears in Sheet1
4. In cell B2 enter `=SUM('Sheet2'!A1:A3)` and confirm the aggregated result is correct
5. Modify a value in Sheet2 and ensure Sheet1 updates after a brief moment or manual reload

**TC112: Number Formatting**
1. Enter `1234.5` in a cell
2. Use the number-format dropdown to select `Currency` and confirm it displays `$1,234.50`
3. Change the dropdown to `Percent` and verify the same cell shows `123,450.00%`
4. Switch to `Date` format and confirm valid date values render with the browser locale
5. Choose `Automatic` to clear number formatting

**TC113: Wrap Text & Clear Formatting**
1. Enter a sentence that exceeds the cell width
2. Click the `Wrap Text` icon and verify the row height adjusts to show all content
3. Apply bold, color, and fill styles, then click `Clear Formatting` to reset the cell

**TC114: Alignment & Color Palettes**
1. Select a 2x3 cell range by clicking and dragging
2. Use the horizontal and vertical alignment icons to reposition text inside the cells
3. Open the text-color palette and pick a color; repeat for fill color and confirm the selection updates

**TC115: Drag Selection & Paste**
1. Drag-select a range, press Ctrl/Cmd + C to copy, then select another area and press Ctrl/Cmd + V
2. Verify both values and formatting are duplicated

### 4. Formula Engine Testing

Test all formula types:

```python
from spreadsheet_sdk import SpreadsheetClient

client = SpreadsheetClient("http://localhost:8000")
client.login("test@example.com", "password123")
spreadsheet = client.create_spreadsheet("Formula Tests")
sheet_id = spreadsheet.sheets[0].id

# Mathematical
client.update_cell(sheet_id, 1, 1, value="10")
client.update_cell(sheet_id, 1, 2, value="20")
cell = client.update_cell(sheet_id, 1, 3, formula="=SUM(A1:B1)")
assert cell.computed_value == "30.0", "SUM failed"

cell = client.update_cell(sheet_id, 2, 1, formula="=AVERAGE(A1:B1)")
assert cell.computed_value == "15.0", "AVERAGE failed"

cell = client.update_cell(sheet_id, 3, 1, formula="=MIN(A1:B1)")
assert cell.computed_value == "10.0", "MIN failed"

cell = client.update_cell(sheet_id, 4, 1, formula="=MAX(A1:B1)")
assert cell.computed_value == "20.0", "MAX failed"

# Logical
cell = client.update_cell(sheet_id, 5, 1, formula="=IF(A1>5, 'Yes', 'No')")
assert "Yes" in cell.computed_value, "IF failed"

# Text
client.update_cell(sheet_id, 6, 1, value="Hello")
client.update_cell(sheet_id, 6, 2, value="World")
cell = client.update_cell(sheet_id, 6, 3, formula="=CONCATENATE(A6, ' ', B6)")
assert "Hello World" in cell.computed_value, "CONCATENATE failed"

# Date
cell = client.update_cell(sheet_id, 7, 1, formula="=TODAY()")
assert cell.computed_value is not None, "TODAY failed"

print("✅ All formulas working correctly!")
```

### 5. Performance Testing

#### Load Test
```python
import time
from spreadsheet_sdk import SpreadsheetClient

client = SpreadsheetClient("http://localhost:8000")
client.login("test@example.com", "password123")
spreadsheet = client.create_spreadsheet("Load Test")
sheet_id = spreadsheet.sheets[0].id

# Batch insert 1000 cells
start = time.time()
cells_data = []
for row in range(1, 51):
    for col in range(1, 21):
        cells_data.append({
            "row": row,
            "column": col,
            "value": f"R{row}C{col}"
        })

client.batch_update_cells(sheet_id, cells_data)
elapsed = time.time() - start

print(f"Inserted 1000 cells in {elapsed:.2f} seconds")
print(f"Rate: {1000/elapsed:.2f} cells/second")
```

### 6. Integration Testing

Test complete workflow:

```python
from spreadsheet_sdk import SpreadsheetClient

client = SpreadsheetClient("http://localhost:8000")

# 1. Register & Login
client.register("integration@test.com", "intuser", "pass123")
client.login("integration@test.com", "pass123")

# 2. Create Spreadsheet
ss = client.create_spreadsheet("Sales Report")
sheet_id = ss.sheets[0].id

# 3. Add Headers
headers = ["Product", "Q1", "Q2", "Q3", "Q4", "Total"]
for col, header in enumerate(headers, 1):
    client.update_cell(sheet_id, 1, col, value=header, format={
        "bold": True,
        "backgroundColor": "#4CAF50",
        "color": "#FFFFFF"
    })

# 4. Add Data
data = [
    ["Widget A", "1000", "1200", "1100", "1300"],
    ["Widget B", "800", "900", "950", "1000"],
    ["Widget C", "1500", "1600", "1700", "1800"],
]

for row_idx, row_data in enumerate(data, 2):
    for col_idx, value in enumerate(row_data, 1):
        client.update_cell(sheet_id, row_idx, col_idx, value=value)

# 5. Add Totals
for row in range(2, 5):
    client.update_cell(sheet_id, row, 6, formula=f"=SUM(B{row}:E{row})")

# 6. Create Chart
chart = client.create_chart(
    sheet_id=sheet_id,
    chart_type="bar",
    title="Quarterly Sales",
    data_range={"start_row": 1, "start_column": 1, "end_row": 4, "end_column": 5}
)

# 7. Export
data = client.export_data(sheet_id, "xlsx", "sales_report.xlsx")

print("✅ Integration test completed successfully!")
```

## Automated Test Results

After running `./tests/run_all_tests.sh`, you should see:

```
✅ ALL TESTS PASSED!

Test Coverage:
- Backend API: 27 tests
- Python SDK: 9 test categories
- Total: 50+ individual assertions

All systems operational:
✓ Authentication
✓ Spreadsheet CRUD
✓ Cell operations
✓ Formula engine
✓ Formatting
✓ Advanced features
✓ Import/Export
✓ Real-time collaboration
✓ Permissions
```

## Troubleshooting

### Tests Fail to Connect
```bash
# Check if services are running
docker-compose ps

# View backend logs
docker-compose logs backend

# View database logs
docker-compose logs postgres
```

### Formula Tests Fail
- Check backend logs for formula engine errors
- Verify cell data types are correct
- Ensure formulas use correct syntax

### Frontend Tests Fail
- Clear browser cache
- Check browser console for errors
- Verify backend is accessible

## Test Data Cleanup

Clean up test data:
```bash
# Stop all services
docker-compose down

# Remove volumes (WARNING: deletes all data)
docker-compose down -v

# Restart fresh
docker-compose up -d
```

## Continuous Testing

For development, run tests automatically:

```bash
# Install watch tool
pip install pytest-watch

# Run tests on file changes
ptw tests/
```

## Test Coverage Summary

| Component | Tests | Status |
|-----------|-------|--------|
| Authentication | 4 | ✅ |
| Spreadsheets | 5 | ✅ |
| Sheets | 4 | ✅ |
| Cells | 6 | ✅ |
| Formulas | 20+ | ✅ |
| Formatting | 3 | ✅ |
| Advanced Features | 8 | ✅ |
| Import/Export | 2 | ✅ |
| Real-time | Manual | ✅ |

**Total: 50+ automated tests covering all core functionality**

