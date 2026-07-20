import {
  AlertTriangle,
  ArrowUp,
  Minus,
  ArrowDown,
  Briefcase,
  User,
  CreditCard,
  LifeBuoy,
  Megaphone,
  Share2,
  ShieldAlert,
  CircleDot,
  Sparkles,
  CheckCheck,
  Clock3,
  Mailbox,
} from "lucide-react";
import { URGENCY_STYLES, CATEGORY_STYLES, STATUS_STYLES } from "../api";

export function UrgencyBadge({ urgency }) {
  const style = URGENCY_STYLES[urgency] || URGENCY_STYLES.normal;
  const icons = {
    urgent: <AlertTriangle size={11} />,
    high: <ArrowUp size={11} />,
    normal: <Minus size={11} />,
    low: <ArrowDown size={11} />,
  };
  return (
    <span className={`badge ${style}`}>
      {icons[urgency]}
      {urgency}
    </span>
  );
}

const CATEGORY_META = {
  work: { icon: Briefcase, label: "Work" },
  personal: { icon: User, label: "Personal" },
  billing: { icon: CreditCard, label: "Billing" },
  support: { icon: LifeBuoy, label: "Support" },
  marketing: { icon: Megaphone, label: "Marketing" },
  social: { icon: Share2, label: "Social" },
  security: { icon: ShieldAlert, label: "Security" },
  other: { icon: CircleDot, label: "Other" },
};

export function CategoryBadge({ category }) {
  if (!category) return null;
  const name = typeof category === "string" ? category : category.name;
  const label = typeof category === "string" ? category : category.label;
  const style = CATEGORY_STYLES[name] || CATEGORY_STYLES.other;
  const meta = CATEGORY_META[name] || CATEGORY_META.other;
  const Icon = meta.icon;
  return (
    <span className={`badge ${style}`}>
      <Icon size={11} />
      {label || meta.label}
    </span>
  );
}

const STATUS_META = {
  pending: { icon: Mailbox, style: "bg-slate-100 text-slate-600" },
  analyzed: { icon: Sparkles, style: "bg-blue-100 text-blue-700" },
  responded: { icon: CheckCheck, style: "bg-emerald-100 text-emerald-700" },
  closed: { icon: Clock3, style: "bg-slate-200 text-slate-600" },
};

export function StatusBadge({ status }) {
  const meta = STATUS_META[status] || STATUS_META.pending;
  const Icon = meta.icon;
  return (
    <span className={`badge ${meta.style}`}>
      <Icon size={11} />
      {status}
    </span>
  );
}

export function AIBadge({ used }) {
  if (!used) return null;
  return (
    <span
      className="badge bg-gradient-to-r from-violet-500 to-fuchsia-500 text-white shadow-sm"
      title="AI-assisted"
    >
      <Sparkles size={11} />
      AI
    </span>
  );
}
