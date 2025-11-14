import { create } from 'zustand';
import { cellAPI } from '@/lib/api';
import type { Cell, CellSelection, ClipboardData, HistoryAction, RowProperty, ColumnProperty } from '@/types';

interface SpreadsheetState {
  // Current data
  cells: Map<string, Cell>;
  selectedCell: { row: number; column: number } | null;
  selection: CellSelection | null;
  editingCell: { row: number; column: number } | null;
  clipboard: ClipboardData | null;
  
  // History
  history: HistoryAction[];
  historyIndex: number;
  
  // Row/Column properties
  rowProperties: Map<number, RowProperty>;
  columnProperties: Map<number, ColumnProperty>;
  
  // UI state
  frozenRows: number;
  frozenColumns: number;
  showGridlines: boolean;
  showFormulaBar: boolean;
  
  // Actions
  setCells: (cells: Cell[]) => void;
  updateCell: (cell: Cell, options?: { skipHistory?: boolean; previousCell?: Cell | null }) => void;
  setSelectedCell: (row: number, column: number) => void;
  setSelection: (selection: CellSelection | null) => void;
  setEditingCell: (row: number | null, column: number | null) => void;
  
  // Clipboard operations
  copy: () => void;
  cut: () => void;
  paste: (sheetId: number) => Promise<void>;
  
  // History operations
  undo: () => Promise<void>;
  redo: () => Promise<void>;
  
  // Row/Column operations
  setRowProperty: (property: RowProperty) => void;
  setColumnProperty: (property: ColumnProperty) => void;
  setRowProperties: (properties: RowProperty[]) => void;
  setColumnProperties: (properties: ColumnProperty[]) => void;
  
  // UI operations
  setFrozenRows: (count: number) => void;
  setFrozenColumns: (count: number) => void;
  toggleGridlines: () => void;
  toggleFormulaBar: () => void;
  
  // Utility
  getCellKey: (row: number, column: number) => string;
  getCell: (row: number, column: number) => Cell | undefined;
  getSelectedCells: () => Cell[];
}

const getCellKey = (row: number, column: number) => `${row}-${column}`;

const cloneCell = (cell?: Cell | null): Cell | null => {
  if (!cell) return null;
  const format = cell.format ? { ...cell.format } : {};
  if (format.borders) {
    format.borders = { ...format.borders };
  }
  return {
    ...cell,
    format,
  };
};

const buildCellUpdatePayload = (cell: Cell | null): Record<string, any> | null => {
  if (!cell) return null;

  const payload: Record<string, any> = {};

  if (cell.formula) {
    payload.formula = cell.formula;
  } else {
    payload.value = cell.value ?? cell.computed_value ?? '';
  }

  payload.format = cell.format ?? {};

  if (cell.note !== undefined) {
    payload.note = cell.note;
  }

  return payload;
};

