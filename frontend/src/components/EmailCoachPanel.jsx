import { useState } from "react";
import { api } from "../api";
import { Gauge, AlertCircle } from "lucide-react";

/**
 * Email Coach panel — scores a reply draft on tone, clarity, length, persuasiveness.
 */
export default function EmailCoachPanel({ replyId, replyBody }) {
  const [score, setScore] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleScore = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.coachReply(replyId);
      setScore(res);
    } catch (e) {
      setError(e.message || "Failed to score");
    } finally {
      setLoading(false);
    }
  };

  const dimensions = [
    { key: "tone_score", label: "Tone", color: "#6366f1" },
    { key: "clarity_score", label: "Clarity", color: "#10b981" },
    { key: "length_score", label: "Length", color: "#f59e0b" },
    { key: "persuasiveness_score", label: "Persuasion", color: "#ec4899" },
  ];

  return (
    <div className="email-coach-panel">
      <div className="coach-header">
        <Gauge size={16} className="text-brand-600" />
        <span className="text-sm font-semibold text-slate-700 dark:text-slate-300">Email Coach</span>
        {!score && (
          <button onClick={handleScore} disabled={loading} className="coach-btn">
            {loading ? "Scoring…" : "Score This Reply"}
          </button>
        )}
      </div>

      {error && (
        <div className="flex items-center gap-2 text-xs text-red-600 mt-2">
          <AlertCircle size={14} /> {error}
        </div>
      )}

      {score && (
        <div className="mt-3 space-y-3">
          {/* Overall Score */}
          <div className="flex items-center justify-between">
            <span className="text-xs text-slate-500 dark:text-slate-400">Overall</span>
            <div className="flex items-center gap-2">
              <div className="coach-score-bar">
                <div
                  className={`coach-score-fill ${
                    score.overall >= 80 ? "bg-green-500" : score.overall >= 60 ? "bg-yellow-500" : "bg-red-500"
                  }`}
                  style={{ width: `${score.overall}%` }}
                />
              </div>
              <span className="text-lg font-bold text-slate-800 dark:text-slate-100">{score.overall}</span>
            </div>
          </div>

          {/* Dimension Scores */}
          <div className="grid grid-cols-2 gap-2">
            {dimensions.map((dim) => (
              <div key={dim.key} className="coach-dimension">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs text-slate-500 dark:text-slate-400">{dim.label}</span>
                  <span className="text-xs font-semibold text-slate-700 dark:text-slate-300">{score[dim.key]}</span>
                </div>
                <div className="coach-score-bar sm">
                  <div className="coach-score-fill" style={{ width: `${score[dim.key]}%`, background: dim.color }} />
                </div>
              </div>
            ))}
          </div>

          {/* Suggestions */}
          {score.suggestions && score.suggestions.length > 0 && (
            <div className="coach-suggestions">
              <div className="text-xs font-semibold text-slate-500 dark:text-slate-400 mb-1">Suggestions</div>
              {score.suggestions.map((s, i) => (
                <div key={i} className="text-xs text-slate-600 dark:text-slate-400 flex items-start gap-1.5">
                  <span className="text-brand-400 mt-0.5">→</span>
                  <span>{s}</span>
                </div>
              ))}
            </div>
          )}

          <button onClick={handleScore} disabled={loading} className="coach-btn w-full">
            {loading ? "Re-scoring…" : "Re-score"}
          </button>
        </div>
      )}
    </div>
  );
}
