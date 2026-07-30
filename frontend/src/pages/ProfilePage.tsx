import { useState, useEffect, useRef } from "react";
import { api } from "../api/client";

const PLACEHOLDER = `## Про мене
Ім'я: Іван, 30 років
Характер: інтроверт, люблю планування, схильний до перфекціонізму
Хобі: велоспорт, читання фантастики, кулінарія
Робота: розробник програмного забезпечення
Цінності: сімʼя, розвиток, стабільність

## Про дружину
Ім'я: Марія, 28 років
Характер: екстраверт, спонтанна, творча
Хобі: малювання, йога, подорожі
Робота: дизайнер
Цінності: свобода, творчість, нові враження

## Відвідані місця
- Відпочинок: Відень (2023), Барселона (2024)
- Улюблені ресторани: ...
- Місця де хочемо побувати: Японія, Португалія

## Наші звички та патерни
- Суперечки зазвичай через: планування vs спонтанність
- Добре спрацьовує: обговорення ввечері за чаєм
- Фінанси: спільний бюджет на великі витрати`;

export function ProfilePage() {
  const [content, setContent] = useState("");
  const [savedAt, setSavedAt] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [status, setStatus] = useState<"idle" | "saved" | "error">("idle");
  const statusTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    api.getProfile().then((data) => {
      setContent(data.content);
      setSavedAt(data.updated_at);
    }).finally(() => setLoading(false));
  }, []);

  const handleSave = async () => {
    setSaving(true);
    setStatus("idle");
    try {
      const data = await api.saveProfile(content);
      setSavedAt(data.updated_at);
      setStatus("saved");
    } catch {
      setStatus("error");
    } finally {
      setSaving(false);
      if (statusTimer.current) clearTimeout(statusTimer.current);
      statusTimer.current = setTimeout(() => setStatus("idle"), 3000);
    }
  };

  const formatDate = (iso: string | null) => {
    if (!iso) return null;
    return new Date(iso).toLocaleString("uk-UA", {
      day: "2-digit", month: "2-digit", year: "numeric",
      hour: "2-digit", minute: "2-digit",
    });
  };

  return (
    <div className="profilePageContainer">
      <div className="profilePageHeader">
        <div>
          <h1 className="profilePageTitle">Профіль</h1>
          <p className="profilePageSubtitle">
            Опишіть себе та партнера — ця інформація додається до контексту кожного запиту до асистента
          </p>
        </div>
        <div className="profileHeaderActions">
          {savedAt && (
            <span className="profileSavedAt">Збережено: {formatDate(savedAt)}</span>
          )}
          <button
            className="btn-primary profileSaveBtn"
            onClick={handleSave}
            disabled={saving || loading}
          >
            {saving ? "Зберігаю..." : "Зберегти"}
          </button>
        </div>
      </div>

      {status === "saved" && (
        <div className="success-message profileStatusMsg">Профіль збережено</div>
      )}
      {status === "error" && (
        <div className="error-message profileStatusMsg">Помилка збереження</div>
      )}

      <div className="profileEditorWrapper card">
        <div className="profileEditorToolbar">
          <span className="profileEditorLabel">Контекстний промпт</span>
          <span className="profileEditorHint">Вільний формат — пишіть як вам зручно</span>
        </div>
        <textarea
          className="profileEditor"
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder={PLACEHOLDER}
          disabled={loading}
          spellCheck={false}
        />
        <div className="profileEditorFooter">
          <span className="profileCharCount">{content.length} символів</span>
        </div>
      </div>

      <div className="profileTipsSection">
        <h2 className="profileTipsTitle">Що варто включити</h2>
        <div className="profileTipsGrid">
          {TIPS.map((tip) => (
            <div key={tip.title} className="profileTipCard card">
              <span className="profileTipIcon">{tip.icon}</span>
              <div>
                <div className="profileTipTitle">{tip.title}</div>
                <div className="profileTipDesc">{tip.desc}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <style>{`
        .profilePageContainer { max-width: 820px; margin: 0 auto; padding: 40px 20px; }
        .profilePageHeader { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; margin-bottom: 20px; flex-wrap: wrap; }
        .profilePageTitle { font-size: 26px; font-weight: 700; margin-bottom: 6px; }
        .profilePageSubtitle { color: var(--color-text-muted); font-size: 14px; line-height: 1.5; max-width: 520px; }
        .profileHeaderActions { display: flex; align-items: center; gap: 14px; flex-shrink: 0; }
        .profileSavedAt { font-size: 12px; color: var(--color-text-muted); white-space: nowrap; }
        .profileSaveBtn { padding: 9px 24px; font-size: 14px; }
        .profileStatusMsg { margin-bottom: 16px; }

        .profileEditorWrapper { padding: 0; overflow: hidden; }
        .profileEditorToolbar {
          display: flex; align-items: center; justify-content: space-between;
          padding: 10px 16px; border-bottom: 1px solid var(--color-border);
          background: var(--color-surface-raised);
        }
        .profileEditorLabel { font-size: 12px; font-weight: 600; color: var(--color-primary); text-transform: uppercase; letter-spacing: 0.4px; }
        .profileEditorHint { font-size: 12px; color: var(--color-text-muted); }
        .profileEditor {
          width: 100%; min-height: 360px; border: none; border-radius: 0;
          background: var(--color-surface); padding: 16px;
          font-family: "JetBrains Mono", "Fira Mono", monospace; font-size: 13px;
          line-height: 1.7; resize: vertical; color: var(--color-text);
        }
        .profileEditor:focus { outline: none; border-color: transparent; }
        .profileEditorFooter {
          padding: 6px 16px; border-top: 1px solid var(--color-border);
          background: var(--color-surface-raised);
        }
        .profileCharCount { font-size: 11px; color: var(--color-text-muted); }

        .profileTipsSection { margin-top: 32px; }
        .profileTipsTitle { font-size: 14px; font-weight: 600; color: var(--color-text-muted); margin-bottom: 14px; text-transform: uppercase; letter-spacing: 0.4px; }
        .profileTipsGrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 12px; }
        .profileTipCard { display: flex; align-items: flex-start; gap: 12px; padding: 14px; }
        .profileTipIcon { font-size: 20px; flex-shrink: 0; }
        .profileTipTitle { font-size: 13px; font-weight: 600; margin-bottom: 3px; }
        .profileTipDesc { font-size: 12px; color: var(--color-text-muted); line-height: 1.4; }
      `}</style>
    </div>
  );
}

const TIPS = [
  { icon: "👤", title: "Особистість", desc: "Вік, характер, цінності, сильні сторони та типові реакції" },
  { icon: "❤️", title: "Партнер", desc: "Аналогічна інформація про вашого партнера / дружину" },
  { icon: "🎯", title: "Хобі та інтереси", desc: "Що подобається кожному — допомагає з порадами дозвілля" },
  { icon: "✈️", title: "Подорожі", desc: "Відвідані місця, стиль відпочинку, що сподобалось" },
  { icon: "💰", title: "Фінанси", desc: "Підхід до бюджету, фінансові пріоритети та звички" },
  { icon: "🔄", title: "Патерни стосунків", desc: "Типові точки напруги та що добре спрацьовує" },
];
