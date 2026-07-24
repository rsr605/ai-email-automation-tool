import { INTENT_STYLES, INTENT_LABELS } from "../api";

export default function IntentBadge({ intent }) {
  if (!intent || intent === "other") return null;
  const label = INTENT_LABELS[intent] || intent;
  const style = INTENT_STYLES[intent] || INTENT_STYLES.other;
  return (
    <span className={`badge ${style}`} title={`Sender intent: ${intent}`}>
      {label}
    </span>
  );
}
