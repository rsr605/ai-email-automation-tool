/**
 * Priority score badge — shows a colored indicator for the 0-100 priority score.
 */
export default function PriorityBadge({ score }) {
  if (score == null || score === undefined) return null;

  let label, colorClass, icon;
  if (score >= 80) {
    label = "Critical";
    colorClass = "bg-red-50 text-red-700 border-red-200 dark:bg-red-900/30 dark:text-red-400";
    icon = "🔴";
  } else if (score >= 60) {
    label = "High";
    colorClass = "bg-orange-50 text-orange-700 border-orange-200 dark:bg-orange-900/30 dark:text-orange-400";
    icon = "🟠";
  } else if (score >= 30) {
    label = "Medium";
    colorClass = "bg-yellow-50 text-yellow-700 border-yellow-200 dark:bg-yellow-900/30 dark:text-yellow-400";
    icon = "🟡";
  } else {
    label = "Low";
    colorClass = "bg-slate-50 text-slate-500 border-slate-200 dark:bg-slate-700 dark:text-slate-400";
    icon = "⚪";
  }

  return (
    <span className={`badge border ${colorClass}`} title={`Priority score: ${score}/100`}>
      {icon} {label} ({score})
    </span>
  );
}
