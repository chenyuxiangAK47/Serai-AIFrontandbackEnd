/**
 * 与后端打通：调用 GET /health 和 POST /generate
 * 后端默认运行在 http://localhost:8000，可通过 .env 的 VITE_API_URL 修改
 */
const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export type HealthRes = { status: string; version?: string };

export async function fetchHealth(): Promise<HealthRes> {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error(`health: ${res.status}`);
  return res.json();
}

export type GenerateReq = { brand: string; event: string; context: string };
export type GenerateRes = { summary: string; risks: string[]; recommendation: string };

export async function fetchGenerate(payload: GenerateReq): Promise<GenerateRes> {
  const res = await fetch(`${API_BASE}/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    const msg = data?.error?.message || data?.detail || res.statusText;
    throw new Error(msg);
  }
  return data as GenerateRes;
}
