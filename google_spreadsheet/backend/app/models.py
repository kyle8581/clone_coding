from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Float, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class PermissionLevel(str, enum.Enum):
    OWNER = "owner"
    EDITOR = "editor"
    VIEWER = "viewer"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    spreadsheets = relationship("Spreadsheet", back_populates="owner")
    permissions = relationship("SpreadsheetPermission", back_populates="user")


class Spreadsheet(Base):
    __tablename__ = "spreadsheets"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, default="Untitled Spreadsheet")
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    owner = relationship("User", back_populates="spreadsheets")
    sheets = relationship("Sheet", back_populates="spreadsheet", cascade="all, delete-orphan")
    permissions = relationship("SpreadsheetPermission", back_populates="spreadsheet", cascade="all, delete-orphan")


class SpreadsheetPermission(Base):
    __tablename__ = "spreadsheet_permissions"
    
    id = Column(Integer, primary_key=True, index=True)
    spreadsheet_id = Column(Integer, ForeignKey("spreadsheets.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    permission_level = Column(SQLEnum(PermissionLevel), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    spreadsheet = relationship("Spreadsheet", back_populates="permissions")
    user = relationship("User", back_populates="permissions")


class Sheet(Base):
    __tablename__ = "sheets"
    
    id = Column(Integer, primary_key=True, index=True)
    spreadsheet_id = Column(Integer, ForeignKey("spreadsheets.id"), nullable=False)
    title = Column(String, nullable=False, default="Sheet1")
    position = Column(Integer, nullable=False, default=0)
    row_count = Column(Integer, nullable=False, default=1000)
    column_count = Column(Integer, nullable=False, default=26)
    hidden = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    spreadsheet = relationship("Spreadsheet", back_populates="sheets")
    cells = relationship("Cell", back_populates="sheet", cascade="all, delete-orphan")
    row_properties = relationship("RowProperty", back_populates="sheet", cascade="all, delete-orphan")
    column_properties = relationship("ColumnProperty", back_populates="sheet", cascade="all, delete-orphan")


class Cell(Base):
    __tablename__ = "cells"
    
    id = Column(Integer, primary_key=True, index=True)
    sheet_id = Column(Integer, ForeignKey("sheets.id"), nullable=False)
    row = Column(Integer, nullable=False)
    column = Column(Integer, nullable=False)
    value = Column(Text)
    formula = Column(Text)
    computed_value = Column(Text)
    data_type = Column(String, default="string")  # string, number, boolean, date, error
    format = Column(JSON, default={})  # {bold, italic, underline, fontSize, fontFamily, color, backgroundColor, alignment, etc.}
    validation = Column(JSON)  # {type, criteria, showDropdown, etc.}
    note = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    sheet = relationship("Sheet", back_populates="cells")


class RowProperty(Base):
    __tablename__ = "row_properties"
    
    id = Column(Integer, primary_key=True, index=True)
    sheet_id = Column(Integer, ForeignKey("sheets.id"), nullable=False)
    row_index = Column(Integer, nullable=False)
    height = Column(Float, default=21.0)
    hidden = Column(Boolean, default=False)
    
    sheet = relationship("Sheet", back_populates="row_properties")


class ColumnProperty(Base):
    __tablename__ = "column_properties"
    
    id = Column(Integer, primary_key=True, index=True)
    sheet_id = Column(Integer, ForeignKey("sheets.id"), nullable=False)
    column_index = Column(Integer, nullable=False)
    width = Column(Float, default=100.0)
    hidden = Column(Boolean, default=False)
    
    sheet = relationship("Sheet", back_populates="column_properties")


class NamedRange(Base):
    __tablename__ = "named_ranges"
    
    id = Column(Integer, primary_key=True, index=True)
    spreadsheet_id = Column(Integer, ForeignKey("spreadsheets.id"), nullable=False)
    name = Column(String, nullable=False)
    sheet_id = Column(Integer, ForeignKey("sheets.id"), nullable=False)
    start_row = Column(Integer, nullable=False)
    start_column = Column(Integer, nullable=False)
    end_row = Column(Integer, nullable=False)
    end_column = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ConditionalFormat(Base):
    __tablename__ = "conditional_formats"
    
    id = Column(Integer, primary_key=True, index=True)
    sheet_id = Column(Integer, ForeignKey("sheets.id"), nullable=False)
    start_row = Column(Integer, nullable=False)
    start_column = Column(Integer, nullable=False)
    end_row = Column(Integer, nullable=False)
    end_column = Column(Integer, nullable=False)
    rule_type = Column(String, nullable=False)  # cellIs, formula, colorScale, dataBar, etc.
    rule_config = Column(JSON, nullable=False)  # {operator, value, format, etc.}
    priority = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Chart(Base):
    __tablename__ = "charts"
    
    id = Column(Integer, primary_key=True, index=True)
    sheet_id = Column(Integer, ForeignKey("sheets.id"), nullable=False)
    chart_type = Column(String, nullable=False)  # line, bar, pie, scatter, etc.
    title = Column(String)
    data_range = Column(JSON, nullable=False)  # {sheetId, startRow, startColumn, endRow, endColumn}
    options = Column(JSON, default={})  # chart-specific options
    position = Column(JSON, default={})  # {x, y, width, height}
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