export const useSpreadsheetStore = create<SpreadsheetState>((set, get) => ({
  // Initial state
  cells: new Map(),
  selectedCell: null,
  selection: null,
  editingCell: null,
  clipboard: null,
  history: [],
  historyIndex: -1,
  rowProperties: new Map(),
  columnProperties: new Map(),
  frozenRows: 0,
  frozenColumns: 0,
  showGridlines: true,
  showFormulaBar: true,
  
  // Actions
  setCells: (cells) => {
    const cellMap = new Map<string, Cell>();
    cells.forEach(cell => {
      cellMap.set(getCellKey(cell.row, cell.column), cell);
    });
    set({ cells: cellMap });
  },
  
  updateCell: (cell, options = {}) => {
    set((state) => {
      const key = getCellKey(cell.row, cell.column);
      const previousCell = options.previousCell ?? state.cells.get(key) ?? null;
      const newCells = new Map(state.cells);
      newCells.set(key, cell);

      if (options.skipHistory) {
        return { cells: newCells };
      }

      const history = state.history.slice(0, state.historyIndex + 1);
      history.push({
        type: 'CELL_UPDATE',
        sheetId: cell.sheet_id,
        row: cell.row,
        column: cell.column,
        previous: cloneCell(previousCell),
        next: cloneCell(cell),
      });

      return {
        cells: newCells,
        history,
        historyIndex: history.length - 1,
      };
    });
  },
  
  setSelectedCell: (row, column) => {
    set({ 
      selectedCell: { row, column },
      selection: null 
    });
  },
  
  setSelection: (selection) => {
    set({ selection });
  },
  
  setEditingCell: (row, column) => {
    set({ editingCell: row !== null && column !== null ? { row, column } : null });
  },
  
  // Clipboard operations
  copy: () => {
    const { selection, selectedCell, cells } = get();
    if (!selection && !selectedCell) return;
    
    const sel = selection || {
      startRow: selectedCell!.row,
      startColumn: selectedCell!.column,
      endRow: selectedCell!.row,
      endColumn: selectedCell!.column,
    };
    
    const selectedCells: Cell[] = [];
    for (let row = sel.startRow; row <= sel.endRow; row++) {
      for (let col = sel.startColumn; col <= sel.endColumn; col++) {
        const cell = cells.get(getCellKey(row, col));
        if (cell) selectedCells.push(cell);
      }
    }
    
    set({ clipboard: { cells: selectedCells, selection: sel } });
  },
  
  cut: () => {
    get().copy();
    // Clear cells would be handled by the component
  },
  
  paste: async (sheetId) => {
    const { clipboard, selectedCell } = get();
    if (!clipboard || !selectedCell) return;
    
    const baseRow = selectedCell.row;
    const baseColumn = selectedCell.column;
    const sourceSelection = clipboard.selection;
    
    const updates = clipboard.cells.map((cell) => {
      const rowOffset = cell.row - sourceSelection.startRow;
      const columnOffset = cell.column - sourceSelection.startColumn;
      const targetRow = baseRow + rowOffset;
      const targetColumn = baseColumn + columnOffset;
      
      const updatePayload: Record<string, any> = {
        row: targetRow,
        column: targetColumn,
      };
      
      if (cell.formula) {
        updatePayload.formula = cell.formula;
      } else if (cell.value !== undefined && cell.value !== null) {
        updatePayload.value = cell.value;
      } else if (cell.computed_value !== undefined && cell.computed_value !== null) {
        updatePayload.value = cell.computed_value;
      }
      
      if (cell.format && Object.keys(cell.format).length > 0) {
        updatePayload.format = cell.format;
      }
      
      if (cell.note !== undefined) {
        updatePayload.note = cell.note;
      }
      
      return updatePayload;
    }).filter((payload) => Object.keys(payload).length > 2); // ensure we have meaningful updates
    
    if (updates.length === 0) return;
    
    try {
      const updatedCells = await cellAPI.batchUpdate(sheetId, updates);
      updatedCells.forEach((updatedCell) => {
        get().updateCell(updatedCell);
      });
    } catch (error) {
      console.error('Paste failed', error);
    }
  },
  
  // History operations
  undo: async () => {
    const { history, historyIndex } = get();
    if (historyIndex < 0) return;
    
    const action = history[historyIndex];
    if (action.type === 'CELL_UPDATE') {
      const key = getCellKey(action.row, action.column);
      try {
        const payload = buildCellUpdatePayload(action.previous);
        if (payload) {
          const updatedCell = await cellAPI.updateCell(action.sheetId, action.row, action.column, payload);
          set((state) => {
            const newCells = new Map(state.cells);
            newCells.set(key, updatedCell);
            return {
              cells: newCells,
              historyIndex: state.historyIndex - 1,
            };
          });
        } else {
          if (action.next) {
            await cellAPI.deleteCell(action.next.id);
          }
          set((state) => {
            const newCells = new Map(state.cells);
            newCells.delete(key);
            return {
              cells: newCells,
              historyIndex: state.historyIndex - 1,
            };
          });
        }
      } catch (error) {
        console.error('Undo failed', error);
      }
    }
  },
  
  redo: async () => {
    const { history, historyIndex } = get();
    if (historyIndex >= history.length - 1) return;
    
    const action = history[historyIndex + 1];
    if (action.type === 'CELL_UPDATE') {
      const key = getCellKey(action.row, action.column);
      try {
        const payload = buildCellUpdatePayload(action.next);
        if (payload) {
          const updatedCell = await cellAPI.updateCell(action.sheetId, action.row, action.column, payload);
          set((state) => {
            const newCells = new Map(state.cells);
            newCells.set(key, updatedCell);
            return {
              cells: newCells,
              historyIndex: state.historyIndex + 1,
            };
          });
        } else {
          if (action.previous) {
            await cellAPI.deleteCell(action.previous.id);
          }
          set((state) => {
            const newCells = new Map(state.cells);
            newCells.delete(key);
            return {
              cells: newCells,
              historyIndex: state.historyIndex + 1,
            };
          });
        }
      } catch (error) {
        console.error('Redo failed', error);
      }
    }
  },
  
  // Row/Column operations
  setRowProperty: (property) => {
    set((state) => {
      const newProps = new Map(state.rowProperties);
      newProps.set(property.row_index, property);
      return { rowProperties: newProps };
    });
  },
  
  setColumnProperty: (property) => {
    set((state) => {
      const newProps = new Map(state.columnProperties);
      newProps.set(property.column_index, property);
      return { columnProperties: newProps };
    });
  },
  
  setRowProperties: (properties) => {
    const propMap = new Map<number, RowProperty>();
    properties.forEach(prop => {
      propMap.set(prop.row_index, prop);
    });
    set({ rowProperties: propMap });
  },
  
  setColumnProperties: (properties) => {
    const propMap = new Map<number, ColumnProperty>();
    properties.forEach(prop => {
      propMap.set(prop.column_index, prop);
    });
    set({ columnProperties: propMap });
  },
  
  // UI operations
  setFrozenRows: (count) => set({ frozenRows: count }),
  setFrozenColumns: (count) => set({ frozenColumns: count }),
  toggleGridlines: () => set((state) => ({ showGridlines: !state.showGridlines })),
  toggleFormulaBar: () => set((state) => ({ showFormulaBar: !state.showFormulaBar })),
  
  // Utility
  getCellKey,
  getCell: (row, column) => get().cells.get(getCellKey(row, column)),
  getSelectedCells: () => {
    const { selection, selectedCell, cells } = get();
    if (!selection && !selectedCell) return [];
    
    const sel = selection || {
      startRow: selectedCell!.row,
      startColumn: selectedCell!.column,
      endRow: selectedCell!.row,
      endColumn: selectedCell!.column,
    };
    
    const selectedCells: Cell[] = [];
    for (let row = sel.startRow; row <= sel.endRow; row++) {
      for (let col = sel.startColumn; col <= sel.endColumn; col++) {
        const cell = cells.get(getCellKey(row, col));
        if (cell) selectedCells.push(cell);
      }
    }
    
    return selectedCells;
  },
}));

