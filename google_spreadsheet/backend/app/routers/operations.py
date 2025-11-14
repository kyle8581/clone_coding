from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
import pandas as pd
import io
import base64
from openpyxl import Workbook, load_workbook
from app.database import get_db
from app.models import User, Sheet, Cell, Chart, ConditionalFormat, NamedRange
from app.schemas import (
    ImportRequest, ExportRequest, SortRequest, FilterRequest,
    ChartCreate, ChartUpdate, Chart as ChartSchema,
    ConditionalFormatCreate, ConditionalFormat as ConditionalFormatSchema,
    NamedRangeCreate, NamedRange as NamedRangeSchema
)
from app.auth import get_current_user
from app.routers.spreadsheets import check_spreadsheet_permission
from app.models import PermissionLevel

router = APIRouter(prefix="/api/operations", tags=["operations"])


@router.post("/import/sheet/{sheet_id}")
async def import_data(
    sheet_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Import data from CSV or Excel file"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    # Read file
    contents = await file.read()
    
    # Determine file type and parse
    if file.filename.endswith('.csv'):
        df = pd.read_csv(io.BytesIO(contents))
    elif file.filename.endswith(('.xlsx', '.xls')):
        df = pd.read_excel(io.BytesIO(contents))
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format")
    
    # Import data into cells
    for row_idx, row in df.iterrows():
        for col_idx, value in enumerate(row):
            # Check if cell exists
            cell = db.query(Cell).filter(
                Cell.sheet_id == sheet_id,
                Cell.row == row_idx + 1,
                Cell.column == col_idx + 1
            ).first()
            
            if not cell:
                cell = Cell(
                    sheet_id=sheet_id,
                    row=row_idx + 1,
                    column=col_idx + 1,
                    format={}
                )
                db.add(cell)
            
            cell.value = str(value) if pd.notna(value) else ""
            cell.computed_value = cell.value
            cell.data_type = "number" if isinstance(value, (int, float)) else "string"
    
    db.commit()
    return {"message": f"Imported {len(df)} rows and {len(df.columns)} columns"}


@router.post("/export/sheet/{sheet_id}")
def export_data(
    sheet_id: int,
    export_request: ExportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export sheet data to CSV or Excel"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.VIEWER)
    
    # Get all cells
    cells = db.query(Cell).filter(Cell.sheet_id == sheet_id).all()
    
    # Build data structure
    max_row = max([cell.row for cell in cells]) if cells else 1
    max_col = max([cell.column for cell in cells]) if cells else 1
    
    data = [['' for _ in range(max_col)] for _ in range(max_row)]
    
    for cell in cells:
        data[cell.row - 1][cell.column - 1] = cell.computed_value or cell.value or ''
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Export based on format
    if export_request.file_format == 'csv':
        output = io.StringIO()
        df.to_csv(output, index=False, header=False)
        output.seek(0)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={sheet.title}.csv"}
        )
    elif export_request.file_format == 'xlsx':
        output = io.BytesIO()
        df.to_excel(output, index=False, header=False, engine='openpyxl')
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={sheet.title}.xlsx"}
        )
    else:
        raise HTTPException(status_code=400, detail="Unsupported export format")


