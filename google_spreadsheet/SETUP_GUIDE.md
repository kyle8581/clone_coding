# Setup Guide - Google Sheets Clone

This guide will help you set up and run the complete Google Sheets clone application.

## Prerequisites

Before you begin, ensure you have the following installed:
- Docker and Docker Compose (recommended for quick setup)
- Python 3.11+ (for SDK and local backend development)
- Node.js 18+ (for local frontend development)
- PostgreSQL 15+ (if running without Docker)
- Redis 7+ (if running without Docker)

## Quick Start with Docker (Recommended)

This is the fastest way to get the entire application running.

### Step 1: Clone the Repository

```bash
cd /Users/hyungjoo/Documents/clone_coding/google_spreadsheet
```

### Step 2: Start All Services

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database (port 5432)
- Redis cache (port 6379)
- Backend API (port 8000)
- Frontend application (port 80)

### Step 3: Verify Services

Check that all services are running:

```bash
docker-compose ps
```

You should see all services with status "Up".

### Step 4: Access the Application

- **Frontend**: Open http://localhost in your browser
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs (Interactive Swagger UI)

### Step 5: Create Your First Account

1. Go to http://localhost
2. Click "Sign up"
3. Create an account with your email and password
4. You'll be automatically logged in

### Step 6: Create Your First Spreadsheet

1. Click "Create New Spreadsheet"
2. Enter a name or leave it as "Untitled Spreadsheet"
3. Start adding data!

## Manual Setup (Without Docker)

If you prefer to run services individually:

### Backend Setup

1. **Install Python Dependencies**

```bash
cd backend
pip install -r requirements.txt
```

2. **Start PostgreSQL**

```bash
# Using Docker
docker run -d \
  --name spreadsheet_postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=spreadsheet_db \
  -p 5432:5432 \
  postgres:15-alpine

# OR install PostgreSQL locally and create database
createdb spreadsheet_db
```

3. **Start Redis**

```bash
# Using Docker
docker run -d \
  --name spreadsheet_redis \
  -p 6379:6379 \
  redis:7-alpine

# OR install Redis locally
redis-server
```

4. **Configure Environment**

```bash
cp .env.example .env
# Edit .env with your settings
```

5. **Run Database Migrations**

```bash
# The app will create tables automatically on first run
```

6. **Start Backend Server**

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at http://localhost:8000

### Frontend Setup

1. **Install Node Dependencies**

```bash
cd frontend
npm install
```

2. **Configure Environment**

Create `.env` file:

```bash
VITE_API_URL=http://localhost:8000
```

3. **Start Development Server**

```bash
npm run dev
```

Frontend will be available at http://localhost:3000

## Python SDK Setup

### Installation

```bash
cd python-sdk
pip install -e .
```

### Test the SDK

```bash
python examples/basic_usage.py
```

## Testing the Application

### 1. Create a Spreadsheet via Web UI

1. Go to http://localhost
2. Login with your account
3. Click "Create New Spreadsheet"
4. Add some data in cells
5. Try formulas like `=SUM(A1:A10)`
6. Format cells (bold, colors, alignment)
7. Create multiple sheets

### 2. Use the Python SDK

Create a test script:

```python
from spreadsheet_sdk import SpreadsheetClient

# Initialize client
client = SpreadsheetClient("http://localhost:8000")

# Login
client.login("your-email@example.com", "your-password")

# Create spreadsheet
spreadsheet = client.create_spreadsheet("Test Spreadsheet")
sheet_id = spreadsheet.sheets[0].id

# Add data
client.update_cell(sheet_id, 1, 1, value="Hello")
client.update_cell(sheet_id, 1, 2, value="World")
client.update_cell(sheet_id, 2, 1, formula="=CONCATENATE(A1, ' ', B1)")

# Get cells
cells = client.get_sheet_cells(sheet_id)
for cell in cells:
    if cell.computed_value:
        print(f"Cell ({cell.row}, {cell.column}): {cell.computed_value}")
```

### 3. Test Real-time Collaboration

1. Open the same spreadsheet in two different browser windows
2. Login with the same or different accounts (if shared)
3. Edit cells in one window
4. See updates appear in the other window in real-time

## Features to Explore

### 1. Cell Formulas

Try these formulas in cells:
- `=SUM(A1:A10)` - Sum a range
- `=AVERAGE(A1:A10)` - Average
- `=IF(A1>10, "High", "Low")` - Conditional
- `=VLOOKUP(A1, B1:C10, 2, FALSE)` - Lookup
- `=TODAY()` - Current date
- `=CONCATENATE(A1, " ", B1)` - Join text

### 2. Cell Formatting

