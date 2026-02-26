import { useState, useEffect } from "react";
import { fetchHealth, fetchGenerate, type GenerateRes } from "./api";

export default function App() {
  const [health, setHealth] = useState<{ status: string } | null>(null);
  const [healthError, setHealthError] = useState<string | null>(null);
  const [brand, setBrand] = useState("");
  const [event, setEvent] = useState("");
  const [context, setContext] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<GenerateRes | null>(null);
  const [submitError, setSubmitError] = useState<string | null>(null);

  // 页面加载时请求 /health，确认后端是否可用
  useEffect(() => {
    fetchHealth()
      .then((data) => {
        setHealth(data);
        setHealthError(null);
      })
      .catch((e) => {
        setHealth(null);
        setHealthError(e.message || "无法连接后端");
      });
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitError(null);
    setResult(null);
    if (!brand.trim() || !event.trim() || !context.trim()) {
      setSubmitError("请填写 brand / event / context");
      return;
    }
    setLoading(true);
    try {
      const data = await fetchGenerate({
        brand: brand.trim(),
        event: event.trim(),
        context: context.trim(),
      });
      setResult(data);
    } catch (err) {
      setSubmitError(err instanceof Error ? err.message : "请求失败");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <h1>Serai AI – 前后端打通 Demo</h1>

      <div className="status">
        {health && <span className="ok">后端状态: {health.status}（已连接）</span>}
        {healthError && <span className="err">后端: {healthError}</span>}
      </div>

      <form className="form" onSubmit={handleSubmit}>
        <label>Brand</label>
        <input
          value={brand}
          onChange={(e) => setBrand(e.target.value)}
          placeholder="例如: Nike"
        />
        <label>Event</label>
        <input
          value={event}
          onChange={(e) => setEvent(e.target.value)}
          placeholder="例如: 春季上新"
        />
        <label>Context</label>
        <textarea
          value={context}
          onChange={(e) => setContext(e.target.value)}
          placeholder="例如: 主打小红书，预算有限"
        />
        <button type="submit" className="btn" disabled={loading}>
          {loading ? "请求中…" : "调用 POST /generate"}
        </button>
      </form>

      {submitError && <div className="status err">{submitError}</div>}
      {result && (
        <div className="result">
          <h3>summary</h3>
          {result.summary}
          <h3>risks</h3>
          {result.risks.join("\n")}
          <h3>recommendation</h3>
          {result.recommendation}
        </div>
      )}
    </div>
  );
}
