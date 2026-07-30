import { Situation } from "../api/client";

interface Props {
  situation: Situation;
  onDelete?: (id: string) => void;
  highlighted?: boolean;
}

const CATEGORY_LABELS: Record<string, string> = {
  finances: "Фінанси",
  vacation: "Відпустка",
  household: "Побут",
  communication: "Комунікація",
  family: "Сімʼя",
  health: "Здоровʼя",
  work: "Робота",
  other: "Інше",
};

export function SituationCard({ situation, onDelete, highlighted }: Props) {
  const fmtDate = (iso: string) =>
    new Date(iso).toLocaleDateString("uk-UA", { day: "numeric", month: "long", year: "numeric" });

  return (
    <div className={`situationCard card ${highlighted ? "situationCardHighlighted" : ""}`}>
      <div className="situationCardHeader">
        <div className="situationCardMeta">
          <span className="situationCardDate">{fmtDate(situation.date)}</span>
          {situation.category && (
            <span className="situationCardCategory">
              {CATEGORY_LABELS[situation.category] || situation.category}
            </span>
          )}
        </div>
        {onDelete && (
          <button className="btn-danger" onClick={() => onDelete(situation.id)}>
            Видалити
          </button>
        )}
      </div>

      {situation.title && <h3 className="situationCardTitle">{situation.title}</h3>}

      <p className="situationCardText">{situation.situation}</p>

      {situation.decision && (
        <div className="situationCardSection">
          <span className="situationCardLabel">Рішення</span>
          <p>{situation.decision}</p>
        </div>
      )}

      {situation.outcome && (
        <div className="situationCardSection situationCardOutcome">
          <span className="situationCardLabel">Результат</span>
          <p>{situation.outcome}</p>
        </div>
      )}

      {situation.tags.length > 0 && (
        <div className="situationCardTags">
          {situation.tags.map((t) => (
            <span key={t} className="tag">{t}</span>
          ))}
        </div>
      )}

      <style>{`
        .situationCard { margin-bottom: 14px; transition: border-color 0.2s; }
        .situationCardHighlighted { border-color: var(--color-primary); }
        .situationCardHeader { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px; }
        .situationCardMeta { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
        .situationCardDate { font-size: 13px; color: var(--color-accent); font-weight: 600; }
        .situationCardCategory {
          font-size: 11px; background: rgba(108,142,247,0.15);
          color: var(--color-primary); border-radius: 20px; padding: 2px 10px;
        }
        .situationCardTitle { font-size: 16px; font-weight: 600; margin-bottom: 8px; color: var(--color-text); }
        .situationCardText { color: var(--color-text-muted); font-size: 14px; line-height: 1.6; margin-bottom: 12px; }
        .situationCardSection { margin-bottom: 10px; }
        .situationCardOutcome { padding-left: 10px; border-left: 3px solid var(--color-success); }
        .situationCardLabel { display: block; font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; color: var(--color-text-muted); margin-bottom: 4px; }
        .situationCardSection p { font-size: 14px; line-height: 1.5; }
        .situationCardTags { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
      `}</style>
    </div>
  );
}
