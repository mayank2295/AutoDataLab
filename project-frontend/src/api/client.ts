// Base URL for the backend API
const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function postFile(url: string, file: File) {
  const form = new FormData();
  form.append("file", file, file.name);

  // Use absolute URL if url starts with /, otherwise use as-is
  const fullUrl = url.startsWith("/") ? `${API_BASE_URL}${url}` : url;

  const res = await fetch(fullUrl, {
    method: "POST",
    body: form,
  });

  if (!res.ok) {
    const txt = await res.text();
    throw new Error(`Upload failed: ${res.status} ${txt}`);
  }
  return res.json();
}

export async function getJson(url: string) {
  // Use absolute URL if url starts with /, otherwise use as-is
  const fullUrl = url.startsWith("/") ? `${API_BASE_URL}${url}` : url;

  const res = await fetch(fullUrl);
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(`Request failed: ${res.status} ${txt}`);
  }
  return res.json();
}
