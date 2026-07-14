export default function WorkspaceSelector({ workspaces, selectedName, onChange }) {
  return (
    <div className="field-group">
      <label className="field-label" htmlFor="workspace-select">
        Workspace
      </label>
      <select
        id="workspace-select"
        value={selectedName || ""}
        onChange={(e) => onChange(e.target.value)}
        className="workspace-selector"
      >
        <option value="" disabled>
          -- Choisir un workspace --
        </option>
        {workspaces.map((w) => (
          <option key={w.name} value={w.name}>
            {w.display_name}
          </option>
        ))}
      </select>
    </div>
  );
}
