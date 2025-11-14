import { useRef, useState, useCallback, useEffect } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { cellAPI, sheetAPI } from '@/lib/api';
import { useSpreadsheetStore } from '@/store/useSpreadsheetStore';
import { columnNumberToLetter, getCellStyles, getCellReference } from '@/lib/utils';
import type { Sheet, Cell as CellType } from '@/types';

interface SpreadsheetGridProps {
  spreadsheetId: number;
  sheetId: number;
  sheet: Sheet;
}

export default function SpreadsheetGrid({ spreadsheetId, sheetId, sheet }: SpreadsheetGridProps) {
  const gridRef = useRef<HTMLDivElement>(null);
  const [resizingColumn, setResizingColumn] = useState<number | null>(null);
  const [resizingRow, setResizingRow] = useState<number | null>(null);
  const [contextMenu, setContextMenu] = useState<{ x: number; y: number; row: number; column: number } | null>(null);
  const [draggingFill, setDraggingFill] = useState<{ startRow: number; startColumn: number } | null>(null);
  const [fillSelection, setFillSelection] = useState<{ endRow: number; endColumn: number } | null>(null);
  const [editorValue, setEditorValue] = useState('');
  const [initialEditorValue, setInitialEditorValue] = useState('');
  const isSelectingRange = useRef(false);
  const selectionStartRef = useRef<{ row: number; column: number } | null>(null);
  
  const queryClient = useQueryClient();
  
  const {
    cells,
    selectedCell,
    selection,
    editingCell,
    rowProperties,
    columnProperties,
    setSelectedCell,
    setEditingCell,
    setSelection,
    updateCell,
    getCellKey,
    copy,
    paste,
  } = useSpreadsheetStore();

  useEffect(() => {
    if (editingCell) {
      const key = getCellKey(editingCell.row, editingCell.column);
      const editingCellData = cells.get(key);
      const value =
        editingCellData?.formula ??
        editingCellData?.value ??
        editingCellData?.computed_value ??
        '';
      setEditorValue(value);
      setInitialEditorValue(value);
    } else {
      setEditorValue('');
      setInitialEditorValue('');
    }
  }, [editingCell, cells, getCellKey]);

  useEffect(() => {
    const handleGlobalMouseUp = () => {
      if (isSelectingRange.current) {
        isSelectingRange.current = false;
        selectionStartRef.current = null;
      }
    };
    document.addEventListener('mouseup', handleGlobalMouseUp);
    return () => document.removeEventListener('mouseup', handleGlobalMouseUp);
  }, []);

  const updateCellMutation = useMutation({
    mutationFn: ({ row, column, data }: { row: number; column: number; data: any }) =>
      cellAPI.updateCell(sheetId, row, column, data),
    onSuccess: (data) => {
      updateCell(data);
      queryClient.invalidateQueries({ queryKey: ['cells', sheetId] });
    },
  });

  const updateRowPropertyMutation = useMutation({
    mutationFn: ({ rowIndex, height }: { rowIndex: number; height: number }) =>
      sheetAPI.updateRowProperty(sheetId, rowIndex, height),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['rowProperties', sheetId] });
    },
  });

  const updateColumnPropertyMutation = useMutation({
    mutationFn: ({ columnIndex, width }: { columnIndex: number; width: number }) =>
      sheetAPI.updateColumnProperty(sheetId, columnIndex, width),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['columnProperties', sheetId] });
    },
  });

  const handleCellClick = (row: number, column: number, event: React.MouseEvent) => {
    if (event.button !== 0) return;
    if (isSelectingRange.current) return;
    if (!event.shiftKey) {
      setSelectedCell(row, column);
      setEditingCell(null, null);
    }
    setContextMenu(null);
  };

  const handleCellDoubleClick = (row: number, column: number) => {
    setEditingCell(row, column);
  };

  const handleCellChange = (row: number, column: number, value: string) => {
    if (value.startsWith('=')) {
      updateCellMutation.mutate({
        row,
        column,
        data: { formula: value },
      });
    } else {
      updateCellMutation.mutate({
        row,
        column,
        data: { value },
      });
    }
  };

  const commitEdit = useCallback(
    (row: number, column: number, value: string, options: { moveDown?: boolean } = {}) => {
      handleCellChange(row, column, value);
      setEditingCell(null, null);
      setEditorValue('');
      setInitialEditorValue('');

      if (options.moveDown && row < sheet.row_count) {
        setSelectedCell(row + 1, column);
      }
    },
    [handleCellChange, setEditingCell, setSelectedCell, sheet.row_count]
  );

  const handleKeyDown = useCallback((e: KeyboardEvent) => {
    if (!selectedCell) return;

    const { row, column } = selectedCell;

    // Navigation
    if (!editingCell) {
      switch (e.key) {
        case 'ArrowUp':
          e.preventDefault();
          if (row > 1) setSelectedCell(row - 1, column);
          break;
        case 'ArrowDown':
          e.preventDefault();
          if (row < sheet.row_count) setSelectedCell(row + 1, column);
          break;
        case 'ArrowLeft':
          e.preventDefault();
          if (column > 1) setSelectedCell(row, column - 1);
          break;
        case 'ArrowRight':
          e.preventDefault();
          if (column < sheet.column_count) setSelectedCell(row, column + 1);
          break;
        case 'Enter':
          e.preventDefault();
          setEditingCell(row, column);
          break;
        case 'Tab':
          e.preventDefault();
          if (e.shiftKey) {
            if (column > 1) {
              setSelectedCell(row, column - 1);
            }
          } else {
            if (column < sheet.column_count) {
              setSelectedCell(row, column + 1);
            }
          }
          break;
        case 'Delete':
        case 'Backspace':
          e.preventDefault();
          updateCellMutation.mutate({
            row,
            column,
            data: { value: '' },
          });
          break;
        case 'c':
          if (e.metaKey || e.ctrlKey) {
            e.preventDefault();
            copy();
          }
          break;
        case 'v':
          if (e.metaKey || e.ctrlKey) {
            e.preventDefault();
            void paste(sheetId);
          }
          break;
        case 'v':
          if (e.metaKey || e.ctrlKey) {
            e.preventDefault();
            void paste(sheetId);
          }
          break;
      }
    } else {
      // In edit mode
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        setEditingCell(null, null);
        if (row < sheet.row_count) setSelectedCell(row + 1, column);
      } else if (e.key === 'Escape') {
        e.preventDefault();
        setEditingCell(null, null);
      }
    }
  }, [selectedCell, editingCell, sheet, setSelectedCell, setEditingCell, copy, updateCellMutation]);

  useEffect(() => {
    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [handleKeyDown]);

  const handleContextMenu = (e: React.MouseEvent, row: number, column: number) => {
    e.preventDefault();
    setSelectedCell(row, column);
    setSelection({
      startRow: row,
      startColumn: column,
      endRow: row,
      endColumn: column,
    });
    setContextMenu({ x: e.clientX, y: e.clientY, row, column });
  };

  const getDisplayValue = (cell?: CellType) => {
    if (!cell) return '';
    const format = cell.format ?? {};
    const numberFormatSetting = format.numberFormat;

    let baseValue: any =
      cell.formula ? cell.computed_value : cell.value ?? cell.computed_value;

    if (baseValue === null || baseValue === undefined || baseValue === '') {
      return '';
    }

    if (typeof baseValue === 'string' && baseValue.startsWith('#')) {
      return baseValue;
    }

    const normalizedNumberFormat =
      typeof numberFormatSetting === 'string'
        ? { type: numberFormatSetting }
        : numberFormatSetting;

    if (normalizedNumberFormat && normalizedNumberFormat.type && normalizedNumberFormat.type !== 'auto') {
      const numericValue =
        typeof baseValue === 'number' ? baseValue : Number(baseValue);

      if (Number.isFinite(numericValue)) {
        const decimals = normalizedNumberFormat.decimals ?? 2;
        switch (normalizedNumberFormat.type) {
          case 'number':
            return new Intl.NumberFormat('en-US', {
              minimumFractionDigits: decimals,
              maximumFractionDigits: decimals,
            }).format(numericValue);
          case 'currency':
            return new Intl.NumberFormat('en-US', {
              style: 'currency',
              currency: normalizedNumberFormat.currency || 'USD',
              minimumFractionDigits: decimals,
              maximumFractionDigits: decimals,
            }).format(numericValue);
          case 'percent':
            return new Intl.NumberFormat('en-US', {
              style: 'percent',
              minimumFractionDigits: decimals,
              maximumFractionDigits: decimals,
            }).format(numericValue);
          case 'date': {
            const date = new Date(baseValue);
            if (!Number.isNaN(date.getTime())) {
              return date.toLocaleDateString();
            }
            break;
          }
          default:
            break;
        }
      }
    }

    return String(baseValue);
  };

  const handleCellMouseDown = (
    row: number,
    column: number,
    event: React.MouseEvent<HTMLDivElement>
  ) => {
    if (event.button !== 0) return;
    setContextMenu(null);

    if (event.shiftKey && selectedCell) {
      const anchor = selection
        ? { row: selection.startRow, column: selection.startColumn }
        : selectedCell;
      setSelection({
        startRow: Math.min(anchor.row, row),
        startColumn: Math.min(anchor.column, column),
        endRow: Math.max(anchor.row, row),
        endColumn: Math.max(anchor.column, column),
      });
      return;
    }

    isSelectingRange.current = true;
    selectionStartRef.current = { row, column };
    setSelectedCell(row, column);
    setEditingCell(null, null);
    setSelection({
      startRow: row,
      startColumn: column,
      endRow: row,
      endColumn: column,
    });
    setFillSelection(null);
  };

  const handleCellMouseEnter = (row: number, column: number) => {
    if (draggingFill) {
      setFillSelection({ endRow: row, endColumn: column });
      return;
    }

    if (isSelectingRange.current && selectionStartRef.current) {
      const start = selectionStartRef.current;
      setSelection({
        startRow: Math.min(start.row, row),
        startColumn: Math.min(start.column, column),
        endRow: Math.max(start.row, row),
        endColumn: Math.max(start.column, column),
      });
    }
  };

  const renderCell = (row: number, column: number) => {
    const cell = cells.get(getCellKey(row, column));
    const isSelected = selectedCell?.row === row && selectedCell?.column === column;
    const isEditing = editingCell?.row === row && editingCell?.column === column;
    const isInSelection = selection &&
      row >= selection.startRow &&
      row <= selection.endRow &&
      column >= selection.startColumn &&
      column <= selection.endColumn;

    const isInFillSelection = draggingFill && fillSelection &&
      row >= Math.min(draggingFill.startRow, fillSelection.endRow) &&
      row <= Math.max(draggingFill.startRow, fillSelection.endRow) &&
      column >= Math.min(draggingFill.startColumn, fillSelection.endColumn) &&
      column <= Math.max(draggingFill.startColumn, fillSelection.endColumn);

    const displayValue = getDisplayValue(cell);
    const cellStyles = cell?.format ? getCellStyles(cell.format) : {};

    const columnWidth = columnProperties.get(column)?.width || 100;
    const rowHeight = rowProperties.get(row)?.height || 21;

    return (
      <div
        key={`${row}-${column}`}
        className={`
          relative border-r border-b border-gray-200 overflow-hidden
          ${isSelected ? 'cell-selected' : ''}
          ${isEditing ? 'cell-editing' : ''}
          ${isInSelection && !isSelected ? 'bg-blue-50' : ''}
          ${isInFillSelection ? 'bg-green-50 border-green-400' : ''}
        `}
        style={{
          width: `${columnWidth}px`,
          height: `${rowHeight}px`,
          minWidth: `${columnWidth}px`,
          minHeight: `${rowHeight}px`,
          ...cellStyles,
        }}
        onMouseDown={(e) => handleCellMouseDown(row, column, e)}
        onClick={(e) => handleCellClick(row, column, e)}
        onDoubleClick={() => handleCellDoubleClick(row, column)}
        onContextMenu={(e) => handleContextMenu(e, row, column)}
        onMouseEnter={() => handleCellMouseEnter(row, column)}
      >
        {isEditing ? (
          <input
            type="text"
            value={editorValue}
            className="w-full h-full px-2 outline-none"
            style={cellStyles}
            autoFocus
            onChange={(e) => setEditorValue(e.target.value)}
            onBlur={() => commitEdit(row, column, editorValue)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                commitEdit(row, column, editorValue, { moveDown: true });
              } else if (e.key === 'Escape') {
                e.preventDefault();
                setEditorValue(initialEditorValue);
                setEditingCell(null, null);
              }
            }}
          />
        ) : (
          <div className="px-2 h-full w-full" style={cellStyles}>
            {cell?.formula ? (
              <span className="text-gray-600">{displayValue}</span>
            ) : (
              displayValue
            )}
          </div>
        )}
        
        {/* Fill Handle */}
        {isSelected && !isEditing && (
          <div
            className="absolute bottom-0 right-0 w-2 h-2 bg-blue-600 cursor-crosshair z-10"
            style={{ transform: 'translate(50%, 50%)' }}
            onMouseDown={(e) => {
              e.stopPropagation();
              setDraggingFill({ startRow: row, startColumn: column });
              setFillSelection({ endRow: row, endColumn: column });
            }}
          />
        )}
      </div>
    );
  };

  const renderColumnHeader = (column: number) => {
    const columnWidth = columnProperties.get(column)?.width || 100;
    
    return (
      <div
        key={`col-${column}`}
        className="bg-gray-100 border-r border-b border-gray-300 font-medium text-center flex items-center justify-center relative select-none"
        style={{ width: `${columnWidth}px`, minWidth: `${columnWidth}px`, height: '25px' }}
      >
        {columnNumberToLetter(column)}
        <div
          className="absolute right-0 top-0 bottom-0 w-1 cursor-col-resize hover:bg-blue-400 z-10"
          onMouseDown={(e) => {
            e.preventDefault();
            setResizingColumn(column);
          }}
        />
      </div>
    );
  };

  const renderRowHeader = (row: number) => {
    const rowHeight = rowProperties.get(row)?.height || 21;
    
    return (
      <div
        key={`row-${row}`}
        className="bg-gray-100 border-r border-b border-gray-300 font-medium text-center flex items-center justify-center relative select-none"
        style={{ width: '50px', minWidth: '50px', height: `${rowHeight}px`, minHeight: `${rowHeight}px` }}
      >
        {row}
        <div
          className="absolute bottom-0 left-0 right-0 h-1 cursor-row-resize hover:bg-blue-400 z-10"
          onMouseDown={(e) => {
            e.preventDefault();
            setResizingRow(row);
          }}
        />
      </div>
    );
  };

  useEffect(() => {
    if (resizingColumn === null) return;

    const handleMouseMove = (e: MouseEvent) => {
      const rect = gridRef.current?.getBoundingClientRect();
      if (!rect) return;

      const currentProp = columnProperties.get(resizingColumn);
      const currentWidth = currentProp?.width || 100;
      
      // Calculate new width based on mouse movement
      const newWidth = Math.max(50, currentWidth + e.movementX);
      
      // Update immediately in store for smooth UI
      const updatedProp = {
        id: currentProp?.id || 0,
        sheet_id: sheetId,
        column_index: resizingColumn,
        width: newWidth,
        hidden: false,
      };
      
      useSpreadsheetStore.getState().setColumnProperty(updatedProp);
    };

    const handleMouseUp = () => {
      const currentProp = columnProperties.get(resizingColumn!);
      if (currentProp) {
        updateColumnPropertyMutation.mutate({
          columnIndex: resizingColumn!,
          width: currentProp.width,
        });
      }
      setResizingColumn(null);
    };

    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);

    return () => {
      document.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseup', handleMouseUp);
    };
  }, [resizingColumn, columnProperties, sheetId, updateColumnPropertyMutation]);

  useEffect(() => {
    if (resizingRow === null) return;

    const handleMouseMove = (e: MouseEvent) => {
      const currentProp = rowProperties.get(resizingRow);
      const currentHeight = currentProp?.height || 21;
      
      const newHeight = Math.max(21, currentHeight + e.movementY);
      
      const updatedProp = {
        id: currentProp?.id || 0,
        sheet_id: sheetId,
        row_index: resizingRow,
        height: newHeight,
        hidden: false,
      };
      
      useSpreadsheetStore.getState().setRowProperty(updatedProp);
    };

    const handleMouseUp = () => {
      const currentProp = rowProperties.get(resizingRow!);
      if (currentProp) {
        updateRowPropertyMutation.mutate({
          rowIndex: resizingRow!,
          height: currentProp.height,
        });
      }
      setResizingRow(null);
    };

    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);

    return () => {
      document.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseup', handleMouseUp);
    };
  }, [resizingRow, rowProperties, sheetId, updateRowPropertyMutation]);

  // Handle fill drag end
  useEffect(() => {
    if (!draggingFill || !fillSelection) return;

    const handleMouseUp = async () => {
      if (!draggingFill || !fillSelection) return;
      
      const sourceCell = cells.get(getCellKey(draggingFill.startRow, draggingFill.startColumn));
      if (!sourceCell) {
        setDraggingFill(null);
        setFillSelection(null);
        return;
      }

      // Determine fill range
      const minRow = Math.min(draggingFill.startRow, fillSelection.endRow);
      const maxRow = Math.max(draggingFill.startRow, fillSelection.endRow);
      const minCol = Math.min(draggingFill.startColumn, fillSelection.endColumn);
      const maxCol = Math.max(draggingFill.startColumn, fillSelection.endColumn);

      // Fill cells
      const cellsToUpdate = [];
      for (let row = minRow; row <= maxRow; row++) {
        for (let col = minCol; col <= maxCol; col++) {
          // Skip the source cell
          if (row === draggingFill.startRow && col === draggingFill.startColumn) continue;

          // Copy value and formula
          cellsToUpdate.push({
            row,
            column: col,
            value: sourceCell.value,
            formula: sourceCell.formula,
            format: sourceCell.format,
          });
        }
      }

      // Batch update cells
      for (const cellData of cellsToUpdate) {
        await updateCellMutation.mutateAsync({
          row: cellData.row,
          column: cellData.column,
          data: {
            value: cellData.value,
            formula: cellData.formula,
            format: cellData.format,
          },
        });
      }

      setDraggingFill(null);
      setFillSelection(null);
    };

    document.addEventListener('mouseup', handleMouseUp);

    return () => {
      document.removeEventListener('mouseup', handleMouseUp);
    };
  }, [draggingFill, fillSelection, cells, getCellKey, updateCellMutation]);

  return (
    <div ref={gridRef} className="h-full overflow-auto relative" onClick={() => setContextMenu(null)}>
      <div className="inline-block">
        {/* Corner cell */}
        <div className="sticky top-0 left-0 z-30 bg-gray-100 border-r border-b border-gray-300" style={{ width: '50px', height: '25px' }} />
        
        {/* Column headers */}
        <div className="sticky top-0 z-20 flex" style={{ marginLeft: '50px' }}>
          {Array.from({ length: sheet.column_count }, (_, i) => renderColumnHeader(i + 1))}
        </div>

        {/* Rows */}
        {Array.from({ length: sheet.row_count }, (_, rowIndex) => {
          const row = rowIndex + 1;
          return (
            <div key={`row-${row}`} className="flex">
              {/* Row header */}
              <div className="sticky left-0 z-10">
                {renderRowHeader(row)}
              </div>
              
              {/* Cells */}
              {Array.from({ length: sheet.column_count }, (_, colIndex) => {
                const column = colIndex + 1;
                return renderCell(row, column);
              })}
            </div>
          );
        })}
      </div>

      {/* Context Menu */}
      {contextMenu && (
        <div
          className="context-menu"
          style={{ top: contextMenu.y, left: contextMenu.x }}
          onClick={(e) => e.stopPropagation()}
        >
          <div className="context-menu-item" onClick={copy}>Copy</div>
          <div className="context-menu-item" onClick={paste}>Paste</div>
          <div className="context-menu-separator" />
          <div className="context-menu-item" onClick={() => {
            updateCellMutation.mutate({
              row: contextMenu.row,
              column: contextMenu.column,
              data: { value: '' },
            });
            setContextMenu(null);
          }}>Clear</div>
        </div>
      )}
    </div>
  );
}

