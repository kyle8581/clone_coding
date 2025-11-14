# Google Sheets Clone - Full-Featured Spreadsheet Application

A comprehensive, production-ready spreadsheet application clone of Google Sheets with real-time collaboration, extensive formula support, and a Python SDK for programmatic access.

## 🌟 Features

### Core Spreadsheet Functionality
- ✅ **Spreadsheet Management**: Create, read, update, delete spreadsheets
- ✅ **Multiple Sheets**: Support for multiple sheets/tabs per spreadsheet
- ✅ **Cell Operations**: Full CRUD operations on cells with various data types
- ✅ **Formula Engine**: Comprehensive formula support including:
  - Mathematical: SUM, AVERAGE, COUNT, MIN, MAX, ROUND, ABS, SQRT, POWER, MOD
  - Logical: IF, AND, OR, NOT
  - Lookup: VLOOKUP, HLOOKUP, INDEX, MATCH
  - Text: CONCATENATE, LEFT, RIGHT, MID, LEN, UPPER, LOWER, TRIM
  - Statistical: MEDIAN, MODE, STDEV, VAR
  - Conditional: SUMIF, COUNTIF, AVERAGEIF
  - Date: TODAY, NOW, YEAR, MONTH, DAY

### Formatting & Styling
- ✅ **Cell Formatting**: Bold, italic, underline, strikethrough
- ✅ **Colors**: Text color and background color
- ✅ **Alignment**: Horizontal and vertical alignment
- ✅ **Borders**: Custom cell borders
- ✅ **Font**: Font family and size customization
- ✅ **Number Formats**: Currency, percentage, decimal places

### Advanced Features
- ✅ **Row/Column Operations**: Resize, hide/show rows and columns
- ✅ **Named Ranges**: Create and manage named cell ranges
- ✅ **Conditional Formatting**: Apply conditional formatting rules
- ✅ **Charts**: Create and customize charts (line, bar, pie, scatter)
- ✅ **Sorting**: Sort data by columns
- ✅ **Import/Export**: CSV and Excel format support
- ✅ **Copy/Paste**: Full clipboard support
- ✅ **Undo/Redo**: Complete history management
- ✅ **Keyboard Shortcuts**: Navigation and editing shortcuts

### Collaboration
- ✅ **Real-time Collaboration**: WebSocket-based live updates
- ✅ **Permissions**: Owner, editor, viewer roles
- ✅ **Sharing**: Share spreadsheets with other users
- ✅ **Multi-user**: See active users in real-time

### Authentication & Security
- ✅ **User Authentication**: JWT-based authentication
- ✅ **Access Control**: Role-based permissions
- ✅ **Secure API**: Protected endpoints

## 🏗️ Architecture

### Backend (FastAPI)
- Python 3.11+ with FastAPI framework
- PostgreSQL database for data persistence
- Redis for caching and session management
- WebSocket support for real-time features
- Comprehensive REST API

### Frontend (React + TypeScript)
- React 18 with TypeScript
- Vite for build tooling
- TailwindCSS for styling
- React Query for data fetching
- Zustand for state management
- Custom spreadsheet grid component

### Python SDK
- Full-featured SDK for programmatic access
- Type hints and comprehensive documentation
- Supports all API functionalities

## 🚀 Getting Started

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### Quick Start with Docker

1. Clone the repository:
```bash
git clone <repository-url>
cd google_spreadsheet
```

2. Start all services:
```bash
docker-compose up -d
```

3. Access the application:
- Frontend: http://localhost (port 80)
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Manual Setup

#### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Start PostgreSQL and Redis:
```bash
docker-compose up -d postgres redis
```

5. Run the backend:
```bash
uvicorn app.main:app --reload
```

#### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

4. Access the frontend at http://localhost:3000

## 📚 Python SDK Usage

### Installation

```bash
cd python-sdk
pip install -e .
```

### Examples

#### Basic Usage

```python
from spreadsheet_sdk import SpreadsheetClient

# Initialize client
client = SpreadsheetClient("http://localhost:8000")

# Register and login
client.register("user@example.com", "username", "password")
client.login("user@example.com", "password")

# Create a spreadsheet
spreadsheet = client.create_spreadsheet("My Spreadsheet")
sheet_id = spreadsheet.sheets[0].id

# Update cells
client.update_cell(sheet_id, 1, 1, value="Hello")
client.update_cell(sheet_id, 1, 2, value="World")
client.update_cell(sheet_id, 2, 1, value="10")
client.update_cell(sheet_id, 2, 2, value="20")

# Use formulas
client.update_cell(sheet_id, 3, 1, formula="=SUM(A2:B2)")

# Get all cells
cells = client.get_sheet_cells(sheet_id)
for cell in cells:
    print(f"Cell ({cell.row}, {cell.column}): {cell.computed_value}")
```

