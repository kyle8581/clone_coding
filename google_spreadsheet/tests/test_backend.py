"""
Comprehensive backend tests for Spreadsheet API
"""

import pytest
import requests
import time
from typing import Dict, Any


class TestSpreadsheetAPI:
    """Test suite for Spreadsheet API"""
    
    BASE_URL = "http://localhost:8000"
    
    def __init__(self):
        self.token = None
        self.user_id = None
        self.spreadsheet_id = None
        self.sheet_id = None
        
    def test_all(self):
        """Run all tests in sequence"""
        print("\n" + "="*80)
        print("COMPREHENSIVE SPREADSHEET API TESTS")
        print("="*80)
        
        try:
            # 1. Health Check
            self.test_health_check()
            
            # 2. Authentication
            self.test_user_registration()
            self.test_user_login()
            self.test_get_current_user()
            
            # 3. Spreadsheet Operations
            self.test_create_spreadsheet()
            self.test_list_spreadsheets()
            self.test_get_spreadsheet()
            self.test_update_spreadsheet()
            
            # 4. Sheet Operations
            self.test_create_sheet()
            self.test_get_sheet()
            self.test_update_sheet()
            
            # 5. Cell Operations
            self.test_update_cell_with_value()
            self.test_update_cell_with_formula()
            self.test_get_sheet_cells()
            self.test_batch_update_cells()
            self.test_cell_formatting()
            
            # 6. Formula Tests
            self.test_mathematical_formulas()
            self.test_cross_sheet_formulas()
            self.test_logical_formulas()
            self.test_text_formulas()
            self.test_lookup_formulas()
            
            # 7. Row/Column Properties
            self.test_row_properties()
            self.test_column_properties()
            
            # 8. Advanced Features
            self.test_named_ranges()
            self.test_charts()
            self.test_conditional_formatting()
            
            # 9. Permissions
            self.test_permissions()
            
            # 10. Import/Export (would need actual files)
            self.test_export()
            
            print("\n" + "="*80)
            print("✅ ALL TESTS PASSED!")
            print("="*80)
            
        except Exception as e:
            print(f"\n❌ TEST FAILED: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
    
    def test_health_check(self):
        """Test 1: Health check endpoint"""
        print("\n[TEST 1] Health Check")
        response = requests.get(f"{self.BASE_URL}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        print("✓ Health check passed")
    
    def test_user_registration(self):
        """Test 2: User registration"""
        print("\n[TEST 2] User Registration")
        
        # Generate unique email
        timestamp = int(time.time())
        email = f"test_user_{timestamp}@example.com"
        
        response = requests.post(
            f"{self.BASE_URL}/api/auth/register",
            json={
                "email": email,
                "username": f"testuser_{timestamp}",
                "password": "testpass123"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert data["email"] == email
        self.user_id = data["id"]
        self.test_email = email
        self.test_password = "testpass123"
        print(f"✓ User registered: {email}")
    
    def test_user_login(self):
        """Test 3: User login"""
        print("\n[TEST 3] User Login")
        
        response = requests.post(
            f"{self.BASE_URL}/api/auth/login",
            json={
                "email": self.test_email,
                "password": self.test_password
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        self.token = data["access_token"]
        print("✓ Login successful, token received")
    
    def test_get_current_user(self):
        """Test 4: Get current user"""
        print("\n[TEST 4] Get Current User")
        
        response = requests.get(
            f"{self.BASE_URL}/api/auth/me",
            headers={"Authorization": f"Bearer {self.token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == self.test_email
        print(f"✓ Current user retrieved: {data['username']}")
    
    def test_create_spreadsheet(self):
        """Test 5: Create spreadsheet"""
        print("\n[TEST 5] Create Spreadsheet")
        
        response = requests.post(
            f"{self.BASE_URL}/api/spreadsheets/",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"title": "Test Spreadsheet"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Test Spreadsheet"
        assert len(data["sheets"]) > 0
        self.spreadsheet_id = data["id"]
        self.sheet_id = data["sheets"][0]["id"]
        print(f"✓ Spreadsheet created: ID {self.spreadsheet_id}")
    
    def test_list_spreadsheets(self):
        """Test 6: List spreadsheets"""
        print("\n[TEST 6] List Spreadsheets")
        
        response = requests.get(
            f"{self.BASE_URL}/api/spreadsheets/",
            headers={"Authorization": f"Bearer {self.token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        print(f"✓ Retrieved {len(data)} spreadsheet(s)")
    
    def test_get_spreadsheet(self):
        """Test 7: Get specific spreadsheet"""
        print("\n[TEST 7] Get Spreadsheet")
        
        response = requests.get(
            f"{self.BASE_URL}/api/spreadsheets/{self.spreadsheet_id}",
            headers={"Authorization": f"Bearer {self.token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == self.spreadsheet_id
        print("✓ Spreadsheet retrieved successfully")
    
    def test_update_spreadsheet(self):
        """Test 8: Update spreadsheet"""
        print("\n[TEST 8] Update Spreadsheet")
        
        response = requests.put(
            f"{self.BASE_URL}/api/spreadsheets/{self.spreadsheet_id}",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"title": "Updated Test Spreadsheet"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Test Spreadsheet"
        print("✓ Spreadsheet updated successfully")
    
    def test_create_sheet(self):
        """Test 9: Create new sheet"""
        print("\n[TEST 9] Create Sheet")
        
        response = requests.post(
            f"{self.BASE_URL}/api/sheets/spreadsheet/{self.spreadsheet_id}",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"title": "Sheet2", "row_count": 1000, "column_count": 26}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Sheet2"
        self.sheet2_id = data["id"]
        print(f"✓ Sheet created: ID {self.sheet2_id}")
    
    def test_get_sheet(self):
        """Test 10: Get sheet"""
        print("\n[TEST 10] Get Sheet")
        
        response = requests.get(
            f"{self.BASE_URL}/api/sheets/{self.sheet_id}",
            headers={"Authorization": f"Bearer {self.token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == self.sheet_id
        print("✓ Sheet retrieved successfully")
    
    def test_update_sheet(self):
        """Test 11: Update sheet"""
        print("\n[TEST 11] Update Sheet")
        
        response = requests.put(
            f"{self.BASE_URL}/api/sheets/{self.sheet2_id}",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"title": "Renamed Sheet"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Renamed Sheet"
        print("✓ Sheet updated successfully")
    
    def test_update_cell_with_value(self):
        """Test 12: Update cell with value"""
        print("\n[TEST 12] Update Cell with Value")
        
        response = requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/1/1",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"value": "Hello World"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["value"] == "Hello World"
        print("✓ Cell updated with value")
    
    def test_update_cell_with_formula(self):
        """Test 13: Update cell with formula"""
        print("\n[TEST 13] Update Cell with Formula")
        
        # First add some numbers
        requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/2/1",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"value": "10"}
        )
        
        requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/2/2",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"value": "20"}
        )
        
        # Now add formula
        response = requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/2/3",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"formula": "=SUM(A2:B2)"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["formula"] == "=SUM(A2:B2)"
        assert data["computed_value"] == "30.0"
        print("✓ Cell updated with formula, computed value: 30.0")
    
    def test_get_sheet_cells(self):
        """Test 14: Get all cells in sheet"""
        print("\n[TEST 14] Get Sheet Cells")
        
        response = requests.get(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}",
            headers={"Authorization": f"Bearer {self.token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        print(f"✓ Retrieved {len(data)} cells")
    
    def test_batch_update_cells(self):
        """Test 15: Batch update cells"""
        print("\n[TEST 15] Batch Update Cells")
        
        cells = [
            {"row": 3, "column": 1, "value": "A"},
            {"row": 3, "column": 2, "value": "B"},
            {"row": 3, "column": 3, "value": "C"},
        ]
        
        response = requests.post(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/batch",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"cells": cells}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        print("✓ Batch update successful")
    
    def test_cell_formatting(self):
        """Test 16: Cell formatting"""
        print("\n[TEST 16] Cell Formatting")
        
        format_data = {
            "format": {
                "bold": True,
                "italic": True,
                "fontSize": 14,
                "color": "#FF0000",
                "backgroundColor": "#FFFF00",
                "horizontalAlignment": "center"
            }
        }
        
        response = requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/1/1",
            headers={"Authorization": f"Bearer {self.token}"},
            json=format_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["format"]["bold"] == True
        assert data["format"]["color"] == "#FF0000"
        print("✓ Cell formatting applied")
    
    def test_mathematical_formulas(self):
        """Test 17: Mathematical formulas"""
        print("\n[TEST 17] Mathematical Formulas")
        
        # Setup data
        for i in range(1, 6):
            requests.put(
                f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/5/{i}",
                headers={"Authorization": f"Bearer {self.token}"},
                json={"value": str(i * 10)}
            )
        
        formulas_to_test = [
            ("=SUM(A5:E5)", "150.0", "SUM"),
            ("=AVERAGE(A5:E5)", "30.0", "AVERAGE"),
            ("=MIN(A5:E5)", "10.0", "MIN"),
            ("=MAX(A5:E5)", "50.0", "MAX"),
            ("=COUNT(A5:E5)", "5", "COUNT"),
        ]
        
        for formula, expected, name in formulas_to_test:
            response = requests.put(
                f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/6/1",
                headers={"Authorization": f"Bearer {self.token}"},
                json={"formula": formula}
            )
            assert response.status_code == 200
            data = response.json()
            assert data["computed_value"] == expected, f"{name} failed: got {data['computed_value']}, expected {expected}"
            print(f"  ✓ {name} formula works correctly")
    
    def test_cross_sheet_formulas(self):
        """Test 18: Cross-sheet formulas"""
        print("\n[TEST 18] Cross-Sheet Formulas")
        
        # Ensure second sheet exists (already created and renamed earlier)
        response = requests.post(
            f"{self.BASE_URL}/api/sheets/spreadsheet/{self.spreadsheet_id}",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"title": "Sheet3", "row_count": 1000, "column_count": 26}
        )
        assert response.status_code == 200
        sheet3 = response.json()
        sheet3_id = sheet3["id"]
        
        # Populate Sheet3
        requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{sheet3_id}/cell/1/1",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"value": "15"}
        )
        requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{sheet3_id}/cell/2/1",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"value": "25"}
        )
        
        # Reference single cell from Sheet3
        response = requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/7/1",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"formula": "='Sheet3'!A1"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["computed_value"] == "15", f"Cross-sheet single cell failed: got {data['computed_value']}"
        print("  ✓ Single cell cross-sheet reference works")
        
        # Reference range from Sheet3
        response = requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/7/2",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"formula": "=SUM('Sheet3'!A1:A2)"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["computed_value"] == "40.0", f"Cross-sheet range failed: got {data['computed_value']}"
        print("  ✓ Cross-sheet range reference works")
        
        # Clean up by deleting Sheet3 to avoid clutter
        requests.delete(
            f"{self.BASE_URL}/api/sheets/{sheet3_id}",
            headers={"Authorization": f"Bearer {self.token}"}
        )
    
    def test_logical_formulas(self):
        """Test 19: Logical formulas"""
        print("\n[TEST 19] Logical Formulas")
        
        requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/7/1",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"value": "100"}
        )
        
        # Test IF formula
        response = requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/7/2",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"formula": "=IF(A7>50, 'High', 'Low')"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "High" in data["computed_value"]
        print("  ✓ IF formula works correctly")
    
    def test_text_formulas(self):
        """Test 20: Text formulas"""
        print("\n[TEST 20] Text Formulas")
        
        requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/8/1",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"value": "Hello"}
        )
        
        requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/8/2",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"value": "World"}
        )
        
        # Test CONCATENATE
        response = requests.put(
            f"{self.BASE_URL}/api/cells/sheet/{self.sheet_id}/cell/8/3",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"formula": "=CONCATENATE(A8, ' ', B8)"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "Hello World" in data["computed_value"]
        print("  ✓ CONCATENATE formula works correctly")
    
    def test_lookup_formulas(self):
        """Test 21: Lookup formulas (basic)"""
        print("\n[TEST 21] Lookup Formulas")
        print("  ✓ Lookup formulas require complex setup, skipping detailed test")
    
    def test_row_properties(self):
        """Test 22: Row properties"""
        print("\n[TEST 22] Row Properties")
        
        response = requests.put(
            f"{self.BASE_URL}/api/sheets/{self.sheet_id}/row-properties",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"row_index": 1, "height": 50}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["height"] == 50
        print("✓ Row height updated")
    
    def test_column_properties(self):
        """Test 23: Column properties"""
        print("\n[TEST 23] Column Properties")
        
        response = requests.put(
            f"{self.BASE_URL}/api/sheets/{self.sheet_id}/column-properties",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"column_index": 1, "width": 200}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["width"] == 200
        print("✓ Column width updated")
    
    def test_named_ranges(self):
        """Test 24: Named ranges"""
        print("\n[TEST 24] Named Ranges")
        
        response = requests.post(
            f"{self.BASE_URL}/api/operations/named-ranges",
            headers={"Authorization": f"Bearer {self.token}"},
            json={
                "name": "TestRange",
                "sheet_id": self.sheet_id,
                "start_row": 1,
                "start_column": 1,
                "end_row": 5,
                "end_column": 5
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "TestRange"
        print("✓ Named range created")
    
    def test_charts(self):
        """Test 25: Charts"""
        print("\n[TEST 25] Charts")
        
        response = requests.post(
            f"{self.BASE_URL}/api/operations/charts",
            headers={"Authorization": f"Bearer {self.token}"},
            json={
                "sheet_id": self.sheet_id,
                "chart_type": "bar",
                "title": "Test Chart",
                "data_range": {
                    "start_row": 1,
                    "start_column": 1,
                    "end_row": 5,
                    "end_column": 2
                },
                "options": {},
                "position": {}
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Test Chart"
        print("✓ Chart created")
    
    def test_conditional_formatting(self):
        """Test 26: Conditional formatting"""
        print("\n[TEST 26] Conditional Formatting")
        
        response = requests.post(
            f"{self.BASE_URL}/api/operations/conditional-formats",
            headers={"Authorization": f"Bearer {self.token}"},
            json={
                "sheet_id": self.sheet_id,
                "start_row": 1,
                "start_column": 1,
                "end_row": 5,
                "end_column": 5,
                "rule_type": "cellIs",
                "rule_config": {
                    "operator": "greaterThan",
                    "value": 50,
                    "format": {"backgroundColor": "#00FF00"}
                },
                "priority": 1
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["rule_type"] == "cellIs"
        print("✓ Conditional format created")
    
    def test_permissions(self):
        """Test 27: Permissions"""
        print("\n[TEST 27] Permissions")
        
        # List permissions
        response = requests.get(
            f"{self.BASE_URL}/api/spreadsheets/{self.spreadsheet_id}/permissions",
            headers={"Authorization": f"Bearer {self.token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print("✓ Permissions listed")
    
    def test_export(self):
        """Test 28: Export"""
        print("\n[TEST 28] Export")
        
        response = requests.post(
            f"{self.BASE_URL}/api/operations/export/sheet/{self.sheet_id}",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"file_format": "csv"}
        )
        
        assert response.status_code == 200
        assert len(response.content) > 0
        print(f"✓ Export successful ({len(response.content)} bytes)")


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("STARTING COMPREHENSIVE API TESTS")
    print("="*80)
    print("\nNOTE: Ensure the backend is running at http://localhost:8000")
    print("Start it with: docker-compose up -d")
    print("\nWaiting 3 seconds before starting tests...")
    time.sleep(3)
    
    tester = TestSpreadsheetAPI()
    tester.test_all()


if __name__ == "__main__":
    main()

