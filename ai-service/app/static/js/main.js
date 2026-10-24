import { api, byId } from "./api.js";
import { guard, retrain, sendFeedback, upload } from "./actions.js";
import { showStats } from "./view.js";

function bindDrop() {
  const drop = byId("drop");
  const take = (file) => file && guard(() => upload(file));
  byId("file").addEventListener("change", (e) => take(e.target.files[0]));
  drop.addEventListener("dragover", (e) => {
    e.preventDefault();
    drop.classList.add("over");
  });
  drop.addEventListener("dragleave", () => drop.classList.remove("over"));
  drop.addEventListener("drop", (e) => {
    e.preventDefault();
    drop.classList.remove("over");
    take(e.dataTransfer.files[0]);
  });
}

function init() {
  bindDrop();
  byId("send-other").addEventListener("click", () =>
    guard(() => sendFeedback(byId("other").value)));
  byId("not-food").addEventListener("click", () =>
    guard(() => sendFeedback("not_food")));
  byId("retrain").addEventListener("click", () => guard(retrain));
  guard(async () => showStats(await api("/stats")));
}

init();
