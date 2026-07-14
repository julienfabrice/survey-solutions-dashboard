import { useCallback, useEffect, useState } from "react";
import { fetchSubmissions, fetchSurveys, fetchWorkspaces, syncQuestionnaire } from "./api/client";
import DynamicTable from "./components/DynamicTable";
import SurveySelector from "./components/SurveySelector";
import WorkspaceSelector from "./components/WorkspaceSelector";

const AUTO_REFRESH_MS = 60_000; // 60 secondes

export default function App() {
  const [workspaces, setWorkspaces] = useState([]);
  const [selectedWorkspace, setSelectedWorkspace] = useState("");

  const [surveys, setSurveys] = useState([]);
  const [selectedId, setSelectedId] = useState("");

  const [columns, setColumns] = useState([]);
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [lastUpdated, setLastUpdated] = useState(null);

  const [syncing, setSyncing] = useState(false);
  const [syncStatus, setSyncStatus] = useState(null);

  useEffect(() => {
    fetchWorkspaces()
      .then(setWorkspaces)
      .catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    if (!selectedWorkspace) return;
    setSelectedId("");
    setColumns([]);
    setRows([]);
    setSyncStatus(null);
    fetchSurveys(selectedWorkspace)
      .then(setSurveys)
      .catch((err) => setError(err.message));
  }, [selectedWorkspace]);

  const loadSubmissions = useCallback(async () => {
    if (!selectedWorkspace || !selectedId) return;
    setLoading(true);
    setError(null);
    try {
      const data = await fetchSubmissions(selectedId, selectedWorkspace);
      setColumns(data.columns);
      setRows(data.rows);
      setLastUpdated(new Date());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [selectedWorkspace, selectedId]);

  useEffect(() => {
    loadSubmissions();
  }, [loadSubmissions]);

  useEffect(() => {
    if (!selectedId) return;
    const interval = setInterval(loadSubmissions, AUTO_REFRESH_MS);
    return () => clearInterval(interval);
  }, [selectedId, loadSubmissions]);

  const handleSync = useCallback(async () => {
    if (!selectedWorkspace || !selectedId) return;
    setSyncing(true);
    setSyncStatus(null);
    setError(null);
    try {
      const result = await syncQuestionnaire(selectedId, selectedWorkspace);
      setSyncStatus(
        `${result.synced}/${result.total_found} entretiens synchronisés vers MySQL` +
          (result.errors.length ? ` (${result.errors.length} erreur(s))` : "")
      );
    } catch (err) {
      setError(err.message);
    } finally {
      setSyncing(false);
    }
  }, [selectedWorkspace, selectedId]);

  const selectedSurveyTitle = surveys.find((s) => s.questionnaire_id === selectedId)?.title;

  return (
    <div className="app">
      <header className="ledger-header">
        <p className="eyebrow">Survey Solutions · Registre de terrain</p>
        <h1>Formulaires soumis</h1>
        <p className="subtitle">Suivi automatique des entretiens collectés sur le terrain</p>
      </header>

      <div className="controls">
        <WorkspaceSelector
          workspaces={workspaces}
          selectedName={selectedWorkspace}
          onChange={setSelectedWorkspace}
        />
        <SurveySelector surveys={surveys} selectedId={selectedId} onChange={setSelectedId} />
        <button className="refresh-btn" onClick={loadSubmissions} disabled={!selectedId || loading}>
          {loading ? "Actualisation…" : "Actualiser"}
        </button>
        <button
          className="refresh-btn sync-btn"
          onClick={handleSync}
          disabled={!selectedId || syncing}
        >
          {syncing ? "Synchronisation…" : "Synchroniser vers MySQL"}
        </button>
        {lastUpdated && (
          <span className="last-updated">Mis à jour à {lastUpdated.toLocaleTimeString()}</span>
        )}
      </div>

      {syncStatus && <p className="sync-status">{syncStatus}</p>}

      {selectedId && (
        <div className="stats-strip">
          <div className="stat">
            <span className="stat-value">{rows.length}</span>
            <span className="stat-label">Entretiens affichés</span>
          </div>
          <div className="stat">
            <span className="stat-value">{columns.length}</span>
            <span className="stat-label">Colonnes détectées</span>
          </div>
          {selectedSurveyTitle && (
            <div className="stat">
              <span className="stat-value">{selectedSurveyTitle}</span>
              <span className="stat-label">Questionnaire</span>
            </div>
          )}
        </div>
      )}

      {error && <p className="error">Erreur : {error}</p>}

      <DynamicTable columns={columns} rows={rows} />
    </div>
  );
}
