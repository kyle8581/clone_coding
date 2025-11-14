"""
Main client for Spreadsheet SDK
"""

import requests
from typing import List, Optional, Dict, Any
from .models import (
    Spreadsheet,
    Sheet,
    Cell,
    CellFormat,
    User,
    Permission,
    Chart,
    ConditionalFormat,
    NamedRange,
)


class SpreadsheetClient:
    """
    Client for interacting with the Spreadsheet API
    
    Example:
        >>> client = SpreadsheetClient("http://localhost:8000")
        >>> client.login("user@example.com", "password")
        >>> spreadsheet = client.create_spreadsheet("My Spreadsheet")
        >>> cell = client.update_cell(spreadsheet.sheets[0].id, 1, 1, value="Hello")
    """

    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize the Spreadsheet client
        
        Args:
            base_url: Base URL of the API server
        """
        self.base_url = base_url.rstrip("/")
        self.token: Optional[str] = None
        self.session = requests.Session()

    def _get_headers(self) -> Dict[str, str]:
        """Get headers for API requests"""
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """Make an API request"""
        url = f"{self.base_url}{endpoint}"
        response = self.session.request(
            method=method,
            url=url,
            headers=self._get_headers(),
            json=data,
            params=params,
        )
        response.raise_for_status()
        
        if response.status_code == 204:
            return None
        
        return response.json()

    # Authentication Methods

    def register(self, email: str, username: str, password: str) -> User:
        """
        Register a new user
        
        Args:
            email: User's email address
            username: User's username
            password: User's password
            
        Returns:
            User object
        """
        data = {
            "email": email,
            "username": username,
            "password": password,
        }
        response = self._request("POST", "/api/auth/register", data=data)
        return User(**response)

    def login(self, email: str, password: str) -> str:
        """
        Login and get access token
        
        Args:
            email: User's email address
            password: User's password
            
        Returns:
            Access token
        """
        data = {"email": email, "password": password}
        response = self._request("POST", "/api/auth/login", data=data)
        self.token = response["access_token"]
        return self.token

    def get_current_user(self) -> User:
        """
        Get current user information
        
        Returns:
            User object
        """
        response = self._request("GET", "/api/auth/me")
        return User(**response)

    # Spreadsheet Methods

    def create_spreadsheet(self, title: str = "Untitled Spreadsheet") -> Spreadsheet:
        """
        Create a new spreadsheet
        
        Args:
            title: Spreadsheet title
            
        Returns:
            Spreadsheet object
        """
        data = {"title": title}
        response = self._request("POST", "/api/spreadsheets/", data=data)
        return Spreadsheet.from_dict(response)

    def list_spreadsheets(self) -> List[Spreadsheet]:
        """
        List all accessible spreadsheets
        
        Returns:
            List of Spreadsheet objects
        """
        response = self._request("GET", "/api/spreadsheets/")
        return [Spreadsheet.from_dict(s) for s in response]

    def get_spreadsheet(self, spreadsheet_id: int) -> Spreadsheet:
        """
        Get a specific spreadsheet
        
        Args:
            spreadsheet_id: ID of the spreadsheet
            
        Returns:
            Spreadsheet object
        """
        response = self._request("GET", f"/api/spreadsheets/{spreadsheet_id}")
        return Spreadsheet.from_dict(response)

    def update_spreadsheet(self, spreadsheet_id: int, title: str) -> Spreadsheet:
        """
        Update spreadsheet title
        
        Args:
            spreadsheet_id: ID of the spreadsheet
            title: New title
            
        Returns:
            Updated Spreadsheet object
        """
        data = {"title": title}
        response = self._request("PUT", f"/api/spreadsheets/{spreadsheet_id}", data=data)
        return Spreadsheet.from_dict(response)

    def delete_spreadsheet(self, spreadsheet_id: int) -> None:
        """
        Delete a spreadsheet
        
        Args:
            spreadsheet_id: ID of the spreadsheet
        """
        self._request("DELETE", f"/api/spreadsheets/{spreadsheet_id}")

    # Permission Methods

    def add_permission(
        self,
        spreadsheet_id: int,
        user_email: str,
        permission_level: str = "viewer"
    ) -> Permission:
        """
        Share spreadsheet with another user
        
        Args:
            spreadsheet_id: ID of the spreadsheet
            user_email: Email of the user to share with
            permission_level: Permission level (owner, editor, viewer)
            
        Returns:
            Permission object
        """
        data = {
            "user_email": user_email,
            "permission_level": permission_level,
        }
        response = self._request(
            "POST",
            f"/api/spreadsheets/{spreadsheet_id}/permissions",
            data=data,
        )
        return Permission.from_dict(response)

    def list_permissions(self, spreadsheet_id: int) -> List[Permission]:
        """
        List all permissions for a spreadsheet
        
        Args:
            spreadsheet_id: ID of the spreadsheet
            
        Returns:
            List of Permission objects
        """
        response = self._request(
            "GET",
            f"/api/spreadsheets/{spreadsheet_id}/permissions",
        )
        return [Permission.from_dict(p) for p in response]

    def remove_permission(self, spreadsheet_id: int, permission_id: int) -> None:
        """
        Remove a permission
        
        Args:
            spreadsheet_id: ID of the spreadsheet
            permission_id: ID of the permission
        """
        self._request(
            "DELETE",
            f"/api/spreadsheets/{spreadsheet_id}/permissions/{permission_id}",
        )

    # Sheet Methods

    def create_sheet(
        self,
        spreadsheet_id: int,
        title: str = "Sheet1",
        row_count: int = 1000,
        column_count: int = 26,
    ) -> Sheet:
        """
        Create a new sheet in a spreadsheet
        
        Args:
            spreadsheet_id: ID of the spreadsheet
            title: Sheet title
            row_count: Number of rows
            column_count: Number of columns
            
        Returns:
            Sheet object
        """
        data = {
            "title": title,
            "row_count": row_count,
            "column_count": column_count,
        }
        response = self._request(
            "POST",
            f"/api/sheets/spreadsheet/{spreadsheet_id}",
            data=data,
        )
        return Sheet.from_dict(response)

    def get_sheet(self, sheet_id: int) -> Sheet:
        """
        Get a specific sheet
        
        Args:
            sheet_id: ID of the sheet
            
        Returns:
            Sheet object
        """
        response = self._request("GET", f"/api/sheets/{sheet_id}")
        return Sheet.from_dict(response)

    def update_sheet(
        self,
        sheet_id: int,
        title: Optional[str] = None,
        hidden: Optional[bool] = None,
        position: Optional[int] = None,
    ) -> Sheet:
        """
        Update sheet properties
        
        Args:
            sheet_id: ID of the sheet
            title: New title
            hidden: Whether sheet is hidden
            position: Sheet position/order
            
        Returns:
            Updated Sheet object
        """
        data = {}
        if title is not None:
            data["title"] = title
        if hidden is not None:
            data["hidden"] = hidden
        if position is not None:
            data["position"] = position
        
        response = self._request("PUT", f"/api/sheets/{sheet_id}", data=data)
        return Sheet.from_dict(response)

    def delete_sheet(self, sheet_id: int) -> None:
        """
        Delete a sheet
        
        Args:
            sheet_id: ID of the sheet
        """
        self._request("DELETE", f"/api/sheets/{sheet_id}")

    # Cell Methods

    def get_sheet_cells(self, sheet_id: int) -> List[Cell]:
        """
        Get all cells in a sheet
        
        Args:
            sheet_id: ID of the sheet
            
        Returns:
            List of Cell objects
        """
        response = self._request("GET", f"/api/cells/sheet/{sheet_id}")
        return [Cell.from_dict(c) for c in response]

    def get_cell(self, cell_id: int) -> Cell:
        """
        Get a specific cell
        
        Args:
            cell_id: ID of the cell
            
        Returns:
            Cell object
        """
        response = self._request("GET", f"/api/cells/{cell_id}")
        return Cell.from_dict(response)

    def update_cell(
        self,
        sheet_id: int,
        row: int,
        column: int,
        value: Optional[str] = None,
        formula: Optional[str] = None,
        format: Optional[Dict[str, Any]] = None,
        note: Optional[str] = None,
    ) -> Cell:
        """
        Update a cell
        
        Args:
            sheet_id: ID of the sheet
            row: Row number (1-indexed)
            column: Column number (1-indexed)
            value: Cell value
            formula: Cell formula (e.g., "=SUM(A1:A10)")
            format: Cell formatting options
            note: Cell note/comment
            
        Returns:
            Updated Cell object
        """
        data = {}
        if value is not None:
            data["value"] = value
        if formula is not None:
            data["formula"] = formula
        if format is not None:
            data["format"] = format
        if note is not None:
            data["note"] = note
        
        response = self._request(
            "PUT",
            f"/api/cells/sheet/{sheet_id}/cell/{row}/{column}",
            data=data,
        )
        return Cell.from_dict(response)

    def batch_update_cells(
        self,
        sheet_id: int,
        cells: List[Dict[str, Any]],
    ) -> List[Cell]:
        """
        Batch update multiple cells
        
        Args:
            sheet_id: ID of the sheet
            cells: List of cell update data
            
        Returns:
            List of updated Cell objects
        """
        data = {"cells": cells}
        response = self._request(
            "POST",
            f"/api/cells/sheet/{sheet_id}/batch",
            data=data,
        )
        return [Cell.from_dict(c) for c in response]

    def delete_cell(self, cell_id: int) -> None:
        """
        Delete a cell
        
        Args:
            cell_id: ID of the cell
        """
        self._request("DELETE", f"/api/cells/{cell_id}")

    def recalculate_formulas(self, sheet_id: int) -> Dict[str, Any]:
        """
        Recalculate all formulas in a sheet
        
        Args:
            sheet_id: ID of the sheet
            
        Returns:
            Result message
        """
        return self._request("POST", f"/api/cells/sheet/{sheet_id}/recalculate")

    # Row/Column Methods

    def update_row_property(
        self,
        sheet_id: int,
        row_index: int,
        height: Optional[float] = None,
        hidden: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Update row properties
        
        Args:
            sheet_id: ID of the sheet
            row_index: Row index
            height: Row height
            hidden: Whether row is hidden
            
        Returns:
            Updated row property
        """
        data = {"row_index": row_index}
        if height is not None:
            data["height"] = height
        if hidden is not None:
            data["hidden"] = hidden
        
        return self._request(
            "PUT",
            f"/api/sheets/{sheet_id}/row-properties",
            data=data,
        )

    def update_column_property(
        self,
        sheet_id: int,
        column_index: int,
        width: Optional[float] = None,
        hidden: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Update column properties
        
        Args:
            sheet_id: ID of the sheet
            column_index: Column index
            width: Column width
            hidden: Whether column is hidden
            
        Returns:
            Updated column property
        """
        data = {"column_index": column_index}
        if width is not None:
            data["width"] = width
        if hidden is not None:
            data["hidden"] = hidden
        
        return self._request(
            "PUT",
            f"/api/sheets/{sheet_id}/column-properties",
            data=data,
        )

    # Import/Export Methods

    def import_data(self, sheet_id: int, file_path: str) -> Dict[str, Any]:
        """
        Import data from a file
        
        Args:
            sheet_id: ID of the sheet
            file_path: Path to the file to import
            
        Returns:
            Import result message
        """
        with open(file_path, "rb") as f:
            files = {"file": f}
            url = f"{self.base_url}/api/operations/import/sheet/{sheet_id}"
            response = requests.post(
                url,
                headers={"Authorization": f"Bearer {self.token}"},
                files=files,
            )
            response.raise_for_status()
            return response.json()

    def export_data(
        self,
        sheet_id: int,
        file_format: str = "csv",
        output_path: Optional[str] = None,
    ) -> bytes:
        """
        Export sheet data
        
        Args:
            sheet_id: ID of the sheet
            file_format: Export format (csv or xlsx)
            output_path: Optional path to save the file
            
        Returns:
            Exported data as bytes
        """
        data = {"file_format": file_format}
        url = f"{self.base_url}/api/operations/export/sheet/{sheet_id}"
        response = requests.post(
            url,
            headers=self._get_headers(),
            json=data,
        )
        response.raise_for_status()
        
        if output_path:
            with open(output_path, "wb") as f:
                f.write(response.content)
        
        return response.content

    # Sort Methods

    def sort_range(
        self,
        sheet_id: int,
        start_row: int,
        start_column: int,
        end_row: int,
        end_column: int,
        sort_column: int,
        ascending: bool = True,
    ) -> Dict[str, Any]:
        """
        Sort a range of cells
        
        Args:
            sheet_id: ID of the sheet
            start_row: Start row of range
            start_column: Start column of range
            end_row: End row of range
            end_column: End column of range
            sort_column: Column to sort by
            ascending: Sort order
            
        Returns:
            Sort result message
        """
        data = {
            "sheet_id": sheet_id,
            "start_row": start_row,
            "start_column": start_column,
            "end_row": end_row,
            "end_column": end_column,
            "sort_column": sort_column,
            "ascending": ascending,
        }
        return self._request(
            "POST",
            f"/api/operations/sort/sheet/{sheet_id}",
            data=data,
        )

    # Chart Methods

    def create_chart(
        self,
        sheet_id: int,
        chart_type: str,
        data_range: Dict[str, Any],
        title: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
        position: Optional[Dict[str, Any]] = None,
    ) -> Chart:
        """
        Create a chart
        
        Args:
            sheet_id: ID of the sheet
            chart_type: Type of chart (line, bar, pie, etc.)
            data_range: Data range for the chart
            title: Chart title
            options: Chart options
            position: Chart position
            
        Returns:
            Chart object
        """
        data = {
            "sheet_id": sheet_id,
            "chart_type": chart_type,
            "data_range": data_range,
            "title": title,
            "options": options or {},
            "position": position or {},
        }
        response = self._request("POST", "/api/operations/charts", data=data)
        return Chart.from_dict(response)

    def get_sheet_charts(self, sheet_id: int) -> List[Chart]:
        """
        Get all charts in a sheet
        
        Args:
            sheet_id: ID of the sheet
            
        Returns:
            List of Chart objects
        """
        response = self._request("GET", f"/api/operations/charts/sheet/{sheet_id}")
        return [Chart.from_dict(c) for c in response]

    def update_chart(
        self,
        chart_id: int,
        chart_type: Optional[str] = None,
        title: Optional[str] = None,
        data_range: Optional[Dict[str, Any]] = None,
        options: Optional[Dict[str, Any]] = None,
        position: Optional[Dict[str, Any]] = None,
    ) -> Chart:
        """
        Update a chart
        
        Args:
            chart_id: ID of the chart
            chart_type: Type of chart
            title: Chart title
            data_range: Data range
            options: Chart options
            position: Chart position
            
        Returns:
            Updated Chart object
        """
        data = {}
        if chart_type is not None:
            data["chart_type"] = chart_type
        if title is not None:
            data["title"] = title
        if data_range is not None:
            data["data_range"] = data_range
        if options is not None:
            data["options"] = options
        if position is not None:
            data["position"] = position
        
        response = self._request("PUT", f"/api/operations/charts/{chart_id}", data=data)
        return Chart.from_dict(response)

    def delete_chart(self, chart_id: int) -> None:
        """
        Delete a chart
        
        Args:
            chart_id: ID of the chart
        """
        self._request("DELETE", f"/api/operations/charts/{chart_id}")

    # Conditional Format Methods

    def create_conditional_format(
        self,
        sheet_id: int,
        start_row: int,
        start_column: int,
        end_row: int,
        end_column: int,
        rule_type: str,
        rule_config: Dict[str, Any],
        priority: int = 0,
    ) -> ConditionalFormat:
        """
        Create a conditional format rule
        
        Args:
            sheet_id: ID of the sheet
            start_row: Start row
            start_column: Start column
            end_row: End row
            end_column: End column
            rule_type: Rule type
            rule_config: Rule configuration
            priority: Rule priority
            
        Returns:
            ConditionalFormat object
        """
        data = {
            "sheet_id": sheet_id,
            "start_row": start_row,
            "start_column": start_column,
            "end_row": end_row,
            "end_column": end_column,
            "rule_type": rule_type,
            "rule_config": rule_config,
            "priority": priority,
        }
        response = self._request(
            "POST",
            "/api/operations/conditional-formats",
            data=data,
        )
        return ConditionalFormat.from_dict(response)

    def get_sheet_conditional_formats(self, sheet_id: int) -> List[ConditionalFormat]:
        """
        Get all conditional formats for a sheet
        
        Args:
            sheet_id: ID of the sheet
            
        Returns:
            List of ConditionalFormat objects
        """
        response = self._request(
            "GET",
            f"/api/operations/conditional-formats/sheet/{sheet_id}",
        )
        return [ConditionalFormat.from_dict(cf) for cf in response]

    def delete_conditional_format(self, format_id: int) -> None:
        """
        Delete a conditional format rule
        
        Args:
            format_id: ID of the format
        """
        self._request("DELETE", f"/api/operations/conditional-formats/{format_id}")

    # Named Range Methods

    def create_named_range(
        self,
        spreadsheet_id: int,
        name: str,
        sheet_id: int,
        start_row: int,
        start_column: int,
        end_row: int,
        end_column: int,
    ) -> NamedRange:
        """
        Create a named range
        
        Args:
            spreadsheet_id: ID of the spreadsheet
            name: Name of the range
            sheet_id: ID of the sheet
            start_row: Start row
            start_column: Start column
            end_row: End row
            end_column: End column
            
        Returns:
            NamedRange object
        """
        data = {
            "name": name,
            "sheet_id": sheet_id,
            "start_row": start_row,
            "start_column": start_column,
            "end_row": end_row,
            "end_column": end_column,
        }
        response = self._request("POST", "/api/operations/named-ranges", data=data)
        return NamedRange.from_dict(response)

    def get_spreadsheet_named_ranges(self, spreadsheet_id: int) -> List[NamedRange]:
        """
        Get all named ranges for a spreadsheet
        
        Args:
            spreadsheet_id: ID of the spreadsheet
            
        Returns:
            List of NamedRange objects
        """
        response = self._request(
            "GET",
            f"/api/operations/named-ranges/spreadsheet/{spreadsheet_id}",
        )
        return [NamedRange.from_dict(nr) for nr in response]

    def delete_named_range(self, range_id: int) -> None:
        """
        Delete a named range
        
        Args:
            range_id: ID of the range
        """
        self._request("DELETE", f"/api/operations/named-ranges/{range_id}")

