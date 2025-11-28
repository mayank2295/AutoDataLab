import { useCallback, useState } from "react";
import { useNavigate } from "react-router-dom";
import Container from "@mui/material/Container";
import Typography from "@mui/material/Typography";
import Box from "@mui/material/Box";
import Paper from "@mui/material/Paper";
import Button from "@mui/material/Button";
import { useDropzone } from "react-dropzone";
import CSVPreview from "../../../components/CSVPreview";
import { parse } from "papaparse";
import { useUpload } from "../../../hooks/useUpload";

export default function UploadForm() {
  const [file, setFile] = useState<File | null>(null);
  const [previewRows, setPreviewRows] = useState<any[] | null>(null);
  const [columns, setColumns] = useState<string[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const upload = useUpload();
  const navigate = useNavigate();

  const onDrop = useCallback((acceptedFiles: File[]) => {
    setError(null);
    const f = acceptedFiles[0];
    if (!f) return;
    if (!f.name.match(/\.(csv|txt)$/i)) {
      setError("Only CSV/text files are supported for preview.");
      return;
    }
    setFile(f);

    parse(f, {
      header: true,
      preview: 10,
      skipEmptyLines: true,
      complete: (results) => {
        setPreviewRows(results.data as any[]);
        setColumns(results.meta.fields ?? null);
      },
      error: (err) => {
        setError(String(err));
      },
    });
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    multiple: false,
  });

  const handleUpload = async () => {
    if (!file) return;
    setError(null);
    console.log("Starting upload for file:", file.name);

    try {
      const resp = await upload.mutateAsync(file);
      console.log("Upload successful, job_id:", resp.job_id);
      // resp.job_id should be present
      navigate(`/jobs/${resp.job_id}`);
    } catch (err: any) {
      console.error("Upload error:", err);
      setError(err.message ?? "Upload failed");
    }
  };

  return (
    <Container sx={{ py: 4 }}>
      <Typography variant="h4" gutterBottom>
        Upload dataset
      </Typography>

      <Paper variant="outlined" sx={{ p: 3, mb: 3 }}>
        <Box
          {...getRootProps()}
          sx={{
            border: "2px dashed",
            borderColor: (theme) =>
              isDragActive ? theme.palette.primary.main : "grey.300",
            p: 4,
            textAlign: "center",
            cursor: "pointer",
          }}
        >
          <input {...getInputProps()} />
          <Typography variant="subtitle1">
            {isDragActive
              ? "Drop the file here..."
              : "Drag & drop a CSV file here, or click to select"}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Accepts CSV files. We'll show a preview before upload.
          </Typography>
        </Box>

        <Box sx={{ mt: 2, display: "flex", gap: 2 }}>
          <Button
            variant="contained"
            disabled={!file || upload.isLoading}
            onClick={handleUpload}
          >
            {upload.isLoading ? "Uploading..." : "Upload"}
          </Button>
          <Button
            variant="outlined"
            onClick={() => {
              setFile(null);
              setPreviewRows(null);
              setColumns(null);
              setError(null);
            }}
          >
            Clear
          </Button>
        </Box>
      </Paper>

      {error && (
        <Paper variant="outlined" sx={{ p: 2, mb: 2, background: "#fff6f6" }}>
          <Typography color="error">{error}</Typography>
        </Paper>
      )}

      {file && (
        <Paper variant="outlined" sx={{ p: 2 }}>
          <Typography variant="subtitle2">
            Selected file: {file.name}
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            Preview (first 10 rows)
          </Typography>
          <CSVPreview rows={previewRows} columns={columns} />
        </Paper>
      )}
    </Container>
  );
}
