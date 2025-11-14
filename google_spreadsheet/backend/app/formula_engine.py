import re
import math
from typing import Any, Dict, List, Tuple, Optional
from datetime import datetime
import statistics


class FormulaEngine:
    """
    Comprehensive formula engine for spreadsheet calculations.
    Supports common Excel/Google Sheets functions.
    """
    
    def __init__(
        self,
        cells_data: Dict[Tuple[int, int], Any],
        sheet_name: str = "Sheet1",
        sheets_data: Optional[Dict[str, Dict[Tuple[int, int], Any]]] = None,
    ):
        """
        Initialize formula engine with cell data.
        cells_data: Dictionary mapping (row, col) to cell values
        """
        self.sheet_name = sheet_name
        self.sheets_data: Dict[str, Dict[Tuple[int, int], Any]] = {}
        
        if sheets_data:
            for name, data in sheets_data.items():
                self.sheets_data[self._normalize_sheet_name(name)] = data
        
        normalized_current = self._normalize_sheet_name(sheet_name)
        if normalized_current not in self.sheets_data:
            self.sheets_data[normalized_current] = cells_data
        
        self.cells_data = self.sheets_data[normalized_current]
        self.functions = {
            'SUM': self.sum_func,
            'AVERAGE': self.average_func,
            'AVG': self.average_func,
            'COUNT': self.count_func,
            'COUNTA': self.counta_func,
            'MIN': self.min_func,
            'MAX': self.max_func,
            'IF': self.if_func,
            'AND': self.and_func,
            'OR': self.or_func,
            'NOT': self.not_func,
            'VLOOKUP': self.vlookup_func,
            'HLOOKUP': self.hlookup_func,
            'INDEX': self.index_func,
            'MATCH': self.match_func,
            'CONCATENATE': self.concatenate_func,
            'CONCAT': self.concatenate_func,
            'LEFT': self.left_func,
            'RIGHT': self.right_func,
            'MID': self.mid_func,
            'LEN': self.len_func,
            'UPPER': self.upper_func,
            'LOWER': self.lower_func,
            'TRIM': self.trim_func,
            'ROUND': self.round_func,
            'ROUNDUP': self.roundup_func,
            'ROUNDDOWN': self.rounddown_func,
            'ABS': self.abs_func,
            'SQRT': self.sqrt_func,
            'POWER': self.power_func,
            'MOD': self.mod_func,
            'TODAY': self.today_func,
            'NOW': self.now_func,
            'YEAR': self.year_func,
            'MONTH': self.month_func,
            'DAY': self.day_func,
            'MEDIAN': self.median_func,
            'MODE': self.mode_func,
            'STDEV': self.stdev_func,
            'VAR': self.var_func,
            'SUMIF': self.sumif_func,
            'COUNTIF': self.countif_func,
            'AVERAGEIF': self.averageif_func,
        }
    
    def _normalize_sheet_name(self, name: str) -> str:
        return name.strip().lower()
    
    def _clean_sheet_name(self, name: str) -> str:
        cleaned = name.strip()
        if cleaned.startswith("'") and cleaned.endswith("'"):
            cleaned = cleaned[1:-1].replace("''", "'")
        return cleaned
    
    def _prev_non_space_char(self, text: str, index: int) -> Optional[str]:
        i = index - 1
        while i >= 0:
            if not text[i].isspace():
                return text[i]
            i -= 1
        return None
    
    def _next_non_space_char(self, text: str, index: int) -> Optional[str]:
        length = len(text)
        i = index
        while i < length:
            if not text[i].isspace():
                return text[i]
            i += 1
        return None
    
    def _get_sheet_cells(self, sheet_name: str) -> Dict[Tuple[int, int], Any]:
        normalized = self._normalize_sheet_name(sheet_name)
        return self.sheets_data.get(normalized, {})
    
    def _get_cell_value(self, sheet_name: str, row: int, column: int) -> Any:
        sheet_cells = self._get_sheet_cells(sheet_name)
        return sheet_cells.get((row, column), 0)
    
    def _split_sheet_and_cell(self, reference: str) -> Tuple[Optional[str], str]:
        reference = reference.strip()
        if '!' in reference:
            sheet_part, cell_part = reference.split('!', 1)
            sheet_name = self._clean_sheet_name(sheet_part)
            return sheet_name, cell_part
        return None, reference
    
    def evaluate(self, formula: str) -> Any:
        """Evaluate a formula and return the result."""
        try:
            if not formula or not formula.startswith('='):
                return formula
            
            # Remove leading '='
            formula = formula[1:].strip()
            
            # Replace cell references with values
            formula = self._replace_cell_references(formula)
            
            # Parse and evaluate function calls
            result = self._evaluate_expression(formula)
            
            return result
        except Exception as e:
            return f"#ERROR: {str(e)}"
    
    def _replace_cell_references(self, formula: str) -> str:
        """Replace cell references (like A1, Sheet1!B2) with their values."""
        pattern = r"((?:'[^']+'|[A-Za-z0-9_]+)!)?([A-Z]+)(\d+)"
        original_formula = formula
        
        def replace_ref(match):
            start, end = match.span()
            prev_char = self._prev_non_space_char(original_formula, start)
            next_char = self._next_non_space_char(original_formula, end)
            
            # If part of a range (adjacent to ':'), leave as-is
            if prev_char == ':' or next_char == ':':
                return match.group(0)
            
            sheet_prefix = match.group(1)
            col_str = match.group(2)
            row_str = match.group(3)
            
            sheet_name = self.sheet_name
            if sheet_prefix:
                sheet_name = self._clean_sheet_name(sheet_prefix[:-1])
            
            col = self._column_letter_to_number(col_str)
            row = int(row_str)
            
            value = self._get_cell_value(sheet_name, row, col)
            
            if value is None or value == '':
                return '0'
            if isinstance(value, str):
                return f'"{value}"'
            return str(value)
        
        return re.sub(pattern, replace_ref, formula)
    
    def _column_letter_to_number(self, col_str: str) -> int:
        """Convert column letter(s) to column number (A=1, B=2, ..., Z=26, AA=27, etc.)."""
        result = 0
        for char in col_str:
            result = result * 26 + (ord(char) - ord('A') + 1)
        return result
    
    def _parse_range(self, range_str: str) -> List[Tuple[str, int, int]]:
        """Parse a cell range like A1:B10 or Sheet1!A1:B10."""
        range_str = range_str.strip()
        if range_str.startswith('"') and range_str.endswith('"'):
            range_str = range_str[1:-1]
        
        if ':' not in range_str:
            # Single cell reference (possibly with sheet)
            sheet_name, cell_ref = self._split_sheet_and_cell(range_str)
            if sheet_name is None:
                sheet_name = self.sheet_name
            match = re.match(r'([A-Z]+)(\d+)', cell_ref)
            if not match:
                return []
            col = self._column_letter_to_number(match.group(1))
            row = int(match.group(2))
            return [(sheet_name, row, col)]
        
        # Range of cells
        start_ref, end_ref = range_str.split(':', 1)
        start_sheet, start_cell = self._split_sheet_and_cell(start_ref)
        if start_sheet is None:
            start_sheet = self.sheet_name
        end_sheet, end_cell = self._split_sheet_and_cell(end_ref)
        
        # If end reference does not contain sheet, use start sheet
        if end_sheet is None:
            sheet_name = start_sheet
        else:
            if end_sheet != start_sheet:
                raise ValueError("Ranges across different sheets are not supported")
            sheet_name = end_sheet
        
        start_match = re.match(r'([A-Z]+)(\d+)', start_cell)
        end_match = re.match(r'([A-Z]+)(\d+)', end_cell)
        
        if not start_match or not end_match:
            return []
        
        start_col = self._column_letter_to_number(start_match.group(1))
        start_row = int(start_match.group(2))
        end_col = self._column_letter_to_number(end_match.group(1))
        end_row = int(end_match.group(2))
        
        if start_row > end_row:
            start_row, end_row = end_row, start_row
        if start_col > end_col:
            start_col, end_col = end_col, start_col
        
        cells: List[Tuple[str, int, int]] = []
        for row in range(start_row, end_row + 1):
            for col in range(start_col, end_col + 1):
                cells.append((sheet_name, row, col))
        
        return cells
    
    def _evaluate_expression(self, expr: str) -> Any:
        """Evaluate an expression, handling function calls."""
        expr = expr.strip()
        
        # Check if it's a function call
        func_pattern = r'^([A-Z]+)\((.*)\)$'
        match = re.match(func_pattern, expr, re.DOTALL)
        
        if match:
            func_name = match.group(1)
            args_str = match.group(2)
            
            if func_name in self.functions:
                args = self._parse_arguments(args_str)
                return self.functions[func_name](*args)
        
        # Try to evaluate as Python expression
        try:
            return eval(expr)
        except:
            return expr
    
    def _parse_arguments(self, args_str: str) -> List[Any]:
        """Parse function arguments, handling nested functions and ranges."""
        args = []
        current_arg = ''
        paren_depth = 0
        in_string = False
        
        for char in args_str:
            if char == '"' and (not current_arg or current_arg[-1] != '\\'):
                in_string = not in_string
                current_arg += char
            elif in_string:
                current_arg += char
            elif char == '(':
                paren_depth += 1
                current_arg += char
            elif char == ')':
                paren_depth -= 1
                current_arg += char
            elif char == ',' and paren_depth == 0:
                args.append(self._evaluate_argument(current_arg.strip()))
                current_arg = ''
            else:
                current_arg += char
        
        if current_arg.strip():
            args.append(self._evaluate_argument(current_arg.strip()))
        
        return args
    
    def _evaluate_argument(self, arg: str) -> Any:
        """Evaluate a single argument."""
        arg = arg.strip()
        
        # Check if it's a string
        if arg.startswith('"') and arg.endswith('"'):
            return arg[1:-1]
        
        # Check if it's a range
        if ':' in arg or re.match(r'^[A-Z]+\d+$', arg):
            return arg  # Return range as string for functions to handle
        
        # Check if it's a nested function
        if re.match(r'^[A-Z]+\(.*\)$', arg):
            return self._evaluate_expression(arg)
        
        # Try to evaluate as number or expression
        try:
            return eval(arg)
        except:
            return arg
    
    def _get_range_values(self, range_str: str) -> List[Any]:
        """Get all values from a range."""
        cells = self._parse_range(range_str)
        values = []
        for sheet_name, row, col in cells:
            value = self._get_cell_value(sheet_name, row, col)
            if value is not None and value != '':
                values.append(value)
        return values
    
    def _to_number(self, value: Any) -> float:
        """Convert value to number, return 0 if not possible."""
        try:
            if isinstance(value, (int, float)):
                return float(value)
            elif isinstance(value, str):
                # Remove common formatting
                value = value.strip().replace(',', '').replace('$', '')
                return float(value)
            else:
                return 0
        except:
            return 0
    
    # Mathematical Functions
    def sum_func(self, *args) -> float:
        """SUM function"""
        total = 0
        for arg in args:
            if isinstance(arg, str) and (':' in arg or re.match(r'^[A-Z]+\d+$', arg)):
                values = self._get_range_values(arg)
                total += sum(self._to_number(v) for v in values)
            else:
                total += self._to_number(arg)
        return total
    
    def average_func(self, *args) -> float:
        """AVERAGE function"""
        values = []
        for arg in args:
            if isinstance(arg, str) and (':' in arg or re.match(r'^[A-Z]+\d+$', arg)):
                values.extend(self._get_range_values(arg))
            else:
                values.append(arg)
        
        numbers = [self._to_number(v) for v in values if v != '' and v is not None]
        return sum(numbers) / len(numbers) if numbers else 0
    
    def count_func(self, *args) -> int:
        """COUNT function - counts numeric values"""
        count = 0
        for arg in args:
            if isinstance(arg, str) and (':' in arg or re.match(r'^[A-Z]+\d+$', arg)):
                values = self._get_range_values(arg)
                count += sum(1 for v in values if isinstance(v, (int, float)) or (isinstance(v, str) and v.replace('.', '').replace('-', '').isdigit()))
            elif isinstance(arg, (int, float)):
                count += 1
        return count
    
    def counta_func(self, *args) -> int:
        """COUNTA function - counts non-empty values"""
        count = 0
        for arg in args:
            if isinstance(arg, str) and (':' in arg or re.match(r'^[A-Z]+\d+$', arg)):
                values = self._get_range_values(arg)
                count += len(values)
            elif arg != '' and arg is not None:
                count += 1
        return count
    
    def min_func(self, *args) -> float:
        """MIN function"""
        values = []
        for arg in args:
            if isinstance(arg, str) and (':' in arg or re.match(r'^[A-Z]+\d+$', arg)):
                values.extend(self._get_range_values(arg))
            else:
                values.append(arg)
        
        numbers = [self._to_number(v) for v in values if v != '' and v is not None]
        return min(numbers) if numbers else 0
    
    def max_func(self, *args) -> float:
        """MAX function"""
        values = []
        for arg in args:
            if isinstance(arg, str) and (':' in arg or re.match(r'^[A-Z]+\d+$', arg)):
                values.extend(self._get_range_values(arg))
            else:
                values.append(arg)
        
        numbers = [self._to_number(v) for v in values if v != '' and v is not None]
        return max(numbers) if numbers else 0
    
    # Logical Functions
    def if_func(self, condition, true_value, false_value):
        """IF function"""
        return true_value if condition else false_value
    
    def and_func(self, *args) -> bool:
        """AND function"""
        return all(args)
    
    def or_func(self, *args) -> bool:
        """OR function"""
        return any(args)
    
    def not_func(self, value) -> bool:
        """NOT function"""
        return not value
    
    # Lookup Functions
    def vlookup_func(self, search_key, range_str, index, is_sorted=True):
        """VLOOKUP function"""
        cells = self._parse_range(range_str)
        if not cells:
            return "#N/A"
        
        sheet_names = {sheet for sheet, _, _ in cells}
        sheet_name = next(iter(sheet_names))
        if len(sheet_names) > 1:
            return "#N/A"
        
        # Group cells by row
        rows = {}
        for _, row, col in cells:
            if row not in rows:
                rows[row] = {}
            rows[row][col] = self._get_cell_value(sheet_name, row, col)
        
        # Search for the key in the first column
        first_col = min(col for _, _, col in cells)
        target_col = first_col + index - 1
        
        for row in sorted(rows.keys()):
            if first_col in rows[row]:
                cell_value = rows[row][first_col]
                if self._to_number(cell_value) == self._to_number(search_key) or str(cell_value) == str(search_key):
                    return rows[row].get(target_col, "#N/A")
        
        return "#N/A"
    
    def hlookup_func(self, search_key, range_str, index, is_sorted=True):
        """HLOOKUP function"""
        cells = self._parse_range(range_str)
        if not cells:
            return "#N/A"
        
        sheet_names = {sheet for sheet, _, _ in cells}
        sheet_name = next(iter(sheet_names))
        if len(sheet_names) > 1:
            return "#N/A"
        
        # Group cells by column
        cols = {}
        for _, row, col in cells:
            if col not in cols:
                cols[col] = {}
            cols[col][row] = self._get_cell_value(sheet_name, row, col)
        
        # Search for the key in the first row
        first_row = min(row for _, row, _ in cells)
        target_row = first_row + index - 1
        
        for col in sorted(cols.keys()):
            if first_row in cols[col]:
                cell_value = cols[col][first_row]
                if self._to_number(cell_value) == self._to_number(search_key) or str(cell_value) == str(search_key):
                    return cols[col].get(target_row, "#N/A")
        
        return "#N/A"
    
    def index_func(self, range_str, row, col=1):
        """INDEX function"""
        cells = self._parse_range(range_str)
        if not cells:
            return "#REF!"
        
        # Find the starting position
        sheet_names = {sheet for sheet, _, _ in cells}
        sheet_name = next(iter(sheet_names))
        if len(sheet_names) > 1:
            return "#REF!"
        
        start_row = min(r for _, r, _ in cells)
        start_col = min(c for _, _, c in cells)
        
        target_row = start_row + row - 1
        target_col = start_col + col - 1
        
        return self._get_cell_value(sheet_name, target_row, target_col)
    
    def match_func(self, search_key, range_str, match_type=1):
        """MATCH function"""
        values = self._get_range_values(range_str)
        
        try:
            for i, value in enumerate(values):
                if str(value) == str(search_key) or self._to_number(value) == self._to_number(search_key):
                    return i + 1
        except:
            pass
        
        return "#N/A"
    
    # Text Functions
    def concatenate_func(self, *args) -> str:
        """CONCATENATE function"""
        return ''.join(str(arg) for arg in args)
    
    def left_func(self, text, num_chars) -> str:
        """LEFT function"""
        return str(text)[:int(num_chars)]
    
    def right_func(self, text, num_chars) -> str:
        """RIGHT function"""
        return str(text)[-int(num_chars):]
    
    def mid_func(self, text, start, num_chars) -> str:
        """MID function"""
        start = int(start) - 1  # Excel uses 1-based indexing
        return str(text)[start:start + int(num_chars)]
    
    def len_func(self, text) -> int:
        """LEN function"""
        return len(str(text))
    
    def upper_func(self, text) -> str:
        """UPPER function"""
        return str(text).upper()
    
    def lower_func(self, text) -> str:
        """LOWER function"""
        return str(text).lower()
    
    def trim_func(self, text) -> str:
        """TRIM function"""
        return str(text).strip()
    
    # Math Functions
    def round_func(self, number, digits=0) -> float:
        """ROUND function"""
        return round(self._to_number(number), int(digits))
    
    def roundup_func(self, number, digits=0) -> float:
        """ROUNDUP function"""
        multiplier = 10 ** int(digits)
        return math.ceil(self._to_number(number) * multiplier) / multiplier
    
    def rounddown_func(self, number, digits=0) -> float:
        """ROUNDDOWN function"""
        multiplier = 10 ** int(digits)
        return math.floor(self._to_number(number) * multiplier) / multiplier
    
    def abs_func(self, number) -> float:
        """ABS function"""
        return abs(self._to_number(number))
    
    def sqrt_func(self, number) -> float:
        """SQRT function"""
        return math.sqrt(self._to_number(number))
    
    def power_func(self, number, power) -> float:
        """POWER function"""
        return self._to_number(number) ** self._to_number(power)
    
    def mod_func(self, number, divisor) -> float:
        """MOD function"""
        return self._to_number(number) % self._to_number(divisor)
    
    # Date Functions
    def today_func(self) -> str:
        """TODAY function"""
        return datetime.now().strftime('%Y-%m-%d')
    
    def now_func(self) -> str:
        """NOW function"""
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    def year_func(self, date_str) -> int:
        """YEAR function"""
        try:
            date = datetime.strptime(str(date_str), '%Y-%m-%d')
            return date.year
        except:
            return "#VALUE!"
    
    def month_func(self, date_str) -> int:
        """MONTH function"""
        try:
            date = datetime.strptime(str(date_str), '%Y-%m-%d')
            return date.month
        except:
            return "#VALUE!"
    
    def day_func(self, date_str) -> int:
        """DAY function"""
        try:
            date = datetime.strptime(str(date_str), '%Y-%m-%d')
            return date.day
        except:
            return "#VALUE!"
    
    # Statistical Functions
    def median_func(self, *args) -> float:
        """MEDIAN function"""
        values = []
        for arg in args:
            if isinstance(arg, str) and (':' in arg or re.match(r'^[A-Z]+\d+$', arg)):
                values.extend(self._get_range_values(arg))
            else:
                values.append(arg)
        
        numbers = [self._to_number(v) for v in values if v != '' and v is not None]
        return statistics.median(numbers) if numbers else 0
    
    def mode_func(self, *args) -> float:
        """MODE function"""
        values = []
        for arg in args:
            if isinstance(arg, str) and (':' in arg or re.match(r'^[A-Z]+\d+$', arg)):
                values.extend(self._get_range_values(arg))
            else:
                values.append(arg)
        
        numbers = [self._to_number(v) for v in values if v != '' and v is not None]
        try:
            return statistics.mode(numbers) if numbers else 0
        except:
            return "#N/A"
    
    def stdev_func(self, *args) -> float:
        """STDEV function"""
        values = []
        for arg in args:
            if isinstance(arg, str) and (':' in arg or re.match(r'^[A-Z]+\d+$', arg)):
                values.extend(self._get_range_values(arg))
            else:
                values.append(arg)
        
        numbers = [self._to_number(v) for v in values if v != '' and v is not None]
        return statistics.stdev(numbers) if len(numbers) > 1 else 0
    
    def var_func(self, *args) -> float:
        """VAR function"""
        values = []
        for arg in args:
            if isinstance(arg, str) and (':' in arg or re.match(r'^[A-Z]+\d+$', arg)):
                values.extend(self._get_range_values(arg))
            else:
                values.append(arg)
        
        numbers = [self._to_number(v) for v in values if v != '' and v is not None]
        return statistics.variance(numbers) if len(numbers) > 1 else 0
    
    # Conditional Functions
    def sumif_func(self, range_str, criteria, sum_range_str=None):
        """SUMIF function"""
        if sum_range_str is None:
            sum_range_str = range_str
        
        range_cells = self._parse_range(range_str)
        sum_cells = self._parse_range(sum_range_str)
        
        total = 0
        for i, (sheet_name, row, col) in enumerate(range_cells):
            value = self._get_cell_value(sheet_name, row, col)
            if self._matches_criteria(value, criteria):
                if i < len(sum_cells):
                    sum_sheet, sum_row, sum_col = sum_cells[i]
                    sum_value = self._get_cell_value(sum_sheet, sum_row, sum_col)
                    total += self._to_number(sum_value)
        
        return total
    
    def countif_func(self, range_str, criteria):
        """COUNTIF function"""
        cells = self._parse_range(range_str)
        count = 0
        
        for sheet_name, row, col in cells:
            value = self._get_cell_value(sheet_name, row, col)
            if self._matches_criteria(value, criteria):
                count += 1
        
        return count
    
    def averageif_func(self, range_str, criteria, average_range_str=None):
        """AVERAGEIF function"""
        if average_range_str is None:
            average_range_str = range_str
        
        range_cells = self._parse_range(range_str)
        avg_cells = self._parse_range(average_range_str)
        
        values = []
        for i, (sheet_name, row, col) in enumerate(range_cells):
            value = self._get_cell_value(sheet_name, row, col)
            if self._matches_criteria(value, criteria):
                if i < len(avg_cells):
                    avg_sheet, avg_row, avg_col = avg_cells[i]
                    avg_value = self._get_cell_value(avg_sheet, avg_row, avg_col)
                    if avg_value is not None and avg_value != '':
                        values.append(self._to_number(avg_value))
        
        return sum(values) / len(values) if values else 0
    
    def _matches_criteria(self, value, criteria) -> bool:
        """Check if value matches criteria."""
        if isinstance(criteria, str):
            # Handle comparison operators
            if criteria.startswith('>='):
                return self._to_number(value) >= self._to_number(criteria[2:])
            elif criteria.startswith('<='):
                return self._to_number(value) <= self._to_number(criteria[2:])
            elif criteria.startswith('>'):
                return self._to_number(value) > self._to_number(criteria[1:])
            elif criteria.startswith('<'):
                return self._to_number(value) < self._to_number(criteria[1:])
            elif criteria.startswith('!=') or criteria.startswith('<>'):
                return str(value) != str(criteria[2:])
            else:
                return str(value) == str(criteria)
        else:
            return value == criteria

