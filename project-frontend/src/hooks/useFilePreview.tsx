import { useState } from "react";
import { parse } from "papaparse";

export function useFilePreview() {
  const [rows, setRows] = useState<any[] | null>(null);
  const [columns, setColumns] = useState<string[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  function loadFile(file: File) {
    setError(null);
    parse(file, {
      header: true,
      preview: 20,
      skipEmptyLines: true,
      complete: (results) => {
        setRows(results.data as any[]);
        setColumns(results.meta.fields ?? null);
      },
      error: (err) => {
        setError(String(err));
      }
    });
  }

  return { rows, columns, error, loadFile };
}