from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class PermissionLevel(str, Enum):
    OWNER = "owner"
    EDITOR = "editor"
    VIEWER = "viewer"


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class User(UserBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


# Cell Schemas
class CellFormat(BaseModel):
    bold: Optional[bool] = False
    italic: Optional[bool] = False
    underline: Optional[bool] = False
    strikethrough: Optional[bool] = False
    fontSize: Optional[int] = 10
    fontFamily: Optional[str] = "Arial"
    color: Optional[str] = "#000000"
    backgroundColor: Optional[str] = "#ffffff"
    horizontalAlignment: Optional[str] = "left"  # left, center, right
    verticalAlignment: Optional[str] = "middle"  # top, middle, bottom
    wrapText: Optional[bool] = False
    numberFormat: Optional[str] = None  # "0.00", "$0.00", "0%", etc.
    borders: Optional[Dict[str, Any]] = None


class CellUpdate(BaseModel):
    value: Optional[str] = None
    formula: Optional[str] = None
    format: Optional[Dict[str, Any]] = None
    note: Optional[str] = None


class Cell(BaseModel):
    id: int
    sheet_id: int
    row: int
    column: int
    value: Optional[str] = None
    formula: Optional[str] = None
    computed_value: Optional[str] = None
    data_type: str
    format: Dict[str, Any] = {}
    note: Optional[str] = None
    
    class Config:
        from_attributes = True


class CellBatch(BaseModel):
    cells: List[Dict[str, Any]]


# Sheet Schemas
class SheetCreate(BaseModel):
    title: str = "Sheet1"
    row_count: int = 1000
    column_count: int = 26


class SheetUpdate(BaseModel):
    title: Optional[str] = None
    hidden: Optional[bool] = None
    position: Optional[int] = None


class Sheet(BaseModel):
    id: int
    spreadsheet_id: int
    title: str
    position: int
    row_count: int
    column_count: int
    hidden: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Spreadsheet Schemas
class SpreadsheetCreate(BaseModel):
    title: str = "Untitled Spreadsheet"


class SpreadsheetUpdate(BaseModel):
    title: Optional[str] = None


class Spreadsheet(BaseModel):
    id: int
    title: str
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    sheets: List[Sheet] = []
    
    class Config:
        from_attributes = True


# Permission Schemas
class PermissionCreate(BaseModel):
    user_email: EmailStr
    permission_level: PermissionLevel


class Permission(BaseModel):
    id: int
    spreadsheet_id: int
    user_id: int
    permission_level: PermissionLevel
    created_at: datetime
    
    class Config:
        from_attributes = True


# Row/Column Property Schemas
class RowPropertyUpdate(BaseModel):
    row_index: int
    height: Optional[float] = None
    hidden: Optional[bool] = None


class ColumnPropertyUpdate(BaseModel):
    column_index: int
    width: Optional[float] = None
    hidden: Optional[bool] = None


class RowProperty(BaseModel):
    id: int
    sheet_id: int
    row_index: int
    height: float
    hidden: bool
    
    class Config:
        from_attributes = True


class ColumnProperty(BaseModel):
    id: int
    sheet_id: int
    column_index: int
    width: float
    hidden: bool
    
    class Config:
        from_attributes = True


# Named Range Schemas
class NamedRangeCreate(BaseModel):
    name: str
    sheet_id: int
    start_row: int
    start_column: int
    end_row: int
    end_column: int


class NamedRange(BaseModel):
    id: int
    spreadsheet_id: int
    name: str
    sheet_id: int
    start_row: int
    start_column: int
    end_row: int
    end_column: int
    
    class Config:
        from_attributes = True


# Conditional Format Schemas
class ConditionalFormatCreate(BaseModel):
    sheet_id: int
    start_row: int
    start_column: int
    end_row: int
    end_column: int
    rule_type: str
    rule_config: Dict[str, Any]
    priority: int = 0


class ConditionalFormat(BaseModel):
    id: int
    sheet_id: int
    start_row: int
    start_column: int
    end_row: int
    end_column: int
    rule_type: str
    rule_config: Dict[str, Any]
    priority: int
    
    class Config:
        from_attributes = True


# Chart Schemas
class ChartCreate(BaseModel):
    sheet_id: int
    chart_type: str
    title: Optional[str] = None
    data_range: Dict[str, Any]
    options: Dict[str, Any] = {}
    position: Dict[str, Any] = {}


class ChartUpdate(BaseModel):
    chart_type: Optional[str] = None
    title: Optional[str] = None
    data_range: Optional[Dict[str, Any]] = None
    options: Optional[Dict[str, Any]] = None
    position: Optional[Dict[str, Any]] = None


class Chart(BaseModel):
    id: int
    sheet_id: int
    chart_type: str
    title: Optional[str] = None
    data_range: Dict[str, Any]
    options: Dict[str, Any]
    position: Dict[str, Any]
    
    class Config:
        from_attributes = True


# Import/Export Schemas
class ImportRequest(BaseModel):
    file_format: str  # csv, xlsx
    data: str  # base64 encoded file data


class ExportRequest(BaseModel):
    file_format: str  # csv, xlsx
    sheet_id: Optional[int] = None  # if None, export all sheets


# Sort/Filter Schemas
class SortRequest(BaseModel):
    sheet_id: int
    start_row: int
    start_column: int
    end_row: int
    end_column: int
    sort_column: int
    ascending: bool = True


class FilterRequest(BaseModel):
    sheet_id: int
    column: int
    condition: str  # equals, notEquals, contains, greaterThan, lessThan, etc.
    value: Any

