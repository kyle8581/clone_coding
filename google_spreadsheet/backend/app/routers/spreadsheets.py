from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, Spreadsheet, Sheet, SpreadsheetPermission, PermissionLevel
from app.schemas import (
    SpreadsheetCreate, SpreadsheetUpdate, Spreadsheet as SpreadsheetSchema,
    PermissionCreate, Permission as PermissionSchema
)
from app.auth import get_current_user

router = APIRouter(prefix="/api/spreadsheets", tags=["spreadsheets"])


def check_spreadsheet_permission(
    spreadsheet_id: int, 
    user: User, 
    db: Session, 
    required_level: PermissionLevel = PermissionLevel.VIEWER
) -> Spreadsheet:
    """Check if user has permission to access spreadsheet"""
    spreadsheet = db.query(Spreadsheet).filter(Spreadsheet.id == spreadsheet_id).first()
    if not spreadsheet:
        raise HTTPException(status_code=404, detail="Spreadsheet not found")
    
    # Owner has all permissions
    if spreadsheet.owner_id == user.id:
        return spreadsheet
    
    # Check explicit permissions
    permission = db.query(SpreadsheetPermission).filter(
        SpreadsheetPermission.spreadsheet_id == spreadsheet_id,
        SpreadsheetPermission.user_id == user.id
    ).first()
    
    if not permission:
        raise HTTPException(status_code=403, detail="Permission denied")
    
    # Check permission level
    levels = {
        PermissionLevel.VIEWER: 1,
        PermissionLevel.EDITOR: 2,
        PermissionLevel.OWNER: 3
    }
    
    if levels[permission.permission_level] < levels[required_level]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    return spreadsheet


@router.post("/", response_model=SpreadsheetSchema)
def create_spreadsheet(
    spreadsheet: SpreadsheetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new spreadsheet"""
    db_spreadsheet = Spreadsheet(
        title=spreadsheet.title,
        owner_id=current_user.id
    )
    db.add(db_spreadsheet)
    db.commit()
    db.refresh(db_spreadsheet)
    
    # Create default sheet
    default_sheet = Sheet(
        spreadsheet_id=db_spreadsheet.id,
        title="Sheet1",
        position=0
    )
    db.add(default_sheet)
    db.commit()
    db.refresh(db_spreadsheet)
    
    return db_spreadsheet


@router.get("/", response_model=List[SpreadsheetSchema])
def list_spreadsheets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all spreadsheets accessible to the current user"""
    # Get owned spreadsheets
    owned = db.query(Spreadsheet).filter(Spreadsheet.owner_id == current_user.id).all()
    
    # Get shared spreadsheets
    permissions = db.query(SpreadsheetPermission).filter(
        SpreadsheetPermission.user_id == current_user.id
    ).all()
    
    shared_ids = [p.spreadsheet_id for p in permissions]
    shared = db.query(Spreadsheet).filter(Spreadsheet.id.in_(shared_ids)).all() if shared_ids else []
    
    # Combine and return
    all_spreadsheets = owned + shared
    return all_spreadsheets


@router.get("/{spreadsheet_id}", response_model=SpreadsheetSchema)
def get_spreadsheet(
    spreadsheet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific spreadsheet"""
    spreadsheet = check_spreadsheet_permission(spreadsheet_id, current_user, db, PermissionLevel.VIEWER)
    return spreadsheet


@router.put("/{spreadsheet_id}", response_model=SpreadsheetSchema)
def update_spreadsheet(
    spreadsheet_id: int,
    spreadsheet_update: SpreadsheetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a spreadsheet"""
    spreadsheet = check_spreadsheet_permission(spreadsheet_id, current_user, db, PermissionLevel.EDITOR)
    
    if spreadsheet_update.title is not None:
        spreadsheet.title = spreadsheet_update.title
    
    db.commit()
    db.refresh(spreadsheet)
    return spreadsheet


@router.delete("/{spreadsheet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_spreadsheet(
    spreadsheet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a spreadsheet"""
    spreadsheet = db.query(Spreadsheet).filter(Spreadsheet.id == spreadsheet_id).first()
    if not spreadsheet:
        raise HTTPException(status_code=404, detail="Spreadsheet not found")
    
    # Only owner can delete
    if spreadsheet.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only owner can delete spreadsheet")
    
    db.delete(spreadsheet)
    db.commit()
    return None


@router.post("/{spreadsheet_id}/permissions", response_model=PermissionSchema)
def add_permission(
    spreadsheet_id: int,
    permission: PermissionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Share spreadsheet with another user"""
    spreadsheet = db.query(Spreadsheet).filter(Spreadsheet.id == spreadsheet_id).first()
    if not spreadsheet:
        raise HTTPException(status_code=404, detail="Spreadsheet not found")
    
    # Only owner can add permissions
    if spreadsheet.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only owner can share spreadsheet")
    
    # Find user by email
    target_user = db.query(User).filter(User.email == permission.user_email).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if permission already exists
    existing = db.query(SpreadsheetPermission).filter(
        SpreadsheetPermission.spreadsheet_id == spreadsheet_id,
        SpreadsheetPermission.user_id == target_user.id
    ).first()
    
    if existing:
        # Update existing permission
        existing.permission_level = permission.permission_level
        db.commit()
        db.refresh(existing)
        return existing
    
    # Create new permission
    db_permission = SpreadsheetPermission(
        spreadsheet_id=spreadsheet_id,
        user_id=target_user.id,
        permission_level=permission.permission_level
    )
    db.add(db_permission)
    db.commit()
    db.refresh(db_permission)
    return db_permission


@router.get("/{spreadsheet_id}/permissions", response_model=List[PermissionSchema])
def list_permissions(
    spreadsheet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all permissions for a spreadsheet"""
    check_spreadsheet_permission(spreadsheet_id, current_user, db, PermissionLevel.VIEWER)
    
    permissions = db.query(SpreadsheetPermission).filter(
        SpreadsheetPermission.spreadsheet_id == spreadsheet_id
    ).all()
    
    return permissions


@router.delete("/{spreadsheet_id}/permissions/{permission_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_permission(
    spreadsheet_id: int,
    permission_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove a permission"""
    spreadsheet = db.query(Spreadsheet).filter(Spreadsheet.id == spreadsheet_id).first()
    if not spreadsheet:
        raise HTTPException(status_code=404, detail="Spreadsheet not found")
    
    # Only owner can remove permissions
    if spreadsheet.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only owner can remove permissions")
    
    permission = db.query(SpreadsheetPermission).filter(
        SpreadsheetPermission.id == permission_id,
        SpreadsheetPermission.spreadsheet_id == spreadsheet_id
    ).first()
    
    if not permission:
        raise HTTPException(status_code=404, detail="Permission not found")
    
    db.delete(permission)
    db.commit()
    return None

