import { useParams } from "react-router-dom";
import Container from "@mui/material/Container";
import Typography from "@mui/material/Typography";
import LinearProgress from "@mui/material/LinearProgress";
import Paper from "@mui/material/Paper";
import List from "@mui/material/List";
import ListItem from "@mui/material/ListItem";
import Button from "@mui/material/Button";
import Box from "@mui/material/Box";
import { useJobStatus } from "../../../hooks/useJobStatus";
import { useState } from "react";
import AssistantChat from "../../../components/AssistantChat";

export default function UploadStatus() {
  const { id } = useParams<{ id: string }>();
  const { data, isLoading, error, refetch } = useJobStatus(id);
  const [showReport, setShowReport] = useState(false);
  const [assistantOpen, setAssistantOpen] = useState(false);

  const progress = data?.progress ?? (data?.status === "done" ? 100 : 0);
  const logs = data?.logs ?? [];

  if (error) {
    return (
      <Container sx={{ py: 4 }}>
        <Paper variant="outlined" sx={{ p: 2, background: "#fff6f6" }}>
          <Typography color="error">
            Error: {error instanceof Error ? error.message : String(error)}
          </Typography>
        </Paper>
      </Container>
    );
  }

  return (
    <Container sx={{ py: 4 }}>
      <Typography variant="h4" gutterBottom>
        Job status
      </Typography>

      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1">Job ID: {id}</Typography>
        <Typography variant="body2" color="text.secondary">
          Status: {data?.status ?? (isLoading ? "loading" : "unknown")}
        </Typography>

        <Box sx={{ mt: 2 }}>
          <LinearProgress variant="determinate" value={progress} />
        </Box>

        <Typography variant="subtitle2" sx={{ mt: 2 }}>
          Logs
        </Typography>
        <List dense>
          {logs.map((l: string, i: number) => (
            <ListItem key={i}>{l}</ListItem>
          ))}
        </List>

        <Box sx={{ mt: 2, display: "flex", gap: 1 }}>
          {data?.status === "done" && (
            <>
              <Button
                variant="contained"
                onClick={() => setShowReport(!showReport)}
              >
                {showReport ? "Hide Report" : "Show Report"}
              </Button>
              <Button
                variant="outlined"
                href={data.result?.cleaned_csv ?? "#"}
                download
              >
                Download Cleaned CSV
              </Button>
              <Button
                variant="contained"
                color="secondary"
                onClick={() => setAssistantOpen(true)}
              >
                🤖 Ask AI Assistant
              </Button>
            </>
          )}
        </Box>

        {/* Show report inline in iframe */}
        {data?.status === "done" && showReport && data.result?.report_url && (
          <Box sx={{ mt: 3 }}>
            <Typography variant="h6" gutterBottom>
              Analysis Report
            </Typography>
            <Box
              component="iframe"
              src={data.result.report_url}
              sx={{
                width: "100%",
                height: "800px",
                border: "1px solid #ddd",
                borderRadius: 1,
              }}
              title="Dataset Analysis Report"
            />
          </Box>
        )}

        {/* AI result section */}
        {data?.ai_result && (
          <Box sx={{ mt: 3, p: 2, bgcolor: "#e8f5e9", borderRadius: 1 }}>
            <Typography variant="h6" gutterBottom>
              🤖 AI Assistant Results
            </Typography>
            <Typography variant="body2" color="textSecondary" sx={{ mb: 1 }}>
              {data.ai_result.actions_applied?.length || 0} actions applied
              successfully
            </Typography>
            <Box sx={{ display: "flex", gap: 1, mt: 1 }}>
              <Button
                variant="contained"
                size="small"
                href={data.ai_result.report_url ?? "#"}
                target="_blank"
              >
                View AI Report
              </Button>
              <Button
                variant="outlined"
                size="small"
                href={data.ai_result.cleaned_csv ?? "#"}
                download
              >
                Download AI-Processed CSV
              </Button>
            </Box>
          </Box>
        )}
      </Paper>

      {/* AI Assistant Chat Dialog */}
      {id && (
        <AssistantChat
          jobId={id}
          open={assistantOpen}
          onClose={() => setAssistantOpen(false)}
          onActionsApplied={() => refetch()}
        />
      )}
    </Container>
  );
}
