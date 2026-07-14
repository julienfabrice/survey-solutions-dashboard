const STATUS_MAP = {
  COMPLETED: { label: "Terminé", variant: "completed" },
  APPROVEDBYSUPERVISOR: { label: "Approuvé (équipe)", variant: "approved" },
  APPROVEDBYHEADQUARTERS: { label: "Approuvé (QG)", variant: "approved" },
  REJECTEDBYSUPERVISOR: { label: "Rejeté (équipe)", variant: "rejected" },
  REJECTEDBYHEADQUARTERS: { label: "Rejeté (QG)", variant: "rejected" },
  CREATED: { label: "Créé", variant: "pending" },
  READYFORINTERVIEW: { label: "Prêt", variant: "pending" },
  INTERVIEWERASSIGNED: { label: "Assigné", variant: "pending" },
  SUPERVISORASSIGNED: { label: "Assigné équipe", variant: "pending" },
  SENTTOCAPI: { label: "Envoyé CAPI", variant: "pending" },
  RESTARTED: { label: "Redémarré", variant: "other" },
  RESTORED: { label: "Restauré", variant: "other" },
  DELETED: { label: "Supprimé", variant: "other" },
};

function StatusStamp({ value }) {
  if (!value) return null;
  const key = String(value).toUpperCase();
  const meta = STATUS_MAP[key] || { label: value, variant: "other" };
  return <span className={`status-stamp status-stamp--${meta.variant}`}>{meta.label}</span>;
}

export default function DynamicTable({ columns, rows }) {
  if (!columns.length) {
    return (
      <p className="empty-state">
        Aucune soumission trouvée pour ce questionnaire. Choisis un autre workspace ou
        questionnaire, ou reviens une fois des formulaires soumis.
      </p>
    );
  }

  return (
    <div className="table-wrapper">
      <table className="dynamic-table">
        <thead>
          <tr>
            {columns.map((col) => (
              <th key={col}>{col}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, idx) => (
            <tr key={row.interview_id || idx}>
              {columns.map((col) => (
                <td key={col}>
                  {col === "status" ? <StatusStamp value={row[col]} /> : formatValue(row[col])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function formatValue(value) {
  if (value === undefined || value === null || value === "") return "—";
  if (Array.isArray(value)) return value.join(", ");
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}
