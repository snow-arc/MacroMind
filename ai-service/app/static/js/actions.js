import { api, byId, setMessage } from "./api.js";
import { resolve } from "./input.js";
import { setPortion, showNutrition } from "./nutrition.js";
import { showBox, showPreview } from "./preview.js";
import { showChoices, showStats } from "./view.js";

export const state = { token: null, photo: null, role: "admin" };

export async function guard(task) {
  try {
    await task();
  } catch (err) {
    setMessage(`خطأ: ${err.message}`);
  }
}

export async function predictFrom(raw) {
  const source = await resolve(raw);
  if (typeof source === "string" && state.role === "guest") {
    throw new Error("ارفع الصورة نفسها أو الصقها");
  }
  const form = new FormData();
  if (typeof source === "string") {
    form.append("url", source);
  } else {
    form.append("file", source, source.name || "image.jpg");
  }
  showPreview(source);
  setMessage("لحظة...");
  const data = await api("predict", { method: "POST", body: form });
  state.token = data.token;
  state.photo = data.token;
  showBox(data.box, data.predictions[0].name);
  setPortion(data.portion);
  showNutrition(data.predictions[0].nutrition, data.predictions[0].name);
  byId("known").hidden = state.role !== "admin";
  showChoices(data.predictions,
    (label, shown) => guard(() => sendFeedback(label, shown)),
    data.confident);
  setMessage("");
}

export async function sendFeedback(label, shown) {
  if (!state.token || !label.trim()) {
    return;
  }
  const data = await api("feedback", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token: state.token, label: label }),
  });
  state.token = null;
  byId("result").hidden = true;
  byId("box-name").textContent = data.name;
  if (label === "not_food") {
    showBox(null);
  }
  showNutrition(data.nutrition, data.name);
  if (state.role === "guest") {
    setMessage("شكراً! ستُراجَع إجابتك قبل أن يتعلّم منها");
    return;
  }
  showStats(data);
  setMessage(`حُفظت باسم ${shown || label}`);
}

export async function sendWeight() {
  const input = byId("known-grams");
  const grams = Number(input.value);
  if (!state.photo || !(grams > 0)) {
    return;
  }
  const data = await api("weight", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token: state.photo, grams: grams }),
  });
  input.value = "";
  showStats(await api("stats"));
  const error = data.weight_error === null
    ? ""
    : `، وخطؤه على صورك الموزونة ${data.weight_error}%`;
  setMessage(`حُفظ الوزن. صار عندك ${data.weighed} صورة موزونة${error}`);
}

export async function retrain() {
  const button = byId("retrain");
  button.disabled = true;
  setMessage("يتدرّب الآن...");
  try {
    showStats(await api("retrain", { method: "POST" }));
    setMessage("انتهى التدريب");
  } finally {
    button.disabled = false;
  }
}
