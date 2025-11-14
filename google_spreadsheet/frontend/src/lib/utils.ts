import { type ClassValue, clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/**
 * Convert column number to letter (1 = A, 2 = B, ..., 27 = AA)
 */
export function columnNumberToLetter(column: number): string {
  let result = '';
  let num = column;
  
  while (num > 0) {
    const remainder = (num - 1) % 26;
    result = String.fromCharCode(65 + remainder) + result;
    num = Math.floor((num - 1) / 26);
  }
  
  return result;
}

/**
 * Convert column letter to number (A = 1, B = 2, ..., AA = 27)
 */
export function columnLetterToNumber(letter: string): number {
  let result = 0;
  for (let i = 0; i < letter.length; i++) {
    result = result * 26 + (letter.charCodeAt(i) - 64);
  }
  return result;
}

/**
 * Get cell reference (e.g., A1, B2, AA10)
 */
export function getCellReference(row: number, column: number): string {
  return `${columnNumberToLetter(column)}${row}`;
}

/**
 * Parse cell reference (e.g., "A1" -> {row: 1, column: 1})
 */
export function parseCellReference(ref: string): { row: number; column: number } | null {
  const match = ref.match(/^([A-Z]+)(\d+)$/);
  if (!match) return null;
  
  return {
    column: columnLetterToNumber(match[1]),
    row: parseInt(match[2], 10),
  };
}

/**
 * Format number with thousands separator
 */
export function formatNumber(value: number, decimals: number = 2): string {
  return value.toLocaleString('en-US', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
}

/**
 * Parse number from string
 */
export function parseNumber(value: string): number | null {
  const num = parseFloat(value.replace(/,/g, ''));
  return isNaN(num) ? null : num;
}

/**
 * Apply cell format to get CSS styles
 */
export function getCellStyles(format: any): React.CSSProperties {
  const styles: React.CSSProperties = {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'flex-start',
    whiteSpace: 'nowrap',
    overflow: 'hidden',
    textOverflow: 'ellipsis',
  };
  
  if (format.bold) styles.fontWeight = 'bold';
  if (format.italic) styles.fontStyle = 'italic';
  if (format.underline) styles.textDecoration = styles.textDecoration ? `${styles.textDecoration} underline` : 'underline';
  if (format.strikethrough) {
    styles.textDecoration = styles.textDecoration 
      ? `${styles.textDecoration} line-through` 
      : 'line-through';
  }
  
  if (format.fontSize) styles.fontSize = `${format.fontSize}px`;
  if (format.fontFamily) styles.fontFamily = format.fontFamily;
  if (format.color) styles.color = format.color;
  if (format.backgroundColor) styles.backgroundColor = format.backgroundColor;
  
  if (format.horizontalAlignment) {
    const alignmentMap: Record<string, React.CSSProperties['justifyContent']> = {
      left: 'flex-start',
      center: 'center',
      right: 'flex-end',
    };
    styles.justifyContent = alignmentMap[format.horizontalAlignment] || 'flex-start';
    styles.textAlign = format.horizontalAlignment as any;
  }
  
  if (format.verticalAlignment) {
    const verticalMap: Record<string, React.CSSProperties['alignItems']> = {
      top: 'flex-start',
      middle: 'center',
      bottom: 'flex-end',
    };
    styles.alignItems = verticalMap[format.verticalAlignment] || 'center';
  }
  
  if (format.wrapText) {
    styles.whiteSpace = 'normal';
    styles.wordWrap = 'break-word';
  }
  
  // Borders
  if (format.borders) {
    if (format.borders.top) {
      styles.borderTop = `${format.borders.top.style} 1px ${format.borders.top.color}`;
    }
    if (format.borders.right) {
      styles.borderRight = `${format.borders.right.style} 1px ${format.borders.right.color}`;
    }
    if (format.borders.bottom) {
      styles.borderBottom = `${format.borders.bottom.style} 1px ${format.borders.bottom.color}`;
    }
    if (format.borders.left) {
      styles.borderLeft = `${format.borders.left.style} 1px ${format.borders.left.color}`;
    }
  }
  
  return styles;
}

/**
 * Download file from blob
 */
export function downloadFile(blob: Blob, filename: string) {
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  window.URL.revokeObjectURL(url);
  document.body.removeChild(a);
}

/**
 * Debounce function
 */
export function debounce<T extends (...args: any[]) => any>(
  func: T,
  wait: number
): (...args: Parameters<T>) => void {
  let timeout: NodeJS.Timeout;
  
  return function executedFunction(...args: Parameters<T>) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
}

/**
 * Throttle function
 */
export function throttle<T extends (...args: any[]) => any>(
  func: T,
  limit: number
): (...args: Parameters<T>) => void {
  let inThrottle: boolean;
  
  return function executedFunction(...args: Parameters<T>) {
    if (!inThrottle) {
      func(...args);
      inThrottle = true;
      setTimeout(() => (inThrottle = false), limit);
    }
  };
}

