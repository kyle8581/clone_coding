# Quick Start Guide - 5 Minutes to Running Application

Get the Google Sheets Clone running in 5 minutes!

## Prerequisites

- Docker Desktop installed and running
- Terminal/Command Prompt access

## Step 1: Start the Application (2 minutes)

```bash
# Navigate to the project
cd /Users/hyungjoo/Documents/clone_coding/google_spreadsheet

# Start all services
docker-compose up -d

# Wait for services to start (about 30-60 seconds)
echo "Waiting for services to start..."
sleep 30
```

## Step 2: Verify It's Running (1 minute)

```bash
# Check health
curl http://localhost:8000/health

# Should return: {"status":"healthy"}
```

## Step 3: Access the Application (30 seconds)

Open your browser to: **http://localhost**

You should see the login page!

## Step 4: Create Your First Spreadsheet (1 minute)

1. Click "Sign up" on the login page
2. Enter:
   - Email: `your-email@example.com`
   - Username: `your-username`
   - Password: `password123`
3. Click "Sign up" (you'll be auto-logged in)
4. Click "Create New Spreadsheet"
5. Start adding data!

## Step 5: Test with Python SDK (1 minute)

```bash
# Install SDK
cd python-sdk
pip install -e .

# Run example
cd ..
python python-sdk/examples/basic_usage.py
```

## Quick Verification Test

Run the automated test suite:

```bash
chmod +x tests/run_all_tests.sh
./tests/run_all_tests.sh
```

Expected output:
```
✅ ALL TESTS PASSED!
```

## What You Can Do Now

### In the Web Interface

1. **Add Data**: Click any cell, type, press Enter
2. **Use Formulas**: Type `=SUM(A1:A10)` in a cell
3. **Format Cells**: Select cell, use toolbar buttons
4. **Create Charts**: Use Python SDK or API
5. **Import Data**: Click Import button, select CSV/Excel file
6. **Share**: Click Share button, enter email

### With Python SDK

```python
from spreadsheet_sdk import SpreadsheetClient

# Connect
client = SpreadsheetClient("http://localhost:8000")
client.login("your-email@example.com", "password123")

# Create and populate
spreadsheet = client.create_spreadsheet("My Data")
sheet_id = spreadsheet.sheets[0].id

client.update_cell(sheet_id, 1, 1, value="Sales")
client.update_cell(sheet_id, 2, 1, value="100")
client.update_cell(sheet_id, 3, 1, value="200")
client.update_cell(sheet_id, 4, 1, formula="=SUM(A2:A3)")

# Get result
cells = client.get_sheet_cells(sheet_id)
print(f"Total: {cells[-1].computed_value}")  # Should print: Total: 300.0
```

## Troubleshooting

### Services Won't Start

```bash
# Check Docker is running
docker ps

# View logs
docker-compose logs

# Restart services
docker-compose down
docker-compose up -d
```

### Can't Access Frontend

```bash
# Check if services are running
docker-compose ps

# All should show "Up"
# If not, check logs:
docker-compose logs frontend
docker-compose logs backend
```

### API Returns Errors

```bash
# Check backend logs
docker-compose logs backend

# Check database is running
docker-compose logs postgres
```

## Stop the Application

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (WARNING: deletes all data)
docker-compose down -v
```

## Next Steps

1. **Explore Features**: Try all the toolbar buttons
2. **Test Formulas**: See `TESTING.md` for formula examples
3. **Read Docs**: Check `README.md` for complete feature list
4. **Run Tests**: Execute `./tests/run_all_tests.sh`
5. **Build Something**: Use the SDK to automate tasks!

## Access Points

- **Frontend**: http://localhost
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs (Interactive Swagger UI)

## Example Use Cases

### 1. Budget Tracker

```python
client = SpreadsheetClient()
client.login("email", "password")

ss = client.create_spreadsheet("Monthly Budget")
sheet_id = ss.sheets[0].id

# Add headers
headers = ["Category", "Budgeted", "Actual", "Difference"]
for i, header in enumerate(headers, 1):
    client.update_cell(sheet_id, 1, i, value=header, format={
        "bold": True, "backgroundColor": "#4CAF50", "color": "#FFFFFF"
    })

# Add data
categories = [
    ("Rent", 1500, 1500),
    ("Food", 500, 450),
    ("Transport", 200, 180),
]

for row, (cat, budget, actual) in enumerate(categories, 2):
    client.update_cell(sheet_id, row, 1, value=cat)
    client.update_cell(sheet_id, row, 2, value=str(budget))
    client.update_cell(sheet_id, row, 3, value=str(actual))
    client.update_cell(sheet_id, row, 4, formula=f"=B{row}-C{row}")
```

### 2. Sales Dashboard

```python
# Import sales data
client.import_data(sheet_id, "sales_data.csv")

# Add summary statistics
last_row = 100  # adjust based on your data
client.update_cell(sheet_id, last_row + 2, 1, value="Total Sales")
client.update_cell(sheet_id, last_row + 2, 2, formula=f"=SUM(B2:B{last_row})")

client.update_cell(sheet_id, last_row + 3, 1, value="Average")
client.update_cell(sheet_id, last_row + 3, 2, formula=f"=AVERAGE(B2:B{last_row})")

# Create chart
chart = client.create_chart(
    sheet_id=sheet_id,
    chart_type="line",
    title="Sales Trend",
    data_range={"start_row": 1, "start_column": 1, "end_row": last_row, "end_column": 2}
)
```

## 🎉 You're Ready!

Your Google Sheets clone is now running and ready to use. Explore all the features and build amazing spreadsheet-powered applications!

For detailed information:
- **Full Documentation**: `README.md`
- **Setup Guide**: `SETUP_GUIDE.md`
- **Testing Guide**: `TESTING.md`
- **SDK Documentation**: `python-sdk/README.md`

