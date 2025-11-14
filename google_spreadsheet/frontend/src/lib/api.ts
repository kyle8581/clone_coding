import axios from 'axios';
import type { 
  User, 
  Spreadsheet, 
  Sheet, 
  Cell,
  RowProperty,
  ColumnProperty,
  Chart,
  ConditionalFormat,
  NamedRange,
  Permission
} from '@/types';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth API
export const authAPI = {
  register: async (email: string, username: string, password: string) => {
    const response = await api.post<User>('/api/auth/register', { email, username, password });
    return response.data;
  },
  
  login: async (email: string, password: string) => {
    const response = await api.post<{ access_token: string; token_type: string }>('/api/auth/login', {
      email,
      password,
    });
    localStorage.setItem('token', response.data.access_token);
    return response.data;
  },
  
  logout: () => {
    localStorage.removeItem('token');
  },
  
  getCurrentUser: async () => {
    const response = await api.get<User>('/api/auth/me');
    return response.data;
  },
};

// Spreadsheet API
export const spreadsheetAPI = {
  list: async () => {
    const response = await api.get<Spreadsheet[]>('/api/spreadsheets/');
    return response.data;
  },
  
  get: async (id: number) => {
    const response = await api.get<Spreadsheet>(`/api/spreadsheets/${id}`);
    return response.data;
  },
  
  create: async (title: string = 'Untitled Spreadsheet') => {
    const response = await api.post<Spreadsheet>('/api/spreadsheets/', { title });
    return response.data;
  },
  
  update: async (id: number, title: string) => {
    const response = await api.put<Spreadsheet>(`/api/spreadsheets/${id}`, { title });
    return response.data;
  },
  
  delete: async (id: number) => {
    await api.delete(`/api/spreadsheets/${id}`);
  },
  
  addPermission: async (spreadsheetId: number, userEmail: string, permissionLevel: string) => {
    const response = await api.post<Permission>(`/api/spreadsheets/${spreadsheetId}/permissions`, {
      user_email: userEmail,
      permission_level: permissionLevel,
    });
    return response.data;
  },
  
  listPermissions: async (spreadsheetId: number) => {
    const response = await api.get<Permission[]>(`/api/spreadsheets/${spreadsheetId}/permissions`);
    return response.data;
  },
  
  removePermission: async (spreadsheetId: number, permissionId: number) => {
    await api.delete(`/api/spreadsheets/${spreadsheetId}/permissions/${permissionId}`);
  },
};

// Sheet API
export const sheetAPI = {
  create: async (spreadsheetId: number, title: string = 'Sheet1') => {
    const response = await api.post<Sheet>(`/api/sheets/spreadsheet/${spreadsheetId}`, {
      title,
      row_count: 1000,
      column_count: 26,
    });
    return response.data;
  },
  
  get: async (sheetId: number) => {
    const response = await api.get<Sheet>(`/api/sheets/${sheetId}`);
    return response.data;
  },
  
  update: async (sheetId: number, data: Partial<Sheet>) => {
    const response = await api.put<Sheet>(`/api/sheets/${sheetId}`, data);
    return response.data;
  },
  
  delete: async (sheetId: number) => {
    await api.delete(`/api/sheets/${sheetId}`);
  },
  
  updateRowProperty: async (sheetId: number, rowIndex: number, height?: number, hidden?: boolean) => {
    const response = await api.put<RowProperty>(`/api/sheets/${sheetId}/row-properties`, {
      row_index: rowIndex,
      height,
      hidden,
    });
    return response.data;
  },
  
  updateColumnProperty: async (sheetId: number, columnIndex: number, width?: number, hidden?: boolean) => {
    const response = await api.put<ColumnProperty>(`/api/sheets/${sheetId}/column-properties`, {
      column_index: columnIndex,
      width,
      hidden,
    });
    return response.data;
  },
  
  getRowProperties: async (sheetId: number) => {
    const response = await api.get<RowProperty[]>(`/api/sheets/${sheetId}/row-properties`);
    return response.data;
  },
  
  getColumnProperties: async (sheetId: number) => {
    const response = await api.get<ColumnProperty[]>(`/api/sheets/${sheetId}/column-properties`);
    return response.data;
  },
};

