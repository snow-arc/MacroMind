import { api, byId, setMessage } from "./api.js";
import { resolve } from "./input.js";
import { showNutrition } from "./nutrition.js";
import { showChoices, showStats } from "./view.js";

const state = { token: null };

export async function guard(task) {
  try {
    await task();
  } catch (err) {
    setMessage(`خطأ: ${err.message}`);
  }
}

export async function predictFrom(raw) {
  const source = await resolve(raw);
  const form = new FormData();
  if (typeof source === "string") {
    form.append("url", source);
  } else {
    form.append("file", source, source.name || "image.jpg");
  }
  byId("preview").src = typeof source === "string"
    ? source
    : URL.createObjectURL(source);
  byId("preview").hidden = false;
  byId("hint").hidden = true;
  setMessage("لحظة...");
  const data = await api("/predict", { method: "POST", body: form });
  state.token = data.token;
  showNutrition(data.predictions[0].nutrition, data.predictions[0].name);
  showChoices(data.predictions,
    (label, shown) => guard(() => sendFeedback(label, shown)),
    data.confident);
  setMessage("");
}

export async function sendFeedback(label, shown) {
  if (!state.token || !label.trim()) {
    return;
  }
  const stats = await api("/feedback", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token: state.token, label: label }),
  });
  state.token = null;
  byId("result").hidden = true;
  showStats(stats);
  showNutrition(stats.nutrition, stats.name);
  setMessage(`حُفظت باسم ${shown || label}. أرسل الصورة التالية`);
}

export async function retrain() {
  const button = byId("retrain");
  button.disabled = true;
  setMessage("يتدرب الآن، نحو نصف دقيقة...");
  try {
    showStats(await api("/retrain", { method: "POST" }));
    setMessage("انتهى التدريب، تعلّم من صورك");
  } finally {
    button.disabled = false;
  }
}
