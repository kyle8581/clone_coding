import { useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { spreadsheetAPI, sheetAPI, cellAPI } from '@/lib/api';
import { useSpreadsheetStore } from '@/store/useSpreadsheetStore';
import SpreadsheetGrid from '@/components/SpreadsheetGrid';
import Toolbar from '@/components/Toolbar';
import SheetTabs from '@/components/SheetTabs';
import FormulaBar from '@/components/FormulaBar';
import { ArrowLeft } from 'lucide-react';

export default function SpreadsheetPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { setCells, setRowProperties, setColumnProperties, showFormulaBar } = useSpreadsheetStore();

  const { data: spreadsheet, isLoading } = useQuery({
    queryKey: ['spreadsheet', id],
    queryFn: () => spreadsheetAPI.get(Number(id)),
    enabled: !!id,
  });

  const activeSheetId = spreadsheet?.sheets[0]?.id;

  const { data: cells } = useQuery({
    queryKey: ['cells', activeSheetId],
    queryFn: () => cellAPI.getSheetCells(activeSheetId!),
    enabled: !!activeSheetId,
  });

  const { data: rowProperties } = useQuery({
    queryKey: ['rowProperties', activeSheetId],
    queryFn: () => sheetAPI.getRowProperties(activeSheetId!),
    enabled: !!activeSheetId,
  });

  const { data: columnProperties } = useQuery({
    queryKey: ['columnProperties', activeSheetId],
    queryFn: () => sheetAPI.getColumnProperties(activeSheetId!),
    enabled: !!activeSheetId,
  });

  useEffect(() => {
    if (cells) {
      setCells(cells);
    }
  }, [cells, setCells]);

  useEffect(() => {
    if (rowProperties) {
      setRowProperties(rowProperties);
    }
  }, [rowProperties, setRowProperties]);

  useEffect(() => {
    if (columnProperties) {
      setColumnProperties(columnProperties);
    }
  }, [columnProperties, setColumnProperties]);

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-lg">Loading spreadsheet...</div>
      </div>
    );
  }

  if (!spreadsheet) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-lg text-red-600">Spreadsheet not found</div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-screen bg-white">
      {/* Header */}
      <header className="border-b border-gray-200 px-4 py-2 flex items-center gap-4">
        <button
          onClick={() => navigate('/')}
          className="p-2 hover:bg-gray-100 rounded-md transition-colors"
        >
          <ArrowLeft size={20} />
        </button>
        <h1 className="text-xl font-semibold flex-1">{spreadsheet.title}</h1>
      </header>

      {/* Toolbar */}
      <Toolbar spreadsheetId={spreadsheet.id} sheetId={activeSheetId} />

      {/* Formula Bar */}
      {showFormulaBar && <FormulaBar sheetId={activeSheetId} />}

      {/* Spreadsheet Grid */}
      <div className="flex-1 overflow-hidden">
        {activeSheetId && (
          <SpreadsheetGrid
            spreadsheetId={spreadsheet.id}
            sheetId={activeSheetId}
            sheet={spreadsheet.sheets[0]}
          />
        )}
      </div>

      {/* Sheet Tabs */}
      <SheetTabs
        spreadsheetId={spreadsheet.id}
        sheets={spreadsheet.sheets}
        activeSheetId={activeSheetId}
      />
    </div>
  );
}

