import { byId, icon } from "./api.js";
import { button, el } from "./dom.js";

function suggestion(prediction, picked, onPick) {
  const on = picked === prediction.label || picked === prediction.name;
  const pct = Math.round(prediction.confidence * 100);
  const bar = el("i", "");
  const node = button(on ? "choice on" : "choice",
    `name-${prediction.label}`,
    () => onPick(prediction.label, prediction.name),
    bar, el("span", "", prediction.name), el("b", "", `${pct}%`));
  bar.style.width = `${pct}%`;
  if (on) {
    bar.after(icon("check"));
  }
  node.setAttribute("aria-pressed", on);
  return node;
}

function resetFields(owner) {
  const box = byId("other-box");
  if (box.dataset.owner !== owner) {
    box.dataset.owner = owner;
    box.hidden = true;
    byId("other").value = "";
    byId("known-grams").value = "";
  }
}

export function drawNames(first, picked, token, onPick) {
  byId("question").textContent = first.confident
    ? "هل هذا هو الطبق؟"
    : "لا أعرف هذا الطبق. هل هو أحد هذه؟ أو اكتب اسمه بالقلم";
  byId("choices").replaceChildren(...first.predictions.map(
    (prediction) => suggestion(prediction, picked, onPick)));
  resetFields(`${token}:${first.id}:${picked}`);
}
