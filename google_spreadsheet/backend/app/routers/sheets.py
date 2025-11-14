from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, Sheet, RowProperty, ColumnProperty
from app.schemas import (
    SheetCreate, SheetUpdate, Sheet as SheetSchema,
    RowPropertyUpdate, ColumnPropertyUpdate,
    RowProperty as RowPropertySchema,
    ColumnProperty as ColumnPropertySchema
)
from app.auth import get_current_user
from app.routers.spreadsheets import check_spreadsheet_permission
from app.models import PermissionLevel

router = APIRouter(prefix="/api/sheets", tags=["sheets"])


@router.post("/spreadsheet/{spreadsheet_id}", response_model=SheetSchema)
def create_sheet(
    spreadsheet_id: int,
    sheet: SheetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new sheet in a spreadsheet"""
    check_spreadsheet_permission(spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    # Get the highest position
    max_position = db.query(Sheet).filter(
        Sheet.spreadsheet_id == spreadsheet_id
    ).count()
    
    db_sheet = Sheet(
        spreadsheet_id=spreadsheet_id,
        title=sheet.title,
        position=max_position,
        row_count=sheet.row_count,
        column_count=sheet.column_count
    )
    db.add(db_sheet)
    db.commit()
    db.refresh(db_sheet)
    return db_sheet


@router.get("/{sheet_id}", response_model=SheetSchema)
def get_sheet(
    sheet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific sheet"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.VIEWER)
    return sheet


@router.put("/{sheet_id}", response_model=SheetSchema)
def update_sheet(
    sheet_id: int,
    sheet_update: SheetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a sheet"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    if sheet_update.title is not None:
        sheet.title = sheet_update.title
    if sheet_update.hidden is not None:
        sheet.hidden = sheet_update.hidden
    if sheet_update.position is not None:
        sheet.position = sheet_update.position
    
    db.commit()
    db.refresh(sheet)
    return sheet


@router.delete("/{sheet_id}", status_code=204)
def delete_sheet(
    sheet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a sheet"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    # Don't allow deleting the last sheet
    sheet_count = db.query(Sheet).filter(
        Sheet.spreadsheet_id == sheet.spreadsheet_id
    ).count()
    
    if sheet_count <= 1:
        raise HTTPException(status_code=400, detail="Cannot delete the last sheet")
    
    db.delete(sheet)
    db.commit()
    return None


@router.put("/{sheet_id}/row-properties", response_model=RowPropertySchema)
def update_row_property(
    sheet_id: int,
    row_property: RowPropertyUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update row properties (height, hidden)"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    # Check if property exists
    db_row_property = db.query(RowProperty).filter(
        RowProperty.sheet_id == sheet_id,
        RowProperty.row_index == row_property.row_index
    ).first()
    
    if not db_row_property:
        db_row_property = RowProperty(
            sheet_id=sheet_id,
            row_index=row_property.row_index,
            height=row_property.height if row_property.height is not None else 21.0,
            hidden=row_property.hidden if row_property.hidden is not None else False
        )
        db.add(db_row_property)
    else:
        if row_property.height is not None:
            db_row_property.height = row_property.height
        if row_property.hidden is not None:
            db_row_property.hidden = row_property.hidden
    
    db.commit()
    db.refresh(db_row_property)
    return db_row_property


@router.put("/{sheet_id}/column-properties", response_model=ColumnPropertySchema)
def update_column_property(
    sheet_id: int,
    column_property: ColumnPropertyUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update column properties (width, hidden)"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    # Check if property exists
    db_column_property = db.query(ColumnProperty).filter(
        ColumnProperty.sheet_id == sheet_id,
        ColumnProperty.column_index == column_property.column_index
    ).first()
    
    if not db_column_property:
        db_column_property = ColumnProperty(
            sheet_id=sheet_id,
            column_index=column_property.column_index,
            width=column_property.width if column_property.width is not None else 100.0,
            hidden=column_property.hidden if column_property.hidden is not None else False
        )
        db.add(db_column_property)
    else:
        if column_property.width is not None:
            db_column_property.width = column_property.width
        if column_property.hidden is not None:
            db_column_property.hidden = column_property.hidden
    
    db.commit()
    db.refresh(db_column_property)
    return db_column_property


@router.get("/{sheet_id}/row-properties", response_model=List[RowPropertySchema])
def get_row_properties(
    sheet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all row properties for a sheet"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.VIEWER)
    
    properties = db.query(RowProperty).filter(RowProperty.sheet_id == sheet_id).all()
    return properties


@router.get("/{sheet_id}/column-properties", response_model=List[ColumnPropertySchema])
def get_column_properties(
    sheet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all column properties for a sheet"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.VIEWER)
    
    properties = db.query(ColumnProperty).filter(ColumnProperty.sheet_id == sheet_id).all()
    return properties

