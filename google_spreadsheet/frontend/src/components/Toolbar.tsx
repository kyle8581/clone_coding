import { useState, useEffect } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { cellAPI, operationsAPI } from '@/lib/api';
import { useSpreadsheetStore } from '@/store/useSpreadsheetStore';
import { 
  Bold, Italic, Underline, AlignLeft, AlignCenter, AlignRight,
  AlignVerticalJustifyStart, AlignVerticalJustifyCenter, AlignVerticalJustifyEnd,
  Undo, Redo, Download, Upload, Palette, Strikethrough,
  PaintBucket, WrapText, Eraser
} from 'lucide-react';

interface ToolbarProps {
  spreadsheetId: number;
  sheetId?: number;
}

export default function Toolbar({ spreadsheetId, sheetId }: ToolbarProps) {
  const queryClient = useQueryClient();
  const { 
    selectedCell, 
    selection, 
    getCell, 
    updateCell: updateCellState,
    undo, 
    redo, 
    history, 
    historyIndex 
  } = useSpreadsheetStore();
  const [showColorPicker, setShowColorPicker] = useState(false);
  const [showFillColorPicker, setShowFillColorPicker] = useState(false);

  const currentCell = selectedCell ? getCell(selectedCell.row, selectedCell.column) : null;
  const currentFormat = currentCell?.format ?? {};

  useEffect(() => {
    setShowColorPicker(false);
    setShowFillColorPicker(false);
  }, [selectedCell?.row, selectedCell?.column]);

  const updateCellMutation = useMutation({
    mutationFn: ({ row, column, format }: { row: number; column: number; format: any }) =>
      cellAPI.updateCell(sheetId!, row, column, { format }),
    onSuccess: (data) => {
      updateCellState(data);
      queryClient.invalidateQueries({ queryKey: ['cells', sheetId] });
    },
  });

  const exportMutation = useMutation({
    mutationFn: (format: 'csv' | 'xlsx') => operationsAPI.exportData(sheetId!, format),
    onSuccess: (data, format) => {
      const blob = new Blob([data], {
        type: format === 'csv' ? 'text/csv' : 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `export.${format}`;
      a.click();
      window.URL.revokeObjectURL(url);
    },
  });

  const textColorPalette = [
    '#000000', '#434343', '#666666', '#999999', '#CCCCCC', '#FFFFFF',
    '#EA4335', '#FBBC05', '#34A853', '#4285F4', '#A142F4', '#F1F3F4',
    '#E57373', '#FBC02D', '#81C784', '#64B5F6', '#CE93D8', '#B0BEC5',
  ];
  
  const fillColorPalette = [
    '#FFFFFF', '#F28B82', '#FBBC04', '#FFF475', '#CCFF90', '#A7FFEB',
    '#CBF0F8', '#AECBFA', '#D7AEFB', '#FDCFE8', '#E6C9A8', '#E8EAED',
  ];

  const applyFormat = (formatUpdates: Record<string, any>) => {
    if (!sheetId) return;
    if (!selectedCell && !selection) return;
    
    const targets: Array<{ row: number; column: number }> = [];
    
    if (selection) {
      for (let row = selection.startRow; row <= selection.endRow; row++) {
        for (let column = selection.startColumn; column <= selection.endColumn; column++) {
          targets.push({ row, column });
        }
      }
    } else if (selectedCell) {
      targets.push({ row: selectedCell.row, column: selectedCell.column });
    }
    
    if (targets.length === 0) return;
    
    const updates = targets.map(({ row, column }) => {
      const cell = getCell(row, column);
      let updatedFormat = cell?.format ? { ...cell.format } : {};
      
      if (formatUpdates.__clear) {
        updatedFormat = {};
      } else {
        Object.entries(formatUpdates).forEach(([key, value]) => {
          if (value === null || value === undefined) {
            delete updatedFormat[key];
          } else if (key !== '__clear') {
            updatedFormat[key] = value;
          }
        });
      }
      
      return { row, column, format: updatedFormat };
    });
    
    if (updates.length === 1) {
      const update = updates[0];
      updateCellMutation.mutate({
        row: update.row,
        column: update.column,
        format: update.format,
      });
    } else {
      cellAPI.batchUpdate(sheetId, updates)
        .then((cells) => {
          cells.forEach((cell) => updateCellState(cell));
          queryClient.invalidateQueries({ queryKey: ['cells', sheetId] });
        })
        .catch((error) => {
          console.error('Format update failed', error);
        });
    }
  };

  const numberFormatSetting = currentFormat.numberFormat;
  const currentNumberFormatType =
    typeof numberFormatSetting === 'string'
      ? numberFormatSetting
      : numberFormatSetting?.type;

  const handleNumberFormatChange = (value: string) => {
    switch (value) {
      case 'auto':
        applyFormat({ numberFormat: null });
        break;
      case 'number':
        applyFormat({ numberFormat: { type: 'number', decimals: 2 } });
        break;
      case 'currency':
        applyFormat({ numberFormat: { type: 'currency', currency: 'USD', decimals: 2 } });
        break;
      case 'percent':
        applyFormat({ numberFormat: { type: 'percent', decimals: 2 } });
        break;
      case 'date':
        applyFormat({ numberFormat: { type: 'date' } });
        break;
      default:
        applyFormat({ numberFormat: null });
    }
  };

  const handleImport = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !sheetId) return;

    try {
      await operationsAPI.importData(sheetId, file);
      queryClient.invalidateQueries({ queryKey: ['cells', sheetId] });
    } catch (error) {
      console.error('Import failed:', error);
    }
  };

  return (
    <div className="border-b border-gray-200 bg-white px-4 py-2 flex items-center gap-2 flex-wrap">
      {/* Undo/Redo */}
      <div className="flex gap-1 border-r border-gray-300 pr-2">
        <button
          type="button"
          onClick={() => void undo()}
          className="p-2 hover:bg-gray-100 rounded transition-colors disabled:opacity-60"
          title="Undo (Ctrl+Z)"
          disabled={historyIndex < 0}
        >
          <Undo size={18} />
        </button>
        <button
          type="button"
          onClick={() => void redo()}
          className="p-2 hover:bg-gray-100 rounded transition-colors disabled:opacity-60"
          title="Redo (Ctrl+Y)"
          disabled={historyIndex >= history.length - 1}
        >
          <Redo size={18} />
        </button>
      </div>

      {/* Number Format */}
      <div className="flex items-center gap-2 border-r border-gray-300 pr-2">
        <select
          value={currentNumberFormatType ?? 'auto'}
          onChange={(e) => handleNumberFormatChange(e.target.value)}
          className="px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-primary-500 text-sm"
          disabled={!selectedCell && !selection}
        >
          <option value="auto">Automatic</option>
          <option value="number">Number</option>
          <option value="currency">Currency</option>
          <option value="percent">Percent</option>
          <option value="date">Date</option>
        </select>
      </div>

      {/* Font Size */}
      <div className="flex items-center gap-2 border-r border-gray-300 pr-2">
        <select
          value={currentFormat.fontSize ?? 10}
          onChange={(e) => applyFormat({ fontSize: parseInt(e.target.value, 10) })}
          className="px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-primary-500"
          disabled={!selectedCell && !selection}
        >
          <option value="8">8</option>
          <option value="9">9</option>
          <option value="10">10</option>
          <option value="11">11</option>
          <option value="12">12</option>
          <option value="14">14</option>
          <option value="16">16</option>
          <option value="18">18</option>
          <option value="20">20</option>
          <option value="24">24</option>
        </select>
      </div>

      {/* Text Formatting */}
      <div className="flex gap-1 border-r border-gray-300 pr-2">
        <button
          type="button"
          onClick={() => applyFormat({ bold: currentFormat.bold ? null : true })}
          className={`p-2 hover:bg-gray-100 rounded transition-colors font-bold ${currentFormat.bold ? 'bg-blue-100' : ''}`}
          title="Bold (Ctrl+B)"
          disabled={!selectedCell && !selection}
        >
          <Bold size={18} />
        </button>
        <button
          type="button"
          onClick={() => applyFormat({ italic: currentFormat.italic ? null : true })}
          className={`p-2 hover:bg-gray-100 rounded transition-colors italic ${currentFormat.italic ? 'bg-blue-100' : ''}`}
          title="Italic (Ctrl+I)"
          disabled={!selectedCell && !selection}
        >
          <Italic size={18} />
        </button>
        <button
          type="button"
          onClick={() => applyFormat({ underline: currentFormat.underline ? null : true })}
          className={`p-2 hover:bg-gray-100 rounded transition-colors underline ${currentFormat.underline ? 'bg-blue-100' : ''}`}
          title="Underline (Ctrl+U)"
          disabled={!selectedCell && !selection}
        >
          <Underline size={18} />
        </button>
        <button
          type="button"
          onClick={() => applyFormat({ strikethrough: currentFormat.strikethrough ? null : true })}
          className={`p-2 hover:bg-gray-100 rounded transition-colors ${currentFormat.strikethrough ? 'bg-blue-100' : ''}`}
          title="Strikethrough"
          disabled={!selectedCell && !selection}
        >
          <Strikethrough size={18} />
        </button>
      </div>

      {/* Text Color */}
      <div className="relative border-r border-gray-300 pr-2">
        <button
          type="button"
          onClick={() => setShowColorPicker((prev) => !prev)}
          className="p-2 hover:bg-gray-100 rounded transition-colors"
          title="Text Color"
          disabled={!selectedCell && !selection}
        >
          <Palette size={18} />
        </button>
        {showColorPicker && (
          <div className="absolute top-full left-0 mt-1 bg-white border border-gray-300 rounded shadow-lg p-2 z-50 grid grid-cols-6 gap-1">
            {textColorPalette.map((color) => (
              <button
                type="button"
                key={color}
                onClick={() => {
                  applyFormat({ color });
                  setShowColorPicker(false);
                }}
                className={`w-5 h-5 rounded border hover:scale-110 transition-transform ${currentFormat.color === color ? 'ring-2 ring-blue-500 border-blue-500' : 'border-gray-300'}`}
                style={{ backgroundColor: color }}
              />
            ))}
            <button
              type="button"
              onClick={() => {
                applyFormat({ color: null });
                setShowColorPicker(false);
              }}
              className="col-span-6 mt-1 text-xs text-gray-600 hover:text-gray-900"
            >
              Reset
            </button>
          </div>
        )}
      </div>

      {/* Fill Color */}
      <div className="relative border-r border-gray-300 pr-2">
        <button
          type="button"
          onClick={() => setShowFillColorPicker((prev) => !prev)}
          className="p-2 hover:bg-gray-100 rounded transition-colors"
          title="Fill Color"
          disabled={!selectedCell && !selection}
        >
          <PaintBucket size={18} />
        </button>
        {showFillColorPicker && (
          <div className="absolute top-full left-0 mt-1 bg-white border border-gray-300 rounded shadow-lg p-2 z-50 grid grid-cols-6 gap-1">
            {fillColorPalette.map((color) => (
              <button
                type="button"
                key={color}
                onClick={() => {
                  applyFormat({ backgroundColor: color });
                  setShowFillColorPicker(false);
                }}
                className={`w-5 h-5 rounded border hover:scale-110 transition-transform ${currentFormat.backgroundColor === color ? 'ring-2 ring-blue-500 border-blue-500' : 'border-gray-300'}`}
                style={{ backgroundColor: color }}
              />
            ))}
            <button
              type="button"
              onClick={() => {
                applyFormat({ backgroundColor: null });
                setShowFillColorPicker(false);
              }}
              className="col-span-6 mt-1 text-xs text-gray-600 hover:text-gray-900"
            >
              Reset
            </button>
          </div>
        )}
      </div>

      {/* Horizontal Alignment */}
      <div className="flex gap-1 border-r border-gray-300 pr-2">
        <button
          type="button"
          onClick={() => applyFormat({ horizontalAlignment: currentFormat.horizontalAlignment === 'left' ? null : 'left' })}
          className={`p-2 hover:bg-gray-100 rounded transition-colors ${currentFormat.horizontalAlignment === 'left' ? 'bg-blue-100' : ''}`}
          title="Align Left"
          disabled={!selectedCell && !selection}
        >
          <AlignLeft size={18} />
        </button>
        <button
          type="button"
          onClick={() => applyFormat({ horizontalAlignment: currentFormat.horizontalAlignment === 'center' ? null : 'center' })}
          className={`p-2 hover:bg-gray-100 rounded transition-colors ${currentFormat.horizontalAlignment === 'center' ? 'bg-blue-100' : ''}`}
          title="Align Center"
          disabled={!selectedCell && !selection}
        >
          <AlignCenter size={18} />
        </button>
        <button
          type="button"
          onClick={() => applyFormat({ horizontalAlignment: currentFormat.horizontalAlignment === 'right' ? null : 'right' })}
          className={`p-2 hover:bg-gray-100 rounded transition-colors ${currentFormat.horizontalAlignment === 'right' ? 'bg-blue-100' : ''}`}
          title="Align Right"
          disabled={!selectedCell && !selection}
        >
          <AlignRight size={18} />
        </button>
      </div>

      {/* Vertical Alignment */}
      <div className="flex gap-1 border-r border-gray-300 pr-2">
        <button
          type="button"
          onClick={() => applyFormat({ verticalAlignment: currentFormat.verticalAlignment === 'top' ? null : 'top' })}
          className={`p-2 hover:bg-gray-100 rounded transition-colors ${currentFormat.verticalAlignment === 'top' ? 'bg-blue-100' : ''}`}
          title="Align Top"
          disabled={!selectedCell && !selection}
        >
          <AlignVerticalJustifyStart size={18} />
        </button>
        <button
          type="button"
          onClick={() => applyFormat({ verticalAlignment: currentFormat.verticalAlignment === 'middle' ? null : 'middle' })}
          className={`p-2 hover:bg-gray-100 rounded transition-colors ${currentFormat.verticalAlignment === 'middle' ? 'bg-blue-100' : ''}`}
          title="Align Middle"
          disabled={!selectedCell && !selection}
        >
          <AlignVerticalJustifyCenter size={18} />
        </button>
        <button
          type="button"
          onClick={() => applyFormat({ verticalAlignment: currentFormat.verticalAlignment === 'bottom' ? null : 'bottom' })}
          className={`p-2 hover:bg-gray-100 rounded transition-colors ${currentFormat.verticalAlignment === 'bottom' ? 'bg-blue-100' : ''}`}
          title="Align Bottom"
          disabled={!selectedCell && !selection}
        >
          <AlignVerticalJustifyEnd size={18} />
        </button>
      </div>

      {/* Wrap & Clear */}
      <div className="flex gap-1 border-r border-gray-300 pr-2">
        <button
          type="button"
          onClick={() => applyFormat({ wrapText: currentFormat.wrapText ? null : true })}
          className={`p-2 hover:bg-gray-100 rounded transition-colors ${currentFormat.wrapText ? 'bg-blue-100' : ''}`}
          title="Wrap Text"
          disabled={!selectedCell && !selection}
        >
          <WrapText size={18} />
        </button>
        <button
          type="button"
          onClick={() => applyFormat({ __clear: true })}
          className="p-2 hover:bg-gray-100 rounded transition-colors"
          title="Clear Formatting"
          disabled={!selectedCell && !selection}
        >
          <Eraser size={18} />
        </button>
      </div>

      {/* Import/Export */}
      <div className="flex gap-1 border-r border-gray-300 pr-2">
        <label className="p-2 hover:bg-gray-100 rounded transition-colors cursor-pointer" title="Import">
          <Upload size={18} />
          <input
            type="file"
            accept=".csv,.xlsx,.xls"
            onChange={handleImport}
            className="hidden"
          />
        </label>
        <div className="relative group">
          <button
            className="p-2 hover:bg-gray-100 rounded transition-colors"
            title="Export"
          >
            <Download size={18} />
          </button>
          <div className="absolute top-full left-0 mt-1 bg-white border border-gray-300 rounded shadow-lg hidden group-hover:block z-50">
            <button
              onClick={() => exportMutation.mutate('csv')}
              className="block w-full px-4 py-2 text-left hover:bg-gray-100 whitespace-nowrap"
            >
              Export as CSV
            </button>
            <button
              onClick={() => exportMutation.mutate('xlsx')}
              className="block w-full px-4 py-2 text-left hover:bg-gray-100 whitespace-nowrap"
            >
              Export as Excel
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

