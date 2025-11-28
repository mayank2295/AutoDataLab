import { useMutation } from "@tanstack/react-query";
import { postFile } from "../api/client";

type UploadResponse = { job_id: string; filename?: string };

export function useUpload() {
  return useMutation({
    mutationFn: (file: File) =>
      postFile("/api/v1/upload", file) as Promise<UploadResponse>,
  });
}
