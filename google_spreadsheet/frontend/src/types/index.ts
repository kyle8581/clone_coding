export interface User {
  id: number;
  email: string;
  username: string;
  created_at: string;
}

export interface Spreadsheet {
  id: number;
  title: string;
  owner_id: number;
  created_at: string;
  updated_at?: string;
  sheets: Sheet[];
}

export interface Sheet {
  id: number;
  spreadsheet_id: number;
  title: string;
  position: number;
  row_count: number;
  column_count: number;
  hidden: boolean;
  created_at: string;
}

export interface Cell {
  id: number;
  sheet_id: number;
  row: number;
  column: number;
  value?: string;
  formula?: string;
  computed_value?: string;
  data_type: string;
  format: CellFormat;
  note?: string;
}

export interface CellFormat {
  bold?: boolean;
  italic?: boolean;
  underline?: boolean;
  strikethrough?: boolean;
  fontSize?: number;
  fontFamily?: string;
  color?: string;
  backgroundColor?: string;
  horizontalAlignment?: 'left' | 'center' | 'right';
  verticalAlignment?: 'top' | 'middle' | 'bottom';
  wrapText?: boolean;
  numberFormat?:
    | string
    | {
        type: string;
        decimals?: number;
        currency?: string;
      };
  borders?: {
    top?: BorderStyle;
    right?: BorderStyle;
    bottom?: BorderStyle;
    left?: BorderStyle;
  };
}

export interface BorderStyle {
  style: 'thin' | 'medium' | 'thick' | 'dashed' | 'dotted';
  color: string;
}

export interface RowProperty {
  id: number;
  sheet_id: number;
  row_index: number;
  height: number;
  hidden: boolean;
}

export interface ColumnProperty {
  id: number;
  sheet_id: number;
  column_index: number;
  width: number;
  hidden: boolean;
}

export interface Chart {
  id: number;
  sheet_id: number;
  chart_type: string;
  title?: string;
  data_range: any;
  options: any;
  position: any;
}

export interface ConditionalFormat {
  id: number;
  sheet_id: number;
  start_row: number;
  start_column: number;
  end_row: number;
  end_column: number;
  rule_type: string;
  rule_config: any;
  priority: number;
}

export interface NamedRange {
  id: number;
  spreadsheet_id: number;
  name: string;
  sheet_id: number;
  start_row: number;
  start_column: number;
  end_row: number;
  end_column: number;
}

export interface Permission {
  id: number;
  spreadsheet_id: number;
  user_id: number;
  permission_level: 'owner' | 'editor' | 'viewer';
  created_at: string;
}

export interface CellSelection {
  startRow: number;
  startColumn: number;
  endRow: number;
  endColumn: number;
}

export interface ClipboardData {
  cells: Cell[];
  selection: CellSelection;
}

export type HistoryAction = 
  | {
      type: 'CELL_UPDATE';
      sheetId: number;
      row: number;
      column: number;
      previous: Cell | null;
      next: Cell | null;
    };

