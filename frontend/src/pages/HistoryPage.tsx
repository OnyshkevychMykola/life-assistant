import { useState, useEffect } from "react";
import { api, Situation } from "../api/client";
import { SituationCard } from "../components/SituationCard";

export function HistoryPage() {
  const [situations, setSituations] = useState<Situation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadSituations = async () => {
    try {
      const data = await api.listSituations();
      setSituations(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Помилка завантаження");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSituations();
  }, []);

  const handleDelete = async (id: string) => {
    if (!confirm("Видалити цю ситуацію?")) return;
    await api.deleteSituation(id);
    setSituations((prev) => prev.filter((s) => s.id !== id));
  };

  return (
    <div className="historyPageContainer">
      <div className="historyPageHeader">
        <h1 className="historyPageTitle">Історія ситуацій</h1>
        <span className="historyPageCount">{situations.length} записів</span>
      </div>

      {loading && <p className="historyLoading">Завантаження...</p>}
      {error && <div className="error-message">{error}</div>}

      {!loading && situations.length === 0 && (
        <div className="historyEmptyState card">
          <p className="historyEmptyText">База знань порожня</p>
          <p className="historyEmptyHint">Додайте першу ситуацію, щоб асистент міг навчитись на вашому досвіді</p>
        </div>
      )}

      <div className="historyList">
        {situations.map((s) => (
          <SituationCard key={s.id} situation={s} onDelete={handleDelete} />
        ))}
      </div>

      <style>{`
        .historyPageContainer { max-width: 760px; margin: 0 auto; padding: 40px 20px; }
        .historyPageHeader { display: flex; align-items: baseline; gap: 14px; margin-bottom: 28px; }
        .historyPageTitle { font-size: 26px; font-weight: 700; }
        .historyPageCount { font-size: 14px; color: var(--color-text-muted); }
        .historyLoading { color: var(--color-text-muted); font-size: 15px; }
        .historyEmptyState { text-align: center; padding: 48px; }
        .historyEmptyText { font-size: 17px; font-weight: 600; margin-bottom: 8px; }
        .historyEmptyHint { color: var(--color-text-muted); font-size: 14px; }
        .historyList { display: flex; flex-direction: column; }
      `}</style>
    </div>
  );
}
