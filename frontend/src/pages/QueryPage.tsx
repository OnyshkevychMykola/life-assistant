import { useState } from "react";
import { api, QueryResult } from "../api/client";
import { SituationCard } from "../components/SituationCard";

export function QueryPage() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<QueryResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim()) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const data = await api.query(question.trim());
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Помилка запиту");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="queryPageContainer">
      <div className="queryPageHeader">
        <h1 className="queryPageTitle">Запитати асистента</h1>
        <p className="queryPageSubtitle">
          Опишіть поточну ситуацію або дилему — асистент знайде схожі випадки з вашого досвіду
        </p>
      </div>

      <form onSubmit={handleSubmit} className="queryForm">
        <textarea
          className="queryInput"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Наприклад: Не можемо домовитись де провести відпустку цього літа..."
          rows={4}
          disabled={loading}
        />
        <button type="submit" className="btn-primary querySubmitBtn" disabled={loading || !question.trim()}>
          {loading ? "Шукаю..." : "Знайти схожі ситуації"}
        </button>
      </form>

      {error && <div className="error-message">{error}</div>}

      {result && (
        <div className="queryResults">
          <div className="queryAnswerCard card">
            <div className="queryAnswerLabel">Порада асистента</div>
            <p className="queryAnswerText">{result.answer}</p>
          </div>

          {result.situations.length > 0 && (
            <div className="querySimilarSection">
              <h2 className="querySimilarTitle">
                Знайдено {result.situations.length} схожих ситуацій
              </h2>
              {result.situations.map((s) => (
                <SituationCard key={s.id} situation={s} highlighted />
              ))}
            </div>
          )}
        </div>
      )}

      <style>{`
        .queryPageContainer { max-width: 760px; margin: 0 auto; padding: 40px 20px; }
        .queryPageHeader { margin-bottom: 28px; }
        .queryPageTitle { font-size: 26px; font-weight: 700; margin-bottom: 8px; }
        .queryPageSubtitle { color: var(--color-text-muted); font-size: 15px; line-height: 1.5; }
        .queryForm { display: flex; flex-direction: column; gap: 12px; margin-bottom: 24px; }
        .queryInput { font-size: 15px; line-height: 1.6; padding: 14px; }
        .querySubmitBtn { align-self: flex-end; padding: 10px 28px; font-size: 15px; }
        .queryResults { display: flex; flex-direction: column; gap: 24px; }
        .queryAnswerCard { border-color: var(--color-primary); }
        .queryAnswerLabel { font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; color: var(--color-primary); margin-bottom: 12px; font-weight: 600; }
        .queryAnswerText { font-size: 15px; line-height: 1.7; white-space: pre-wrap; }
        .querySimilarTitle { font-size: 16px; font-weight: 600; margin-bottom: 16px; color: var(--color-text-muted); }
      `}</style>
    </div>
  );
}
