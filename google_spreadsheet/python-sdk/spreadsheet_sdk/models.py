"""
Data models for Spreadsheet SDK
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class User:
    """User model"""
    id: int
    email: str
    username: str
    created_at: str


@dataclass
class CellFormat:
    """Cell formatting options"""
    bold: bool = False
    italic: bool = False
    underline: bool = False
    strikethrough: bool = False
    fontSize: int = 10
    fontFamily: str = "Arial"
    color: str = "#000000"
    backgroundColor: str = "#ffffff"
    horizontalAlignment: str = "left"
    verticalAlignment: str = "middle"
    wrapText: bool = False
    numberFormat: Optional[str] = None
    borders: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "bold": self.bold,
            "italic": self.italic,
            "underline": self.underline,
            "strikethrough": self.strikethrough,
            "fontSize": self.fontSize,
            "fontFamily": self.fontFamily,
            "color": self.color,
            "backgroundColor": self.backgroundColor,
            "horizontalAlignment": self.horizontalAlignment,
            "verticalAlignment": self.verticalAlignment,
            "wrapText": self.wrapText,
            "numberFormat": self.numberFormat,
            "borders": self.borders,
        }


@dataclass
class Cell:
    """Cell model"""
    id: int
    sheet_id: int
    row: int
    column: int
    value: Optional[str] = None
    formula: Optional[str] = None
    computed_value: Optional[str] = None
    data_type: str = "string"
    format: Dict[str, Any] = field(default_factory=dict)
    note: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Cell':
        """Create Cell from dictionary"""
        return cls(
            id=data.get("id", 0),
            sheet_id=data["sheet_id"],
            row=data["row"],
            column=data["column"],
            value=data.get("value"),
            formula=data.get("formula"),
            computed_value=data.get("computed_value"),
            data_type=data.get("data_type", "string"),
            format=data.get("format", {}),
            note=data.get("note"),
        )


@dataclass
class Sheet:
    """Sheet model"""
    id: int
    spreadsheet_id: int
    title: str
    position: int
    row_count: int
    column_count: int
    hidden: bool
    created_at: str

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Sheet':
        """Create Sheet from dictionary"""
        return cls(
            id=data["id"],
            spreadsheet_id=data["spreadsheet_id"],
            title=data["title"],
            position=data["position"],
            row_count=data["row_count"],
            column_count=data["column_count"],
            hidden=data["hidden"],
            created_at=data["created_at"],
        )


@dataclass
class Spreadsheet:
    """Spreadsheet model"""
    id: int
    title: str
    owner_id: int
    created_at: str
    updated_at: Optional[str] = None
    sheets: List[Sheet] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Spreadsheet':
        """Create Spreadsheet from dictionary"""
        sheets = [Sheet.from_dict(s) for s in data.get("sheets", [])]
        return cls(
            id=data["id"],
            title=data["title"],
            owner_id=data["owner_id"],
            created_at=data["created_at"],
            updated_at=data.get("updated_at"),
            sheets=sheets,
        )


@dataclass
class Permission:
    """Permission model"""
    id: int
    spreadsheet_id: int
    user_id: int
    permission_level: str
    created_at: str

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Permission':
        """Create Permission from dictionary"""
        return cls(
            id=data["id"],
            spreadsheet_id=data["spreadsheet_id"],
            user_id=data["user_id"],
            permission_level=data["permission_level"],
            created_at=data["created_at"],
        )


@dataclass
class Chart:
    """Chart model"""
    id: int
    sheet_id: int
    chart_type: str
    title: Optional[str] = None
    data_range: Dict[str, Any] = field(default_factory=dict)
    options: Dict[str, Any] = field(default_factory=dict)
    position: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Chart':
        """Create Chart from dictionary"""
        return cls(
            id=data["id"],
            sheet_id=data["sheet_id"],
            chart_type=data["chart_type"],
            title=data.get("title"),
            data_range=data.get("data_range", {}),
            options=data.get("options", {}),
            position=data.get("position", {}),
        )


@dataclass
class ConditionalFormat:
    """Conditional format model"""
    id: int
    sheet_id: int
    start_row: int
    start_column: int
    end_row: int
    end_column: int
    rule_type: str
    rule_config: Dict[str, Any]
    priority: int

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ConditionalFormat':
        """Create ConditionalFormat from dictionary"""
        return cls(
            id=data["id"],
            sheet_id=data["sheet_id"],
            start_row=data["start_row"],
            start_column=data["start_column"],
            end_row=data["end_row"],
            end_column=data["end_column"],
            rule_type=data["rule_type"],
            rule_config=data["rule_config"],
            priority=data["priority"],
        )


@dataclass
class NamedRange:
    """Named range model"""
    id: int
    spreadsheet_id: int
    name: str
    sheet_id: int
    start_row: int
    start_column: int
    end_row: int
    end_column: int

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'NamedRange':
        """Create NamedRange from dictionary"""
        return cls(
            id=data["id"],
            spreadsheet_id=data["spreadsheet_id"],
            name=data["name"],
            sheet_id=data["sheet_id"],
            start_row=data["start_row"],
            start_column=data["start_column"],
            end_row=data["end_row"],
            end_column=data["end_column"],
        )

