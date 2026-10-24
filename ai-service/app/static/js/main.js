import { api, byId, setMessage } from "./api.js";
import { guard, predictFrom, retrain, sendFeedback } from "./actions.js";
import { imageFrom } from "./input.js";
import { showStats } from "./view.js";

function take(source) {
  if (!source) {
    setMessage("لم أجد صورة. جرّب «نسخ الصورة» ثم الصقها هنا");
    return;
  }
  guard(() => predictFrom(source));
}

function bindDrop() {
  const drop = byId("drop");
  byId("file").addEventListener("change", (e) => take(e.target.files[0]));
  drop.addEventListener("dragover", (e) => {
    e.preventDefault();
    drop.classList.add("over");
  });
  drop.addEventListener("dragleave", () => drop.classList.remove("over"));
  drop.addEventListener("drop", (e) => {
    e.preventDefault();
    drop.classList.remove("over");
    take(imageFrom(e.dataTransfer));
  });
}

function bindPaste() {
  document.addEventListener("paste", (e) => {
    const source = imageFrom(e.clipboardData);
    const typing = e.target.tagName === "INPUT";
    if (typing && !(source instanceof Blob)) {
      return;
    }
    e.preventDefault();
    take(source);
  });
}

function init() {
  bindDrop();
  bindPaste();
  byId("send-other").addEventListener("click", () =>
    guard(() => sendFeedback(byId("other").value, byId("other").value)));
  byId("not-food").addEventListener("click", () =>
    guard(() => sendFeedback("not_food", "ليس طعاماً")));
  byId("retrain").addEventListener("click", () => guard(retrain));
  guard(async () => showStats(await api("/stats")));
}

init();
