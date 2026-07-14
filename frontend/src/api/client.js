import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({ baseURL: API_BASE_URL });

export async function fetchWorkspaces() {
  const { data } = await api.get("/api/workspaces");
  return data;
}

export async function fetchSurveys(workspace) {
  const { data } = await api.get("/api/surveys/", { params: { workspace } });
  return data;
}

export async function fetchSubmissions(questionnaireId, workspace) {
  const { data } = await api.get(`/api/data/${questionnaireId}`, { params: { workspace } });
  return data;
}

export async function syncQuestionnaire(questionnaireId, workspace) {
  const { data } = await api.post(`/api/sync/${questionnaireId}`, null, { params: { workspace } });
  return data;
}
