from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.database import get_db
from app.models import User, Sheet, Cell
from app.schemas import CellUpdate, Cell as CellSchema, CellBatch
from app.auth import get_current_user
from app.routers.spreadsheets import check_spreadsheet_permission
from app.models import PermissionLevel
from app.formula_engine import FormulaEngine

router = APIRouter(prefix="/api/cells", tags=["cells"])


def normalize_cell_value(value: Any) -> Any:
    if value is None:
        return value
    if isinstance(value, str):
        stripped = value.strip()
        if stripped == '':
            return ''
        try:
            if '.' in stripped:
                return float(stripped)
            return int(stripped)
        except ValueError:
            return value
    return value


def get_sheet_cells_data(sheet_id: int, db: Session) -> Dict[tuple, Any]:
    """Get all cells data for formula evaluation"""
    cells = db.query(Cell).filter(Cell.sheet_id == sheet_id).all()
    cells_data = {}
    for cell in cells:
        # Use computed_value if available (for formulas), otherwise use value
        value = cell.computed_value if cell.computed_value is not None else cell.value
        value = normalize_cell_value(value)
        cells_data[(cell.row, cell.column)] = value
    return cells_data


def get_spreadsheet_cells_data(spreadsheet_id: int, db: Session) -> Dict[str, Dict[tuple, Any]]:
    """Get cell data for all sheets in a spreadsheet."""
    sheets = db.query(Sheet).filter(Sheet.spreadsheet_id == spreadsheet_id).all()
    data: Dict[str, Dict[tuple, Any]] = {}
    for sheet in sheets:
        data[sheet.title] = get_sheet_cells_data(sheet.id, db)
    return data


@router.get("/sheet/{sheet_id}", response_model=List[CellSchema])
def get_sheet_cells(
    sheet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all cells for a sheet"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.VIEWER)
    
    cells = db.query(Cell).filter(Cell.sheet_id == sheet_id).all()
    return cells


@router.get("/{cell_id}", response_model=CellSchema)
def get_cell(
    cell_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific cell"""
    cell = db.query(Cell).filter(Cell.id == cell_id).first()
    if not cell:
        raise HTTPException(status_code=404, detail="Cell not found")
    
    sheet = db.query(Sheet).filter(Sheet.id == cell.sheet_id).first()
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.VIEWER)
    
    return cell


@router.put("/sheet/{sheet_id}/cell/{row}/{column}", response_model=CellSchema)
def update_cell(
    sheet_id: int,
    row: int,
    column: int,
    cell_update: CellUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update or create a cell"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    spreadsheet_cells_data = get_spreadsheet_cells_data(sheet.spreadsheet_id, db)
    current_sheet_data = spreadsheet_cells_data.get(sheet.title, {})
    
    # Check if cell exists
    cell = db.query(Cell).filter(
        Cell.sheet_id == sheet_id,
        Cell.row == row,
        Cell.column == column
    ).first()
    
    if not cell:
        cell = Cell(
            sheet_id=sheet_id,
            row=row,
            column=column,
            value="",
            format={}
        )
        db.add(cell)
    
    # Update cell properties
    if cell_update.value is not None:
        cell.value = cell_update.value
        cell.formula = None  # Clear formula if value is set
        cell.computed_value = cell_update.value
        
        # Try to convert to number for proper storage
        if isinstance(cell_update.value, str) and cell_update.value.strip():
            try:
                # Try to convert to number
                if '.' in cell_update.value:
                    cell.computed_value = str(float(cell_update.value))
                else:
                    cell.computed_value = str(int(cell_update.value))
            except ValueError:
                # Keep as string if not a number
                pass
        
        current_sheet_data[(row, column)] = normalize_cell_value(cell_update.value)
        
    if cell_update.formula is not None:
        cell.formula = cell_update.formula
        # Evaluate formula
        engine = FormulaEngine(
            current_sheet_data,
            sheet_name=sheet.title,
            sheets_data=spreadsheet_cells_data
        )
        result = engine.evaluate(cell_update.formula)
        cell.computed_value = str(result)
        cell.value = None  # Clear value if formula is set
        current_sheet_data[(row, column)] = normalize_cell_value(result)
        
    if cell_update.format is not None:
        cell.format = cell_update.format
        
    if cell_update.note is not None:
        cell.note = cell_update.note
    
    # Determine data type
    if cell.computed_value:
        try:
            float(cell.computed_value)
            cell.data_type = "number"
        except:
            if cell.computed_value.lower() in ["true", "false"]:
                cell.data_type = "boolean"
            elif cell.computed_value.startswith("#"):
                cell.data_type = "error"
            else:
                cell.data_type = "string"
    
    db.commit()
    db.refresh(cell)
    return cell


@router.post("/sheet/{sheet_id}/batch", response_model=List[CellSchema])
def batch_update_cells(
    sheet_id: int,
    batch: CellBatch,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Batch update multiple cells"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    updated_cells = []
    spreadsheet_cells_data = get_spreadsheet_cells_data(sheet.spreadsheet_id, db)
    current_sheet_data = spreadsheet_cells_data.get(sheet.title, {})
    
    for cell_data in batch.cells:
        row = cell_data.get("row")
        column = cell_data.get("column")
        
        # Get or create cell
        cell = db.query(Cell).filter(
            Cell.sheet_id == sheet_id,
            Cell.row == row,
            Cell.column == column
        ).first()
        
        if not cell:
            cell = Cell(
                sheet_id=sheet_id,
                row=row,
                column=column,
                value="",
                format={}
            )
            db.add(cell)
        
        # Update cell
        if "value" in cell_data:
            cell.value = cell_data["value"]
            cell.formula = None
            cell.computed_value = cell_data["value"]
            current_sheet_data[(row, column)] = normalize_cell_value(cell_data["value"])
            
        if "formula" in cell_data:
            cell.formula = cell_data["formula"]
            engine = FormulaEngine(
                current_sheet_data,
                sheet_name=sheet.title,
                sheets_data=spreadsheet_cells_data
            )
            result = engine.evaluate(cell_data["formula"])
            cell.computed_value = str(result)
            cell.value = None
            current_sheet_data[(row, column)] = normalize_cell_value(result)
            
        if "format" in cell_data:
            cell.format = cell_data["format"]
        
        updated_cells.append(cell)
    
    db.commit()
    for cell in updated_cells:
        db.refresh(cell)
    
    return updated_cells


@router.delete("/{cell_id}", status_code=204)
def delete_cell(
    cell_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a cell"""
    cell = db.query(Cell).filter(Cell.id == cell_id).first()
    if not cell:
        raise HTTPException(status_code=404, detail="Cell not found")
    
    sheet = db.query(Sheet).filter(Sheet.id == cell.sheet_id).first()
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    db.delete(cell)
    db.commit()
    return None


@router.post("/sheet/{sheet_id}/recalculate")
def recalculate_formulas(
    sheet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Recalculate all formulas in a sheet"""
    sheet = db.query(Sheet).filter(Sheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="Sheet not found")
    
    check_spreadsheet_permission(sheet.spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    # Get all cells with formulas
    cells_with_formulas = db.query(Cell).filter(
        Cell.sheet_id == sheet_id,
        Cell.formula.isnot(None)
    ).all()
    
    # Get all cells data
    cells_data = get_sheet_cells_data(sheet_id, db)
    engine = FormulaEngine(cells_data)
    
    # Recalculate each formula
    for cell in cells_with_formulas:
        cell.computed_value = str(engine.evaluate(cell.formula))
    
    db.commit()
    return {"message": f"Recalculated {len(cells_with_formulas)} formulas"}

