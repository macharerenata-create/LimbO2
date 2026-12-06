const LABELS = { normal: "Normal", warning: "Warning", critical: "Critical" };

export default function AlertBadge({ level }) {
  if (!level) return <span className="badge badge-none">—</span>;
  return <span className={`badge badge-${level}`}>{LABELS[level] || level}</span>;
}
