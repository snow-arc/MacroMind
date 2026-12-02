import { byId } from "./api.js";

export function showStats(stats) {
  const pct = stats.photos
    ? Math.round((100 * stats.correct) / stats.photos)
    : 0;
  byId("score-value").textContent = `${pct}%`;
  byId("score").title = `أصاب في ${stats.correct} من ${stats.photos} صورة`;
  byId("new-count").textContent = (stats.new || 0) +
    (stats.new_weights || 0);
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
  byId("question").textContent = confident
    ? "أيّها طبقك؟"
    : "لست متأكداً، أيّها طبقك؟";
  byId("choices").replaceChildren(
    ...predictions.map((p) => choiceButton(p, onPick)));
  byId("other").value = "";
  byId("other-box").hidden = true;
  byId("result").hidden = false;
}

export function showPreview(source) {
  byId("preview").src = typeof source === "string"
    ? source
    : URL.createObjectURL(source);
  byId("preview").hidden = false;
  byId("hint").hidden = true;
}

export function showAdmin(stats, url) {
  const share = byId("share");
  byId("admin").hidden = false;
  byId("queued").textContent = stats.queued;
  share.disabled = !url;
  share.title = url || "الرابط غير متاح الآن";
  share.onclick = () => navigator.clipboard.writeText(url)
    .then(() => { byId("share-state").textContent = "نُسخ"; });
}
