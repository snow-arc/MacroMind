import { api, byId, postJson, setMessage } from "./api.js";
import { greetPhoto } from "./chat.js";
import { resolve } from "./input.js";
import { showPreview } from "./photo.js";
import { draw, hideMeal } from "./render.js";
import { clearMeal, meal, startMeal } from "./state.js";
import { keepTold } from "./told.js";
import { showStats } from "./view.js";

let lastShot = 0;

function formFor(source, told) {
  const form = new FormData();
  if (typeof source === "string") {
    form.append("url", source);
  } else {
    form.append("file", source, source.name || "image.jpg");
  }
  Object.entries(told).forEach(([name, value]) => {
    form.append(name, value);
  });
  return form;
}

export async function predictFrom(raw) {
  lastShot += 1;
  const mine = lastShot;
  const source = await resolve(raw);
  if (typeof source === "string" && meal.role === "guest") {
    throw new Error("ارفع الصورة نفسها أو الصقها");
  }
  clearMeal();
  hideMeal();
  showPreview(source);
  setMessage("لحظة...");
  const told = meal.told;
  const body = formFor(source, told);
  const data = await api("predict", { method: "POST", body });
  if (mine === lastShot) {
    byId("drop").classList.remove("ready");
    startMeal(data);
    keepTold(told);
    meal.told = {};
    setMessage("");
    draw();
    greetPhoto(data);
  }
}

export async function sendWeight() {
  const input = byId("known-grams");
  const grams = Number(input.value);
  if (!meal.token || !(grams > 0)) {
    return;
  }
  const data = await postJson("weight",
    { token: meal.token, food: meal.chosen, grams });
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
