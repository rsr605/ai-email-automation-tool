import { useState } from "react";
import { api } from "../api";
import IntentBadge from "./IntentBadge";

/**
 * AI summary + intent panel for an email.
 * Shows summary if already computed; offers "Summarize" button to generate.
 */
export default function AISummaryPanel({ email, onUpdate }) {
  const [summary, setSummary] = useState(email?.ai_summary || "");
  const [intent, setIntent] = useState(email?.intent || null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSummarize = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.summarizeEmail(email.id);
      setSummary(res.summary || "");
      if (res.intent) setIntent(res.intent);
      onUpdate?.({ ...email, ai_summary: res.summary, intent: res.intent });
    } catch (err) {
      setError("Failed to generate summary");
    } finally {
      setLoading(false);
    }
  };

  const handleAnalyze = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.analyzeEmail(email.id);
      if (res.intent) setIntent(res.intent);
      if (res.summary) setSummary(res.summary);
      onUpdate?.({ ...email, intent: res.intent, ai_summary: res.summary, sentiment: res.sentiment });
    } catch (err) {
      setError("Failed to analyze email");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="ai-summary-panel">
      <div className="ai-summary-header">
        <span className="ai-icon">🤖</span>
        <span className="ai-label">AI Insights</span>
        {intent && <IntentBadge intent={intent} />}
      </div>

      {summary && (
        <div className="ai-summary-text">
          <strong>Summary:</strong> {summary}
        </div>
      )}

      {error && <div className="ai-summary-error">{error}</div>}

      <div className="ai-summary-actions">
        {!summary && (
          <button className="btn btn-sm btn-ai" onClick={handleSummarize} disabled={loading}>
            {loading ? "Analyzing…" : "✨ Summarize"}
          </button>
        )}
        <button className="btn btn-sm btn-ai" onClick={handleAnalyze} disabled={loading}>
          {loading ? "Analyzing…" : "🔍 Full Analysis"}
        </button>
      </div>
    </div>
  );
}