@router.post("/sort/sheet/{sheet_id}")
def sort_range(
    sheet_id: int,
    sort_request: SortRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Sort a range of cells"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    # Get cells in the range
    cells = db.query(Cell).filter(
        Cell.sheet_id == sheet_id,
        Cell.row >= sort_request.start_row,
        Cell.row <= sort_request.end_row,
        Cell.column >= sort_request.start_column,
        Cell.column <= sort_request.end_column
    ).all()
    
    # Organize by rows
    rows_data = {}
    for cell in cells:
        if cell.row not in rows_data:
            rows_data[cell.row] = {}
        rows_data[cell.row][cell.column] = cell
    
    # Sort rows by the specified column
    def get_sort_key(row_num):
        cell = rows_data.get(row_num, {}).get(sort_request.sort_column)
        if not cell:
            return ''
        value = cell.computed_value or cell.value or ''
        try:
            return float(value)
        except:
            return value
    
    sorted_rows = sorted(rows_data.keys(), key=get_sort_key, reverse=not sort_request.ascending)
    
    # Reassign cell positions
    new_row = sort_request.start_row
    for old_row in sorted_rows:
        for col, cell in rows_data[old_row].items():
            cell.row = new_row
        new_row += 1
    
    db.commit()
    return {"message": "Range sorted successfully"}


@router.post("/charts", response_model=ChartSchema)
def create_chart(
    chart: ChartCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new chart"""
    sheet = db.query(Sheet).filter(Sheet.id == chart.sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    db_chart = Chart(
        sheet_id=chart.sheet_id,
        chart_type=chart.chart_type,
        title=chart.title,
        data_range=chart.data_range,
        options=chart.options,
        position=chart.position
    )
    db.add(db_chart)
    db.commit()
    db.refresh(db_chart)
    return db_chart


@router.get("/charts/sheet/{sheet_id}", response_model=List[ChartSchema])
def get_sheet_charts(
    sheet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all charts for a sheet"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.VIEWER)
    
    charts = db.query(Chart).filter(Chart.sheet_id == sheet_id).all()
    return charts


@router.put("/charts/{chart_id}", response_model=ChartSchema)
def update_chart(
    chart_id: int,
    chart_update: ChartUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a chart"""
    chart = db.query(Chart).filter(Chart.id == chart_id).first()
    if not chart:
        raise HTTPException(status_code=404, detail="Chart not found")
    
    sheet = db.query(Sheet).filter(Sheet.id == chart.sheet_id).first()
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    if chart_update.chart_type is not None:
        chart.chart_type = chart_update.chart_type
    if chart_update.title is not None:
        chart.title = chart_update.title
    if chart_update.data_range is not None:
        chart.data_range = chart_update.data_range
    if chart_update.options is not None:
        chart.options = chart_update.options
    if chart_update.position is not None:
        chart.position = chart_update.position
    
    db.commit()
    db.refresh(chart)
    return chart


@router.delete("/charts/{chart_id}", status_code=204)
def delete_chart(
    chart_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a chart"""
    chart = db.query(Chart).filter(Chart.id == chart_id).first()
    if not chart:
        raise HTTPException(status_code=404, detail="Chart not found")
    
    sheet = db.query(Sheet).filter(Sheet.id == chart.sheet_id).first()
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    db.delete(chart)
    db.commit()
    return None


@router.post("/conditional-formats", response_model=ConditionalFormatSchema)
def create_conditional_format(
    conditional_format: ConditionalFormatCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a conditional format rule"""
    sheet = db.query(Sheet).filter(Sheet.id == conditional_format.sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    db_format = ConditionalFormat(
        sheet_id=conditional_format.sheet_id,
        start_row=conditional_format.start_row,
        start_column=conditional_format.start_column,
        end_row=conditional_format.end_row,
        end_column=conditional_format.end_column,
        rule_type=conditional_format.rule_type,
        rule_config=conditional_format.rule_config,
        priority=conditional_format.priority
    )
    db.add(db_format)
    db.commit()
    db.refresh(db_format)
    return db_format


@router.get("/conditional-formats/sheet/{sheet_id}", response_model=List[ConditionalFormatSchema])
def get_sheet_conditional_formats(
    sheet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all conditional formats for a sheet"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.VIEWER)
    
    formats = db.query(ConditionalFormat).filter(
        ConditionalFormat.sheet_id == sheet_id
    ).order_by(ConditionalFormat.priority).all()
    return formats


@router.delete("/conditional-formats/{format_id}", status_code=204)
def delete_conditional_format(
    format_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a conditional format rule"""
    format_rule = db.query(ConditionalFormat).filter(ConditionalFormat.id == format_id).first()
    if not format_rule:
        raise HTTPException(status_code=404, detail="Conditional format not found")
    
    sheet = db.query(Sheet).filter(Sheet.id == format_rule.sheet_id).first()
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    db.delete(format_rule)
    db.commit()
    return None


@router.post("/named-ranges", response_model=NamedRangeSchema)
def create_named_range(
    named_range: NamedRangeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a named range"""
    sheet = db.query(Sheet).filter(Sheet.id == named_range.sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    # Check if name already exists
    existing = db.query(NamedRange).filter(
        NamedRange.spreadsheet_id == sheet.spreadsheet_id,
        NamedRange.name == named_range.name
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Named range already exists")
    
    db_named_range = NamedRange(
        spreadsheet_id=sheet.spreadsheet_id,
        name=named_range.name,
        sheet_id=named_range.sheet_id,
        start_row=named_range.start_row,
        start_column=named_range.start_column,
        end_row=named_range.end_row,
        end_column=named_range.end_column
    )
    db.add(db_named_range)
    db.commit()
    db.refresh(db_named_range)
    return db_named_range


@router.get("/named-ranges/spreadsheet/{spreadsheet_id}", response_model=List[NamedRangeSchema])
def get_spreadsheet_named_ranges(
    spreadsheet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all named ranges for a spreadsheet"""
    check_spreadsheet_permission(spreadsheet_id, current_user, db, PermissionLevel.VIEWER)
    
    named_ranges = db.query(NamedRange).filter(
        NamedRange.spreadsheet_id == spreadsheet_id
    ).all()
    return named_ranges


@router.delete("/named-ranges/{range_id}", status_code=204)
def delete_named_range(
    range_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a named range"""
    named_range = db.query(NamedRange).filter(NamedRange.id == range_id).first()
    if not named_range:
        raise HTTPException(status_code=404, detail="Named range not found")
    
    check_spreadsheet_permission(named_range.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    db.delete(named_range)
    db.commit()
    return None

