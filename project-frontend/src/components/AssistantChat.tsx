import { useState, useEffect } from "react";
import {
  Box,
  TextField,
  Button,
  Paper,
  Typography,
  CircularProgress,
  Stack,
  Alert,
  Checkbox,
  FormControlLabel,
  Switch,
  Link,
  Dialog,
  DialogTitle,
  DialogContent,
  IconButton,
} from "@mui/material";
import CloseIcon from "@mui/icons-material/Close";
import { askAssistant, getAssistantHistory } from "../api/assistant";

interface AssistantChatProps {
  jobId: string;
  open?: boolean;
  onClose?: () => void;
  onActionsApplied?: () => void;
}

interface Action {
  action_type: string;
  params: Record<string, any>;
}

interface AssistantResponse {
  explanation: string;
  actions: Action[];
  preview_report_url?: string;
  preview_cleaned_csv?: string;
  enqueued?: boolean;
  apply_job_id?: string;
  log_id?: string;
}

interface HistoryEntry {
  timestamp: string;
  prompt: string;
  explanation: string;
  action_count: number;
  approved?: boolean;
  applied?: boolean;
}

export default function AssistantChat({
  jobId,
  open = false,
  onClose,
  onActionsApplied,
}: AssistantChatProps) {
  const [prompt, setPrompt] = useState("");
  const [consent, setConsent] = useState(false);
  const [preview, setPreview] = useState(false);
  const [autoApply, setAutoApply] = useState(false);
  const [response, setResponse] = useState<AssistantResponse | null>(null);
  const [history, setHistory] = useState<HistoryEntry[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadHistory();
  }, [jobId]);

  const loadHistory = async () => {
    try {
      const hist = await getAssistantHistory(jobId, 5);
      setHistory(hist);
    } catch (err) {
      console.error("Failed to load history:", err);
    }
  };

  const handleAsk = async () => {
    if (!consent) {
      setError("You must consent to sample data analysis.");
      return;
    }

    setLoading(true);
    setError(null);
    setResponse(null);

    try {
      const result = await askAssistant(
        jobId,
        prompt.trim() || undefined,
        consent,
        preview,
        autoApply
      );
      setResponse(result);
      setPrompt("");

      if (result.enqueued) {
        setError(null);
        // Notify parent that actions were applied
        if (onActionsApplied) {
          onActionsApplied();
        }
      }

      await loadHistory();
    } catch (err: any) {
      setError(err.message || "Failed to get assistant response");
    } finally {
      setLoading(false);
    }
  };

  const content = (
    <>
      <Alert severity="info" sx={{ mb: 2 }}>
        Leave the prompt empty and the assistant will automatically analyze your
        dataset and suggest optimal actions.
      </Alert>

      <Stack spacing={2}>
        <TextField
          label="Ask the AI (or leave empty for auto-analyze)"
          placeholder="E.g., How should I handle missing values?"
          multiline
          rows={3}
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          fullWidth
        />

        <FormControlLabel
          control={
            <Checkbox
              checked={consent}
              onChange={(e) => setConsent(e.target.checked)}
            />
          }
          label="I consent to the AI sampling my data for analysis"
        />

        <Stack direction="row" spacing={2} alignItems="center">
          <FormControlLabel
            control={
              <Switch
                checked={preview}
                onChange={(e) => setPreview(e.target.checked)}
                disabled={autoApply}
              />
            }
            label="Preview Mode (dry-run)"
          />
          <FormControlLabel
            control={
              <Switch
                checked={autoApply}
                onChange={(e) => {
                  setAutoApply(e.target.checked);
                  if (e.target.checked) setPreview(false);
                }}
              />
            }
            label="Auto-Apply (trusted actions)"
          />
        </Stack>

        <Button
          variant="contained"
          onClick={handleAsk}
          disabled={loading || !consent}
          fullWidth
        >
          {loading ? <CircularProgress size={24} /> : "Ask Assistant"}
        </Button>

        {error && <Alert severity="error">{error}</Alert>}

        {response && (
          <Paper elevation={1} sx={{ p: 2, bgcolor: "background.default" }}>
            <Typography variant="h6" gutterBottom>
              AI Recommendation
            </Typography>
            <Typography variant="body1" paragraph>
              {response.explanation}
            </Typography>

            {response.enqueued && (
              <Alert severity="success" sx={{ mb: 2 }}>
                Actions have been automatically applied! Job ID:{" "}
                {response.apply_job_id}
              </Alert>
            )}

            {response.preview_report_url && (
              <Box sx={{ mt: 2 }}>
                <Typography variant="subtitle2" gutterBottom>
                  Preview Results:
                </Typography>
                <Stack direction="row" spacing={2}>
                  <Link
                    href={response.preview_report_url}
                    target="_blank"
                    rel="noopener"
                  >
                    View Preview Report
                  </Link>
                  {response.preview_cleaned_csv && (
                    <Link
                      href={response.preview_cleaned_csv}
                      target="_blank"
                      rel="noopener"
                    >
                      Download Preview CSV
                    </Link>
                  )}
                </Stack>
              </Box>
            )}

            <Typography variant="subtitle2" sx={{ mt: 2 }}>
              Suggested Actions:
            </Typography>
            <Stack spacing={1} sx={{ mt: 1 }}>
              {response.actions.map((action, idx) => (
                <Paper
                  key={idx}
                  elevation={0}
                  sx={{ p: 1, bgcolor: "action.hover" }}
                >
                  <Typography variant="body2">
                    <strong>{action.action_type}</strong>:{" "}
                    {JSON.stringify(action.params)}
                  </Typography>
                </Paper>
              ))}
            </Stack>
          </Paper>
        )}

        {history.length > 0 && (
          <Box sx={{ mt: 3 }}>
            <Typography variant="h6" gutterBottom>
              Recent History
            </Typography>
            <Stack spacing={1}>
              {history.map((entry, idx) => (
                <Paper
                  key={idx}
                  elevation={0}
                  sx={{ p: 1.5, bgcolor: "action.hover" }}
                >
                  <Typography variant="caption" color="text.secondary">
                    {new Date(entry.timestamp).toLocaleString()}
                  </Typography>
                  <Typography variant="body2">
                    {entry.prompt || "(auto-analyze)"}
                  </Typography>
                  <Typography variant="caption">
                    {entry.action_count} actions suggested
                    {entry.approved !== undefined &&
                      ` • ${entry.approved ? "Approved" : "Rejected"}`}
                    {entry.applied && " • Applied"}
                  </Typography>
                </Paper>
              ))}
            </Stack>
          </Box>
        )}
      </Stack>
    </>
  );

  // Dialog mode
  if (onClose) {
    return (
      <Dialog
        open={open}
        onClose={onClose}
        maxWidth="md"
        fullWidth
        scroll="paper"
      >
        <DialogTitle>
          AI Assistant
          <IconButton
            onClick={onClose}
            sx={{
              position: "absolute",
              right: 8,
              top: 8,
            }}
          >
            <CloseIcon />
          </IconButton>
        </DialogTitle>
        <DialogContent dividers>{content}</DialogContent>
      </Dialog>
    );
  }

  // Standalone mode
  return (
    <Box sx={{ maxWidth: 800, mx: "auto", mt: 4 }}>
      <Paper elevation={3} sx={{ p: 3 }}>
        <Typography variant="h5" gutterBottom>
          AI Assistant
        </Typography>
        {content}
      </Paper>
    </Box>
  );
}
