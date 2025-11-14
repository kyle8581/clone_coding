import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { spreadsheetAPI, authAPI } from '@/lib/api';
import { Plus, FileText, LogOut, Trash2 } from 'lucide-react';
import { format } from 'date-fns';

export default function HomePage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [showCreateDialog, setShowCreateDialog] = useState(false);
  const [newSpreadsheetTitle, setNewSpreadsheetTitle] = useState('');

  const { data: spreadsheets, isLoading } = useQuery({
    queryKey: ['spreadsheets'],
    queryFn: spreadsheetAPI.list,
  });

  const createMutation = useMutation({
    mutationFn: (title: string) => spreadsheetAPI.create(title),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['spreadsheets'] });
      navigate(`/spreadsheet/${data.id}`);
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => spreadsheetAPI.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['spreadsheets'] });
    },
  });

  const handleCreate = () => {
    const title = newSpreadsheetTitle.trim() || 'Untitled Spreadsheet';
    createMutation.mutate(title);
    setShowCreateDialog(false);
    setNewSpreadsheetTitle('');
  };

  const handleLogout = () => {
    authAPI.logout();
    window.location.href = '/login';
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <h1 className="text-2xl font-bold text-gray-900">Spreadsheet</h1>
            <button
              onClick={handleLogout}
              className="flex items-center gap-2 px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-md transition-colors"
            >
              <LogOut size={18} />
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-8">
          <button
            onClick={() => setShowCreateDialog(true)}
            className="flex items-center gap-2 px-6 py-3 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition-colors shadow-sm"
          >
            <Plus size={20} />
            Create New Spreadsheet
          </button>
        </div>

        {/* Spreadsheets Grid */}
        {isLoading ? (
          <div className="text-center py-12">
            <div className="text-gray-600">Loading spreadsheets...</div>
          </div>
        ) : spreadsheets && spreadsheets.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {spreadsheets.map((spreadsheet) => (
              <div
                key={spreadsheet.id}
                className="bg-white border border-gray-200 rounded-lg p-6 hover:shadow-lg transition-shadow cursor-pointer group"
              >
                <div onClick={() => navigate(`/spreadsheet/${spreadsheet.id}`)}>
                  <div className="flex items-start gap-3 mb-4">
                    <div className="p-3 bg-primary-50 rounded-lg">
                      <FileText className="text-primary-600" size={24} />
                    </div>
                    <div className="flex-1 min-w-0">
                      <h3 className="text-lg font-semibold text-gray-900 truncate">
                        {spreadsheet.title}
                      </h3>
                      <p className="text-sm text-gray-500">
                        {spreadsheet.sheets.length} sheet{spreadsheet.sheets.length !== 1 ? 's' : ''}
                      </p>
                    </div>
                  </div>
                  <div className="text-xs text-gray-500">
                    Created {format(new Date(spreadsheet.created_at), 'MMM d, yyyy')}
                  </div>
                </div>
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      if (confirm('Are you sure you want to delete this spreadsheet?')) {
                        deleteMutation.mutate(spreadsheet.id);
                      }
                    }}
                    className="flex items-center gap-2 text-red-600 hover:text-red-700 text-sm opacity-0 group-hover:opacity-100 transition-opacity"
                  >
                    <Trash2 size={16} />
                    Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-12">
            <FileText className="mx-auto text-gray-400 mb-4" size={48} />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No spreadsheets yet</h3>
            <p className="text-gray-600 mb-6">Create your first spreadsheet to get started</p>
            <button
              onClick={() => setShowCreateDialog(true)}
              className="inline-flex items-center gap-2 px-6 py-3 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition-colors"
            >
              <Plus size={20} />
              Create Spreadsheet
            </button>
          </div>
        )}
      </main>

      {/* Create Dialog */}
      {showCreateDialog && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
            <h2 className="text-xl font-semibold mb-4">Create New Spreadsheet</h2>
            <input
              type="text"
              value={newSpreadsheetTitle}
              onChange={(e) => setNewSpreadsheetTitle(e.target.value)}
              placeholder="Spreadsheet title"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500 mb-4"
              onKeyPress={(e) => e.key === 'Enter' && handleCreate()}
              autoFocus
            />
            <div className="flex gap-3 justify-end">
              <button
                onClick={() => {
                  setShowCreateDialog(false);
                  setNewSpreadsheetTitle('');
                }}
                className="px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-md transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleCreate}
                disabled={createMutation.isPending}
                className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition-colors disabled:opacity-50"
              >
                {createMutation.isPending ? 'Creating...' : 'Create'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