#### Advanced Features

```python
# Cell formatting
format_data = {
    "bold": True,
    "fontSize": 14,
    "color": "#FF0000",
    "backgroundColor": "#FFFF00",
    "horizontalAlignment": "center"
}
client.update_cell(sheet_id, 1, 1, format=format_data)

# Batch update cells
cells_to_update = [
    {"row": 1, "column": 1, "value": "A1"},
    {"row": 1, "column": 2, "value": "A2"},
    {"row": 2, "column": 1, "value": "B1"},
    {"row": 2, "column": 2, "value": "B2"},
]
client.batch_update_cells(sheet_id, cells_to_update)

# Create a chart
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

# Sort data
client.sort_range(
    sheet_id=sheet_id,
    start_row=1,
    start_column=1,
    end_row=10,
    end_column=5,
    sort_column=2,
    ascending=True
)

# Import/Export
client.import_data(sheet_id, "data.csv")
client.export_data(sheet_id, "csv", "export.csv")

# Share spreadsheet
client.add_permission(
    spreadsheet_id=spreadsheet.id,
    user_email="colleague@example.com",
    permission_level="editor"
)

# Create named range
named_range = client.create_named_range(
    spreadsheet_id=spreadsheet.id,
    name="SalesData",
    sheet_id=sheet_id,
    start_row=1,
    start_column=1,
    end_row=10,
    end_column=5
)
```

## 🎨 UI Features

### Keyboard Shortcuts
- **Arrow Keys**: Navigate between cells
- **Enter**: Edit cell / Move to next row
- **Escape**: Cancel editing
- **Delete/Backspace**: Clear cell
- **Ctrl/Cmd + C**: Copy
- **Ctrl/Cmd + V**: Paste
- **Ctrl/Cmd + Z**: Undo
- **Ctrl/Cmd + Y**: Redo
- **Ctrl/Cmd + B**: Bold
- **Ctrl/Cmd + I**: Italic
- **Ctrl/Cmd + U**: Underline

### Mouse Operations
- **Single Click**: Select cell
- **Double Click**: Edit cell
- **Shift + Click**: Range selection
- **Right Click**: Context menu
- **Drag Column/Row Border**: Resize

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Get current user

### Spreadsheets
- `GET /api/spreadsheets/` - List all spreadsheets
- `POST /api/spreadsheets/` - Create spreadsheet
- `GET /api/spreadsheets/{id}` - Get spreadsheet
- `PUT /api/spreadsheets/{id}` - Update spreadsheet
- `DELETE /api/spreadsheets/{id}` - Delete spreadsheet

### Sheets
- `POST /api/sheets/spreadsheet/{id}` - Create sheet
- `GET /api/sheets/{id}` - Get sheet
- `PUT /api/sheets/{id}` - Update sheet
- `DELETE /api/sheets/{id}` - Delete sheet

### Cells
- `GET /api/cells/sheet/{id}` - Get all cells
- `PUT /api/cells/sheet/{sheet_id}/cell/{row}/{column}` - Update cell
- `POST /api/cells/sheet/{id}/batch` - Batch update cells
- `POST /api/cells/sheet/{id}/recalculate` - Recalculate formulas

### Operations
- `POST /api/operations/import/sheet/{id}` - Import data
- `POST /api/operations/export/sheet/{id}` - Export data
- `POST /api/operations/sort/sheet/{id}` - Sort data
- `POST /api/operations/charts` - Create chart
- `POST /api/operations/conditional-formats` - Create conditional format
- `POST /api/operations/named-ranges` - Create named range

### WebSocket
- `WS /ws/{spreadsheet_id}?token={token}` - Real-time collaboration

## 📊 Database Schema

- **users**: User accounts
- **spreadsheets**: Spreadsheet metadata
- **sheets**: Individual sheets within spreadsheets
- **cells**: Cell data and formatting
- **spreadsheet_permissions**: Sharing permissions
- **row_properties**: Row-specific properties (height, hidden)
- **column_properties**: Column-specific properties (width, hidden)
- **charts**: Chart definitions
- **conditional_formats**: Conditional formatting rules
- **named_ranges**: Named cell ranges

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 📦 Deployment

### Production Deployment with Docker

1. Update environment variables in docker-compose.yml
2. Build and start services:
```bash
docker-compose -f docker-compose.yml up -d --build
```

### Kubernetes Deployment

Kubernetes manifests can be created for scalable deployment with:
- Separate pods for backend, frontend, PostgreSQL, Redis
- Horizontal pod autoscaling
- Load balancing
- Persistent volumes for database

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

MIT License

## 🙏 Acknowledgments

Inspired by Google Sheets and other modern spreadsheet applications.

## 📞 Support

For issues and questions, please open an issue on GitHub.