// Cell API
export const cellAPI = {
  getSheetCells: async (sheetId: number) => {
    const response = await api.get<Cell[]>(`/api/cells/sheet/${sheetId}`);
    return response.data;
  },
  
  getCell: async (cellId: number) => {
    const response = await api.get<Cell>(`/api/cells/${cellId}`);
    return response.data;
  },
  
  updateCell: async (sheetId: number, row: number, column: number, data: {
    value?: string;
    formula?: string;
    format?: any;
    note?: string;
  }) => {
    const response = await api.put<Cell>(`/api/cells/sheet/${sheetId}/cell/${row}/${column}`, data);
    return response.data;
  },
  
  batchUpdate: async (sheetId: number, cells: any[]) => {
    const response = await api.post<Cell[]>(`/api/cells/sheet/${sheetId}/batch`, { cells });
    return response.data;
  },
  
  deleteCell: async (cellId: number) => {
    await api.delete(`/api/cells/${cellId}`);
  },
  
  recalculateFormulas: async (sheetId: number) => {
    const response = await api.post(`/api/cells/sheet/${sheetId}/recalculate`);
    return response.data;
  },
};

// Operations API
export const operationsAPI = {
  importData: async (sheetId: number, file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post(`/api/operations/import/sheet/${sheetId}`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
  
  exportData: async (sheetId: number, format: 'csv' | 'xlsx') => {
    const response = await api.post(
      `/api/operations/export/sheet/${sheetId}`,
      { file_format: format },
      { responseType: 'blob' }
    );
    return response.data;
  },
  
  sort: async (sheetId: number, startRow: number, startColumn: number, endRow: number, endColumn: number, sortColumn: number, ascending: boolean = true) => {
    const response = await api.post(`/api/operations/sort/sheet/${sheetId}`, {
      sheet_id: sheetId,
      start_row: startRow,
      start_column: startColumn,
      end_row: endRow,
      end_column: endColumn,
      sort_column: sortColumn,
      ascending,
    });
    return response.data;
  },
  
  createChart: async (data: Partial<Chart>) => {
    const response = await api.post<Chart>('/api/operations/charts', data);
    return response.data;
  },
  
  getSheetCharts: async (sheetId: number) => {
    const response = await api.get<Chart[]>(`/api/operations/charts/sheet/${sheetId}`);
    return response.data;
  },
  
  updateChart: async (chartId: number, data: Partial<Chart>) => {
    const response = await api.put<Chart>(`/api/operations/charts/${chartId}`, data);
    return response.data;
  },
  
  deleteChart: async (chartId: number) => {
    await api.delete(`/api/operations/charts/${chartId}`);
  },
  
  createConditionalFormat: async (data: Partial<ConditionalFormat>) => {
    const response = await api.post<ConditionalFormat>('/api/operations/conditional-formats', data);
    return response.data;
  },
  
  getSheetConditionalFormats: async (sheetId: number) => {
    const response = await api.get<ConditionalFormat[]>(`/api/operations/conditional-formats/sheet/${sheetId}`);
    return response.data;
  },
  
  deleteConditionalFormat: async (formatId: number) => {
    await api.delete(`/api/operations/conditional-formats/${formatId}`);
  },
  
  createNamedRange: async (data: Partial<NamedRange>) => {
    const response = await api.post<NamedRange>('/api/operations/named-ranges', data);
    return response.data;
  },
  
  getSpreadsheetNamedRanges: async (spreadsheetId: number) => {
    const response = await api.get<NamedRange[]>(`/api/operations/named-ranges/spreadsheet/${spreadsheetId}`);
    return response.data;
  },
  
  deleteNamedRange: async (rangeId: number) => {
    await api.delete(`/api/operations/named-ranges/${rangeId}`);
  },
};

export default api;

