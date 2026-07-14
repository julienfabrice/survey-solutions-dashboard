export default function SurveySelector({ surveys, selectedId, onChange }) {
  return (
    <div className="field-group">
      <label className="field-label" htmlFor="survey-select">
        Questionnaire
      </label>
      <select
        id="survey-select"
        value={selectedId || ""}
        onChange={(e) => onChange(e.target.value)}
        className="survey-selector"
      >
        <option value="" disabled>
          -- Choisir un questionnaire --
        </option>
        {surveys.map((s) => (
          <option key={`${s.questionnaire_id}-${s.version}`} value={s.questionnaire_id}>
            {s.title} (v{s.version})
          </option>
        ))}
      </select>
    </div>
  );
}
