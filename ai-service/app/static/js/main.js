import { api, byId, setMessage } from "./api.js";
import {
  guard, predictFrom, retrain, sendFeedback, sendWeight, state,
} from "./actions.js";
import { imageFrom } from "./input.js";
import { showAdmin, showStats } from "./view.js";

function take(source) {
  if (!source) {
    setMessage("لم أجد صورة. انسخ الصورة نفسها ثم الصقها هنا");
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

async function setup() {
  const stats = await api("stats");
  state.role = stats.role;
  showStats(stats);
  if (stats.role === "admin") {
    showAdmin(stats, (await api("review/link")).url);
  }
}

function init() {
  const other = byId("other");
  const save = () => guard(() => sendFeedback(other.value, other.value));
  const weigh = () => guard(sendWeight);
  bindDrop();
  bindPaste();
  byId("show-other").addEventListener("click", () => {
    byId("other-box").hidden = false;
    other.focus();
  });
  byId("send-other").addEventListener("click", save);
  other.addEventListener("keydown", (e) => e.key === "Enter" && save());
  byId("send-known").addEventListener("click", weigh);
  byId("known-grams").addEventListener("keydown",
    (e) => e.key === "Enter" && weigh());
  byId("not-food").addEventListener("click", () =>
    guard(() => sendFeedback("not_food", "ليس طعاماً")));
  byId("retrain").addEventListener("click", () => guard(retrain));
  guard(setup);
}

init();
