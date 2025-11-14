"""
Comprehensive Python SDK tests
"""

import sys
import os
import time

# Add SDK to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'python-sdk'))

from spreadsheet_sdk import SpreadsheetClient


class TestPythonSDK:
    """Test suite for Python SDK"""
    
    def __init__(self):
        self.client = SpreadsheetClient("http://localhost:8000")
        self.spreadsheet = None
        self.sheet_id = None
        
    def test_all(self):
        """Run all SDK tests"""
        print("\n" + "="*80)
        print("COMPREHENSIVE PYTHON SDK TESTS")
        print("="*80)
        
        try:
            # 1. Authentication
            self.test_registration_and_login()
            
            # 2. Spreadsheet Operations
            self.test_spreadsheet_operations()
            
            # 3. Sheet Operations
            self.test_sheet_operations()
            
            # 4. Cell Operations
            self.test_cell_operations()
            
            # 5. Formulas
            self.test_formulas()
            
            # 6. Formatting
            self.test_cell_formatting()
            
            # 7. Batch Operations
            self.test_batch_operations()
            
            # 8. Advanced Features
            self.test_advanced_features()
            
            # 9. Export
            self.test_export()
            
            print("\n" + "="*80)
            print("✅ ALL SDK TESTS PASSED!")
            print("="*80)
            
        except Exception as e:
            print(f"\n❌ SDK TEST FAILED: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
    
    def test_registration_and_login(self):
        """Test 1: Authentication"""
        print("\n[TEST 1] Authentication")
        
        # Register
        timestamp = int(time.time())
        email = f"sdk_test_{timestamp}@example.com"
        username = f"sdkuser_{timestamp}"
        password = "testpass123"
        
        try:
            user = self.client.register(email, username, password)
            print(f"  ✓ Registration successful: {user.username}")
        except Exception as e:
            print(f"  ⚠ Registration may already exist: {e}")
        
        # Login
        token = self.client.login(email, password)
        assert token is not None
        assert len(token) > 0
        print(f"  ✓ Login successful, token length: {len(token)}")
        
        # Get current user
        user = self.client.get_current_user()
        assert user.email == email
        print(f"  ✓ Current user retrieved: {user.username}")
        
        self.test_email = email
        self.test_password = password
    
    def test_spreadsheet_operations(self):
        """Test 2: Spreadsheet operations"""
        print("\n[TEST 2] Spreadsheet Operations")
        
        # Create
        self.spreadsheet = self.client.create_spreadsheet("SDK Test Spreadsheet")
        assert self.spreadsheet is not None
        assert self.spreadsheet.title == "SDK Test Spreadsheet"
        assert len(self.spreadsheet.sheets) > 0
        print(f"  ✓ Created spreadsheet: ID {self.spreadsheet.id}")
        
        self.sheet_id = self.spreadsheet.sheets[0].id
        
        # List
        spreadsheets = self.client.list_spreadsheets()
        assert len(spreadsheets) > 0
        print(f"  ✓ Listed {len(spreadsheets)} spreadsheet(s)")
        
        # Get
        ss = self.client.get_spreadsheet(self.spreadsheet.id)
        assert ss.id == self.spreadsheet.id
        print(f"  ✓ Retrieved spreadsheet: {ss.title}")
        
        # Update
        updated = self.client.update_spreadsheet(self.spreadsheet.id, "Updated Title")
        assert updated.title == "Updated Title"
        print(f"  ✓ Updated spreadsheet title")
    
    def test_sheet_operations(self):
        """Test 3: Sheet operations"""
        print("\n[TEST 3] Sheet Operations")
        
        # Create sheet
        sheet2 = self.client.create_sheet(self.spreadsheet.id, "Second Sheet")
        assert sheet2.title == "Second Sheet"
        print(f"  ✓ Created sheet: ID {sheet2.id}")
        
        # Get sheet
        sheet = self.client.get_sheet(self.sheet_id)
        assert sheet.id == self.sheet_id
        print(f"  ✓ Retrieved sheet: {sheet.title}")
        
        # Update sheet
        updated_sheet = self.client.update_sheet(sheet2.id, title="Renamed Sheet")
        assert updated_sheet.title == "Renamed Sheet"
        print(f"  ✓ Updated sheet title")
        
        self.sheet2_id = sheet2.id
    
    def test_cell_operations(self):
        """Test 4: Cell operations"""
        print("\n[TEST 4] Cell Operations")
        
        # Update cell with value
        cell = self.client.update_cell(self.sheet_id, 1, 1, value="Test Value")
        assert cell.value == "Test Value"
        print(f"  ✓ Updated cell A1 with value")
        
        # Update cell with formula
        self.client.update_cell(self.sheet_id, 2, 1, value="10")
        self.client.update_cell(self.sheet_id, 2, 2, value="20")
        cell = self.client.update_cell(self.sheet_id, 2, 3, formula="=SUM(A2:B2)")
        assert cell.formula == "=SUM(A2:B2)"
        assert cell.computed_value == "30.0"
        print(f"  ✓ Updated cell C2 with formula, result: {cell.computed_value}")
        
        # Get all cells
        cells = self.client.get_sheet_cells(self.sheet_id)
        assert len(cells) > 0
        print(f"  ✓ Retrieved {len(cells)} cells")
    
    def test_formulas(self):
        """Test 5: Formula evaluation"""
        print("\n[TEST 5] Formula Evaluation")
        
        # Setup data
        for i in range(1, 6):
            self.client.update_cell(self.sheet_id, 5, i, value=str(i * 10))
        
        # Test various formulas
        formulas = [
            ("=SUM(A5:E5)", "150.0", "SUM"),
            ("=AVERAGE(A5:E5)", "30.0", "AVERAGE"),
            ("=MIN(A5:E5)", "10.0", "MIN"),
            ("=MAX(A5:E5)", "50.0", "MAX"),
            ("=COUNT(A5:E5)", "5", "COUNT"),
        ]
        
        for formula, expected, name in formulas:
            cell = self.client.update_cell(self.sheet_id, 6, 1, formula=formula)
            assert cell.computed_value == expected, f"{name} failed"
            print(f"  ✓ {name} formula: {formula} = {cell.computed_value}")
    
    def test_cell_formatting(self):
        """Test 6: Cell formatting"""
        print("\n[TEST 6] Cell Formatting")
        
        format_data = {
            "bold": True,
            "italic": True,
            "fontSize": 16,
            "color": "#FF0000",
            "backgroundColor": "#FFFF00",
            "horizontalAlignment": "center"
        }
        
        cell = self.client.update_cell(
            self.sheet_id, 1, 1,
            format=format_data
        )
        
        assert cell.format["bold"] == True
        assert cell.format["color"] == "#FF0000"
        print(f"  ✓ Cell formatting applied successfully")
    
    def test_batch_operations(self):
        """Test 7: Batch operations"""
        print("\n[TEST 7] Batch Operations")
        
        cells_data = [
            {"row": 10, "column": 1, "value": "Product A"},
            {"row": 10, "column": 2, "value": "100"},
            {"row": 11, "column": 1, "value": "Product B"},
            {"row": 11, "column": 2, "value": "200"},
            {"row": 12, "column": 1, "value": "Total"},
            {"row": 12, "column": 2, "formula": "=SUM(B10:B11)"},
        ]
        
        updated_cells = self.client.batch_update_cells(self.sheet_id, cells_data)
        assert len(updated_cells) == 6
        
        # Check the total cell
        total_cell = [c for c in updated_cells if c.row == 12 and c.column == 2][0]
        assert total_cell.computed_value == "300.0"
        print(f"  ✓ Batch update successful, total: {total_cell.computed_value}")
    
    def test_advanced_features(self):
        """Test 8: Advanced features"""
        print("\n[TEST 8] Advanced Features")
        
        # Named Range
        named_range = self.client.create_named_range(
            spreadsheet_id=self.spreadsheet.id,
            name="SalesData",
            sheet_id=self.sheet_id,
            start_row=10,
            start_column=1,
            end_row=11,
            end_column=2
        )
        assert named_range.name == "SalesData"
        print(f"  ✓ Named range created: {named_range.name}")
        
        # Chart
        chart = self.client.create_chart(
            sheet_id=self.sheet_id,
            chart_type="bar",
            title="Sales Chart",
            data_range={
                "start_row": 10,
                "start_column": 1,
                "end_row": 11,
                "end_column": 2
            }
        )
        assert chart.title == "Sales Chart"
        print(f"  ✓ Chart created: {chart.title}")
        
        # Conditional Format
        cond_format = self.client.create_conditional_format(
            sheet_id=self.sheet_id,
            start_row=10,
            start_column=2,
            end_row=11,
            end_column=2,
            rule_type="cellIs",
            rule_config={
                "operator": "greaterThan",
                "value": 100,
                "format": {"backgroundColor": "#00FF00"}
            }
        )
        assert cond_format.rule_type == "cellIs"
        print(f"  ✓ Conditional format created")
        
        # Row/Column Properties
        row_prop = self.client.update_row_property(self.sheet_id, 1, height=40)
        assert row_prop["height"] == 40
        print(f"  ✓ Row height updated")
        
        col_prop = self.client.update_column_property(self.sheet_id, 1, width=150)
        assert col_prop["width"] == 150
        print(f"  ✓ Column width updated")
    
    def test_export(self):
        """Test 9: Export functionality"""
        print("\n[TEST 9] Export")
        
        # Export as CSV
        csv_data = self.client.export_data(self.sheet_id, "csv")
        assert len(csv_data) > 0
        print(f"  ✓ CSV export: {len(csv_data)} bytes")
        
        # Export as Excel
        xlsx_data = self.client.export_data(self.sheet_id, "xlsx")
        assert len(xlsx_data) > 0
        print(f"  ✓ Excel export: {len(xlsx_data)} bytes")


def main():
    """Run all SDK tests"""
    print("\n" + "="*80)
    print("STARTING PYTHON SDK TESTS")
    print("="*80)
    print("\nNOTE: Ensure the backend is running at http://localhost:8000")
    print("Start it with: docker-compose up -d")
    print("\nWaiting 3 seconds before starting tests...")
    time.sleep(3)
    
    tester = TestPythonSDK()
    tester.test_all()


if __name__ == "__main__":
    main()

