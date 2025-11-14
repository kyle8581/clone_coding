import { useState, useEffect } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { cellAPI } from '@/lib/api';
import { useSpreadsheetStore } from '@/store/useSpreadsheetStore';
import { getCellReference } from '@/lib/utils';

interface FormulaBarProps {
  sheetId?: number;
}

export default function FormulaBar({ sheetId }: FormulaBarProps) {
  const queryClient = useQueryClient();
  const { selectedCell, getCell, updateCell } = useSpreadsheetStore();
  const [formulaValue, setFormulaValue] = useState('');

  const cell = selectedCell ? getCell(selectedCell.row, selectedCell.column) : null;

  useEffect(() => {
    if (cell) {
      setFormulaValue(cell.formula || cell.value || '');
    } else {
      setFormulaValue('');
    }
  }, [cell]);

  const updateCellMutation = useMutation({
    mutationFn: ({ row, column, data }: { row: number; column: number; data: any }) =>
      cellAPI.updateCell(sheetId!, row, column, data),
    onSuccess: (data) => {
      updateCell(data);
      queryClient.invalidateQueries({ queryKey: ['cells', sheetId] });
    },
  });

  const handleSubmit = () => {
    if (!selectedCell || !sheetId) return;

    if (formulaValue.startsWith('=')) {
      updateCellMutation.mutate({
        row: selectedCell.row,
        column: selectedCell.column,
        data: { formula: formulaValue },
      });
    } else {
      updateCellMutation.mutate({
        row: selectedCell.row,
        column: selectedCell.column,
        data: { value: formulaValue },
      });
    }
  };

  return (
    <div className="border-b border-gray-200 bg-white px-4 py-2 flex items-center gap-3">
      <div className="font-medium text-sm text-gray-700 w-16">
        {selectedCell ? getCellReference(selectedCell.row, selectedCell.column) : ''}
      </div>
      <div className="flex-1">
        <input
          type="text"
          value={formulaValue}
          onChange={(e) => setFormulaValue(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              handleSubmit();
            }
          }}
          onBlur={handleSubmit}
          placeholder="Enter value or formula (e.g., =SUM(A1:A10))"
          className="w-full px-3 py-1 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-primary-500"
        />
      </div>
    </div>
  );
}

