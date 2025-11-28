import { useQuery } from "@tanstack/react-query";
import { getJson } from "../api/client";

type JobStatus = {
  job_id: string;
  status: "queued" | "running" | "done" | "failed";
  progress?: number;
  logs?: string[];
  result?: any;
  ai_result?: {
    report_url?: string;
    cleaned_csv?: string;
    actions_applied?: any[];
    model_info?: any;
    summary?: any;
  };
};

export function useJobStatus(jobId: string | undefined) {
  return useQuery({
    queryKey: ["jobStatus", jobId],
    queryFn: () =>
      getJson(`/api/v1/jobs/${jobId}/status`) as Promise<JobStatus>,
    enabled: !!jobId,
    refetchInterval: (data) => {
      if (!data) return 2000; // poll every 2s while no data
      if (data.status === "running") return 2000;
      if (data.status === "queued") return 2000;
      return false; // stop polling when done/failed
    },
    refetchOnWindowFocus: false,
  });
}
