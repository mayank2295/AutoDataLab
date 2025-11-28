import { http, HttpResponse } from "msw";

declare global {
  // dev-only global used by MSW to track job progress
  var __JOB_PROGRESS__: Map<string, any> | undefined;
}

export const handlers = [
  http.post("/api/v1/upload", async () => {
    const jobId = "job-" + Math.random().toString(36).slice(2, 9);

    if (!globalThis.__JOB_PROGRESS__) globalThis.__JOB_PROGRESS__ = new Map();
    globalThis.__JOB_PROGRESS__.set(jobId, { created: Date.now() });

    await new Promise((resolve) => setTimeout(resolve, 400));
    return HttpResponse.json({
      job_id: jobId,
      filename: "uploaded.csv",
    });
  }),

  http.get("/api/v1/jobs/:jobId/status", ({ params }) => {
    const { jobId } = params as { jobId: string };
    const map = globalThis.__JOB_PROGRESS__ ?? new Map();
    const record = map.get(jobId);

    // compute simulated progress by elapsed time
    const created = record?.created ?? Date.now();
    const elapsedSec = Math.floor((Date.now() - created) / 1000);
    let status: "queued" | "running" | "done" = "queued";
    let progress = 0;
    const logs: string[] = [];

    if (elapsedSec < 2) {
      status = "queued";
      progress = 5;
      logs.push("Job queued");
    } else if (elapsedSec < 6) {
      status = "running";
      progress = 35;
      logs.push("Parsing file", "Cleaning in progress");
    } else if (elapsedSec < 10) {
      status = "running";
      progress = 80;
      logs.push("Generating EDA", "Training baseline models");
    } else {
      status = "done";
      progress = 100;
      logs.push("Completed: report generated");
    }

    const result =
      status === "done"
        ? {
            report_url: "/mock/artifacts/report.html",
            cleaned_csv: "/mock/artifacts/cleaned.csv",
            summary: {
              rows: 10000,
              columns: 15,
              missing_counts: { age: 200, income: 50 },
              top_n_unique: { gender: ["M", "F"] },
            },
            metrics: {
              task: "classification",
              model: "RandomForest",
              accuracy: 0.87,
              f1: 0.69,
            },
            charts: {
              corr_heatmap: null,
              top_features: ["feature_5", "feature_2"],
            },
          }
        : undefined;

    return HttpResponse.json({
      job_id: jobId,
      status,
      progress,
      logs,
      result,
    });
  }),
];
