import { byId } from "./api.js";

export function showStats(stats) {
  const pct = stats.photos
    ? Math.round((100 * stats.correct) / stats.photos)
    : 0;
  byId("stats").textContent = stats.photos
    ? `صورك ${stats.photos}، أصاب في ${stats.correct} منها (${pct}%)`
    : "لم ترسل أي صورة بعد";
  byId("retrain").textContent = stats.new
    ? `إعادة التدريب (${stats.new} جديدة)`
    : "إعادة التدريب";
  const list = byId("classes");
  list.replaceChildren(...stats.classes.map((name) => new Option(name)));
}

function choiceButton(prediction, onPick) {
  const pct = Math.round(prediction.confidence * 100);
  const button = document.createElement("button");
  const name = document.createElement("span");
  const value = document.createElement("b");
  const bar = document.createElement("i");
  button.className = "choice";
  name.textContent = prediction.name;
  value.textContent = `${pct}%`;
  bar.style.width = `${pct}%`;
  button.append(bar, name, value);
  button.addEventListener("click",
    () => onPick(prediction.label, prediction.name));
  return button;
}

export function showChoices(predictions, onPick, confident) {
  const box = byId("choices");
  byId("question").textContent = confident
    ? "اختر الطبق الصحيح"
    : "لست متأكداً، اختر الطبق الصحيح";
  box.replaceChildren(...predictions.map((p) => choiceButton(p, onPick)));
  byId("other").value = "";
  byId("result").hidden = false;
}
