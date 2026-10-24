import { api, byId, setMessage } from "./api.js";
import { pretty, showChoices, showStats } from "./view.js";

const state = { token: null };

export async function guard(task) {
  try {
    await task();
  } catch (err) {
    setMessage(`خطأ: ${err.message}`);
  }
}

export async function upload(file) {
  byId("preview").src = URL.createObjectURL(file);
  byId("preview").hidden = false;
  byId("hint").hidden = true;
  setMessage("لحظة...");
  const form = new FormData();
  form.append("file", file);
  const data = await api("/predict", { method: "POST", body: form });
  state.token = data.token;
  showChoices(data.predictions, (label) => guard(() => sendFeedback(label)));
  setMessage("");
}

export async function sendFeedback(label) {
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
  setMessage(`حُفظت باسم ${pretty(label)}. أرسل الصورة التالية`);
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
