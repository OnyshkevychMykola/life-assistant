import { useState, useRef } from "react";
import { api, SituationPayload } from "../api/client";

const CATEGORIES = [
  { value: "", label: "— Оберіть категорію —" },
  { value: "finances", label: "Фінанси" },
  { value: "vacation", label: "Відпустка" },
  { value: "household", label: "Побут" },
  { value: "communication", label: "Комунікація" },
  { value: "family", label: "Сімʼя" },
  { value: "health", label: "Здоровʼя" },
  { value: "work", label: "Робота" },
  { value: "other", label: "Інше" },
];

const emptyForm: SituationPayload = {
  date: new Date().toISOString().split("T")[0],
  title: "",
  situation: "",
  context: "",
  decision: "",
  outcome: "",
  category: "",
  tags: [],
};

export function AddSituationPage() {
  const [form, setForm] = useState<SituationPayload>(emptyForm);
  const [tagsInput, setTagsInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [uploadLoading, setUploadLoading] = useState(false);
  const [success, setSuccess] = useState("");
  const [error, setError] = useState("");
  const fileRef = useRef<HTMLInputElement>(null);

  const update = (field: keyof SituationPayload) => (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>
  ) => setForm((f) => ({ ...f, [field]: e.target.value }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    if (!form.situation.trim()) {
      setError("Опис ситуації є обовʼязковим");
      return;
    }
    setLoading(true);
    try {
      const tags = tagsInput
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean);
      await api.createSituation({ ...form, tags });
      setSuccess("Ситуацію успішно збережено!");
      setForm(emptyForm);
      setTagsInput("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Помилка збереження");
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError("");
    setSuccess("");
    setUploadLoading(true);
    try {
      await api.uploadSituation(file);
      setSuccess(`Файл "${file.name}" успішно оброблено та збережено!`);
      if (fileRef.current) fileRef.current.value = "";
    } catch (err) {
      setError(err instanceof Error ? err.message : "Помилка завантаження файлу");
    } finally {
      setUploadLoading(false);
    }
  };

  return (
    <div className="addPageContainer">
      <div className="addPageHeader">
        <h1 className="addPageTitle">Додати ситуацію</h1>
        <p className="addPageSubtitle">Запишіть досвід, щоб асистент міг використати його в майбутньому</p>
      </div>

      <div className="addPageTabs">
        <div className="addTabSection">
          <h2 className="addTabTitle">Ввести вручну</h2>

          {success && <div className="success-message">{success}</div>}
          {error && <div className="error-message">{error}</div>}

          <form onSubmit={handleSubmit} className="addForm">
            <div className="addFormRow">
              <div className="addFormField">
                <label>Дата *</label>
                <input type="date" value={form.date} onChange={update("date")} required />
              </div>
              <div className="addFormField addFormFieldGrow">
                <label>Категорія</label>
                <select value={form.category} onChange={update("category")}>
                  {CATEGORIES.map((c) => (
                    <option key={c.value} value={c.value}>{c.label}</option>
                  ))}
                </select>
              </div>
            </div>

            <div className="addFormField">
              <label>Назва</label>
              <input type="text" value={form.title} onChange={update("title")} placeholder="Коротка назва ситуації" />
            </div>

            <div className="addFormField">
              <label>Опис ситуації *</label>
              <textarea
                value={form.situation}
                onChange={update("situation")}
                placeholder="Що сталось? Яка дилема?"
                rows={4}
                required
              />
            </div>

            <div className="addFormField">
              <label>Контекст</label>
              <textarea
                value={form.context}
                onChange={update("context")}
                placeholder="Додаткові деталі, чому так склалось..."
                rows={3}
              />
            </div>

            <div className="addFormField">
              <label>Рішення</label>
              <textarea
                value={form.decision}
                onChange={update("decision")}
                placeholder="Що вирішили в результаті?"
                rows={2}
              />
            </div>

            <div className="addFormField">
              <label>Результат</label>
              <textarea
                value={form.outcome}
                onChange={update("outcome")}
                placeholder="Чим завершилось через якийсь час?"
                rows={2}
              />
            </div>

            <div className="addFormField">
              <label>Теги (через кому)</label>
              <input
                type="text"
                value={tagsInput}
                onChange={(e) => setTagsInput(e.target.value)}
                placeholder="відпустка, компроміс, родичі"
              />
            </div>

            <button type="submit" className="btn-primary addSubmitBtn" disabled={loading}>
              {loading ? "Зберігаю..." : "Зберегти ситуацію"}
            </button>
          </form>
        </div>

        <div className="addDivider">
          <span className="addDividerText">або</span>
        </div>

        <div className="addTabSection">
          <h2 className="addTabTitle">Завантажити файл</h2>
          <p className="addUploadHint">Підтримуються формати: PDF, CSV, TXT</p>
          <label className="addUploadLabel">
            <input
              ref={fileRef}
              type="file"
              accept=".pdf,.csv,.txt"
              onChange={handleFileUpload}
              className="addUploadInput"
              disabled={uploadLoading}
            />
            <div className="addUploadArea">
              <span className="addUploadIcon">&#128196;</span>
              <span>{uploadLoading ? "Обробляю..." : "Натисніть або перетягніть файл"}</span>
            </div>
          </label>
        </div>
      </div>

      <style>{`
        .addPageContainer { max-width: 760px; margin: 0 auto; padding: 40px 20px; }
        .addPageHeader { margin-bottom: 28px; }
        .addPageTitle { font-size: 26px; font-weight: 700; margin-bottom: 8px; }
        .addPageSubtitle { color: var(--color-text-muted); font-size: 15px; }
        .addPageTabs { display: flex; flex-direction: column; gap: 0; }
        .addTabSection { background: var(--color-surface); border: 1px solid var(--color-border); border-radius: var(--radius); padding: 24px; }
        .addTabTitle { font-size: 16px; font-weight: 600; margin-bottom: 18px; }
        .addDivider { display: flex; align-items: center; justify-content: center; padding: 16px 0; }
        .addDividerText { color: var(--color-text-muted); font-size: 13px; }
        .addForm { display: flex; flex-direction: column; gap: 14px; }
        .addFormRow { display: flex; gap: 14px; }
        .addFormField { display: flex; flex-direction: column; flex: 1; }
        .addFormFieldGrow { flex: 2; }
        .addSubmitBtn { align-self: flex-start; padding: 10px 28px; font-size: 15px; margin-top: 4px; }
        .addUploadHint { color: var(--color-text-muted); font-size: 13px; margin-bottom: 14px; }
        .addUploadLabel { cursor: pointer; display: block; }
        .addUploadInput { display: none; }
        .addUploadArea {
          display: flex; flex-direction: column; align-items: center; gap: 10px;
          border: 2px dashed var(--color-border); border-radius: var(--radius);
          padding: 36px 20px; color: var(--color-text-muted); font-size: 14px;
          transition: border-color 0.15s, color 0.15s;
        }
        .addUploadLabel:hover .addUploadArea { border-color: var(--color-primary); color: var(--color-primary); }
        .addUploadIcon { font-size: 32px; }
        .success-message, .error-message { margin-bottom: 14px; }
      `}</style>
    </div>
  );
}
