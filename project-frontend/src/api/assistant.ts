const API_BASE = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export async function askAssistant(
  jobId: string,
  prompt?: string,
  consentSendSample = false,
  preview = true,
  autoApply = false
) {
  const res = await fetch(`${API_BASE}/api/v1/assistant`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      job_id: jobId,
      prompt: prompt || null, // null triggers auto-analyze
      consent_send_sample: consentSendSample,
      sample_size: 20,
      preview,
      auto_apply: autoApply,
    }),
  });

  if (!res.ok) {
    const error = await res.text();
    throw new Error(error);
  }

  return res.json();
}

export async function applyAssistantActions(
  jobId: string,
  actions: any[],
  runName?: string
) {
  const res = await fetch(`${API_BASE}/api/v1/assistant/apply`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      job_id: jobId,
      actions,
      run_name: runName,
    }),
  });

  if (!res.ok) {
    const error = await res.text();
    throw new Error(error);
  }

  return res.json();
}

export async function getAssistantHistory(jobId: string, limit = 10) {
  const res = await fetch(
    `${API_BASE}/api/v1/assistant/history/${jobId}?limit=${limit}`
  );

  if (!res.ok) {
    const error = await res.text();
    throw new Error(error);
  }

  return res.json();
}
