import { SENTIMENT_STYLES, SENTIMENT_ICONS } from "../api";

export default function SentimentBadge({ sentiment }) {
  if (!sentiment) return null;
  return (
    <span
      className={`badge ${SENTIMENT_STYLES[sentiment] || SENTIMENT_STYLES.unanalyzed}`}
      title={`Sentiment: ${sentiment}`}
    >
      <span>{SENTIMENT_ICONS[sentiment] || "—"}</span>
      <span className="capitalize">{sentiment}</span>
    </span>
  );
}
