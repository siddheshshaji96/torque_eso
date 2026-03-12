import { CheckCircle, AlertTriangle, XCircle } from "lucide-react";

export default function EventDetails({ events, loading }) {
  if (loading) return <p className="text-sm text-gray-400">Loading...</p>;
  if (!events || events.length === 0) return <p className="text-sm text-gray-400">No data</p>;

  // --- Determine overall status ---
  const statuses = events.map(e => Number(e.status));
  const allZero = statuses.length ? statuses.every(s => s === 0) : true;
  const allOne = statuses.length && statuses.every(s => s === 1);
  let signal = { color: "text-yellow-500", icon: <AlertTriangle size={18} /> };

  if (allOne) signal = { color: "text-green-500", icon: <CheckCircle size={18} /> };
  else if (allZero) signal = { color: "text-red-500", icon: <XCircle size={18} /> };

  const tooltip = events
    .filter(e => Number(e.status) === 0)
    .map(e => e.block)
    .join(", ") || "No errors";

  return (
    <div className="flex items-center space-x-1 text-xs text-gray-500">
      <span className={signal.color} title={tooltip}>{signal.icon}</span>
    </div>
  );
}
