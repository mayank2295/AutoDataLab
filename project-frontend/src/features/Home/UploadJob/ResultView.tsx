import { useParams } from "react-router-dom";
import Container from "@mui/material/Container";
import Typography from "@mui/material/Typography";
import Paper from "@mui/material/Paper";
import Grid from "@mui/material/Grid";
import Button from "@mui/material/Button";
import Box from "@mui/material/Box";
import { useJobStatus } from "../../../hooks/useJobStatus";

export default function ResultView() {
  const { id } = useParams<{ id: string }>();
  const { data, isLoading, error } = useJobStatus(id);

  const result = data?.result;

  if (isLoading) {
    return (
      <Container sx={{ py: 4 }}>
        <Typography variant="h5">Loading result...</Typography>
      </Container>
    );
  }

  if (error) {
    return (
      <Container sx={{ py: 4 }}>
        <Typography color="error">
          Error loading result: {(error as Error).message}
        </Typography>
      </Container>
    );
  }

  if (!result) {
    return (
      <Container sx={{ py: 4 }}>
        <Typography variant="h5">
          No result available yet for job {id}
        </Typography>
      </Container>
    );
  }

  return (
    <Container sx={{ py: 4 }}>
      <Typography variant="h4" gutterBottom>
        Analysis & Report
      </Typography>

      <Grid container spacing={2}>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6">Dataset Summary</Typography>
            <Box sx={{ mt: 1 }}>
              <Typography>Rows: {result.summary?.rows ?? "-"}</Typography>
              <Typography>Columns: {result.summary?.columns ?? "-"}</Typography>
              <Typography>
                Missing counts:{" "}
                {JSON.stringify(result.summary?.missing_counts ?? {})}
              </Typography>
            </Box>
          </Paper>

          <Paper sx={{ p: 2, mt: 2 }}>
            <Typography variant="h6">Model Metrics</Typography>
            <Box sx={{ mt: 1 }}>
              <Typography>Task: {result.metrics?.task}</Typography>
              <Typography>Model: {result.metrics?.model}</Typography>
              <Typography>Accuracy: {result.metrics?.accuracy}</Typography>
              <Typography>F1: {result.metrics?.f1}</Typography>
            </Box>
          </Paper>

          <Paper sx={{ p: 2, mt: 2 }}>
            <Typography variant="h6">Artifacts</Typography>
            <Box
              sx={{ mt: 1, display: "flex", gap: 1, flexDirection: "column" }}
            >
              <Button
                variant="contained"
                href={result.report_url}
                target="_blank"
                rel="noreferrer"
              >
                Open HTML report (new tab)
              </Button>
              <Button variant="outlined" href={result.cleaned_csv} download>
                Download cleaned CSV
              </Button>
            </Box>
          </Paper>
        </Grid>

        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6">Preview Report</Typography>
            <Box sx={{ mt: 1 }}>
              <iframe
                title="Report"
                src={result.report_url}
                style={{
                  width: "100%",
                  height: 600,
                  border: "1px solid #ddd",
                  borderRadius: 6,
                }}
              />
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
}
