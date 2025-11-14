import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { sheetAPI } from '@/lib/api';
import { Plus, X } from 'lucide-react';
import type { Sheet } from '@/types';

interface SheetTabsProps {
  spreadsheetId: number;
  sheets: Sheet[];
  activeSheetId?: number;
}

export default function SheetTabs({ spreadsheetId, sheets, activeSheetId }: SheetTabsProps) {
  const queryClient = useQueryClient();
  const [newSheetName, setNewSheetName] = useState('');
  const [showCreateDialog, setShowCreateDialog] = useState(false);

  const createSheetMutation = useMutation({
    mutationFn: (title: string) => sheetAPI.create(spreadsheetId, title),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['spreadsheet', spreadsheetId] });
      setShowCreateDialog(false);
      setNewSheetName('');
    },
  });

  const deleteSheetMutation = useMutation({
    mutationFn: (sheetId: number) => sheetAPI.delete(sheetId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['spreadsheet', spreadsheetId] });
    },
  });

  return (
    <div className="border-t border-gray-200 bg-white px-4 py-2 flex items-center gap-2 overflow-x-auto">
      {sheets.map((sheet) => (
        <div
          key={sheet.id}
          className={`
            flex items-center gap-2 px-4 py-2 rounded-t border-t-2 cursor-pointer group
            ${sheet.id === activeSheetId 
              ? 'bg-white border-primary-500 font-medium' 
              : 'bg-gray-50 border-transparent hover:bg-gray-100'
            }
          `}
        >
          <span>{sheet.title}</span>
          {sheets.length > 1 && (
            <button
              onClick={(e) => {
                e.stopPropagation();
                if (confirm(`Delete sheet "${sheet.title}"?`)) {
                  deleteSheetMutation.mutate(sheet.id);
                }
              }}
              className="opacity-0 group-hover:opacity-100 hover:text-red-600 transition-opacity"
            >
              <X size={14} />
            </button>
          )}
        </div>
      ))}
      
      <button
        onClick={() => setShowCreateDialog(true)}
        className="p-2 hover:bg-gray-100 rounded transition-colors"
        title="Add sheet"
      >
        <Plus size={18} />
      </button>

      {showCreateDialog && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
            <h3 className="text-lg font-semibold mb-4">Create New Sheet</h3>
            <input
              type="text"
              value={newSheetName}
              onChange={(e) => setNewSheetName(e.target.value)}
              placeholder="Sheet name"
              className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-primary-500 mb-4"
              onKeyPress={(e) => {
                if (e.key === 'Enter') {
                  const title = newSheetName.trim() || `Sheet ${sheets.length + 1}`;
                  createSheetMutation.mutate(title);
                }
              }}
              autoFocus
            />
            <div className="flex gap-3 justify-end">
              <button
                onClick={() => {
                  setShowCreateDialog(false);
                  setNewSheetName('');
                }}
                className="px-4 py-2 text-gray-700 hover:bg-gray-100 rounded transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={() => {
                  const title = newSheetName.trim() || `Sheet ${sheets.length + 1}`;
                  createSheetMutation.mutate(title);
                }}
                disabled={createSheetMutation.isPending}
                className="px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700 transition-colors disabled:opacity-50"
              >
                {createSheetMutation.isPending ? 'Creating...' : 'Create'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