- Select cells and use toolbar buttons for bold, italic, underline
- Change text color and background color
- Adjust alignment (left, center, right)
- Change font size

### 3. Row and Column Operations

- Drag column/row borders to resize
- Right-click for context menu
- Hide/show rows and columns

### 4. Import/Export

- Click Import button to upload CSV or Excel files
- Click Export to download as CSV or Excel

### 5. Multiple Sheets

- Click the "+" button at the bottom to add new sheets
- Click on sheet tabs to switch between sheets
- Right-click sheet tabs for options

### 6. Sharing

- Click Share button
- Enter email of user to share with
- Select permission level (viewer, editor)

### 7. Charts

Using Python SDK:
```python
chart = client.create_chart(
    sheet_id=sheet_id,
    chart_type="bar",
    data_range={
        "start_row": 1,
        "start_column": 1,
        "end_row": 10,
        "end_column": 2
    },
    title="My Chart"
)
```

## Troubleshooting

### Backend Won't Start

1. Check if PostgreSQL is running:
   ```bash
   docker ps | grep postgres
   ```

2. Check if port 8000 is available:
   ```bash
   lsof -i :8000
   ```

3. Check backend logs:
   ```bash
   docker-compose logs backend
   ```

### Frontend Won't Connect to Backend

1. Verify backend is running: http://localhost:8000/health
2. Check CORS settings in backend/.env
3. Clear browser cache and reload

### Database Connection Errors

1. Verify PostgreSQL is running
2. Check DATABASE_URL in .env
3. Ensure database exists:
   ```bash
   docker exec -it spreadsheet_postgres psql -U postgres -c "\l"
   ```

### WebSocket Not Working

1. Check that backend is running
2. Verify WebSocket URL in frontend
3. Check browser console for errors

## Advanced Configuration

### Production Deployment

1. **Update Security Settings**

Edit `backend/.env`:
```bash
SECRET_KEY=your-very-secure-random-key-here
CORS_ORIGINS=https://yourdomain.com
```

2. **Use Production Database**

```bash
DATABASE_URL=postgresql://user:pass@prod-db-host:5432/spreadsheet_db
```

3. **Enable HTTPS**

Configure nginx or add a reverse proxy with SSL certificate.

4. **Scale Services**

Use docker-compose scale or Kubernetes for horizontal scaling.

### Environment Variables

#### Backend (.env)
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SECRET_KEY`: JWT signing key
- `ALGORITHM`: JWT algorithm (default: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration (default: 30)
- `CORS_ORIGINS`: Allowed origins (comma-separated)

#### Frontend (.env)
- `VITE_API_URL`: Backend API URL

## Performance Optimization

### Database

1. **Add Indexes**

```sql
CREATE INDEX idx_cells_sheet ON cells(sheet_id);
CREATE INDEX idx_cells_position ON cells(sheet_id, row, column);
```

2. **Connection Pooling**

Adjust `pool_size` in database.py

### Caching

1. **Enable Redis Caching**

Cache frequently accessed spreadsheets and cells.

2. **Frontend Caching**

Use React Query's caching strategies.

## Development Tips

### Backend Development

1. **Auto-reload**: Use `--reload` flag with uvicorn
2. **Debug Mode**: Set `DEBUG=True` in .env
3. **API Testing**: Use http://localhost:8000/docs for interactive API testing

### Frontend Development

1. **Hot Reload**: `npm run dev` enables hot module replacement
2. **Type Checking**: Run `npm run build` to check TypeScript errors
3. **Browser DevTools**: Use React DevTools extension

### SDK Development

1. **Editable Install**: `pip install -e .` for development
2. **Type Hints**: Use mypy for type checking
3. **Testing**: Create test scripts in examples/

## Next Steps

1. **Explore All Features**: Try all the features listed above
2. **Read API Documentation**: http://localhost:8000/docs
3. **Check Examples**: See python-sdk/examples/ for more examples
4. **Customize**: Modify the code to add your own features
5. **Deploy**: Follow production deployment guide

## Support

For issues and questions:
1. Check the logs: `docker-compose logs`
2. Review the API documentation
3. Check the examples in python-sdk/examples/
4. Read the main README.md

## Success Checklist

- [ ] All Docker containers running
- [ ] Backend accessible at http://localhost:8000
- [ ] Frontend accessible at http://localhost
- [ ] Can create an account
- [ ] Can create a spreadsheet
- [ ] Can add data to cells
- [ ] Formulas calculate correctly
- [ ] Cell formatting works
- [ ] Python SDK connects successfully
- [ ] Real-time updates work

Once all items are checked, you're ready to use the full application! 🎉

