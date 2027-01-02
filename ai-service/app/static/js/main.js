import { api, byId, setMessage } from "./api.js";
import { predictFrom, retrain, sendWeight } from "./actions.js";
import { openChat } from "./chat.js";
import { answer, choose, rename, setPeople } from "./edits.js";
import { guard } from "./guard.js";
import { imageFrom } from "./input.js";
import { watchMarks } from "./marks.js";
import { draw, setHandlers } from "./render.js";
import { meal } from "./state.js";
import { showAdmin, showStats } from "./view.js";

function take(source) {
  if (!source) {
    setMessage("لم أجد صورة. انسخ الصورة نفسها ثم الصقها هنا");
    return;
  }
  guard(() => predictFrom(source));
}

function bindPick() {
  const file = byId("file");
  byId("drop").addEventListener("click", (e) => {
    if (!e.target.closest(".mark, .tag")) {
      file.click();
    }
  });
  file.addEventListener("change", () => {
    if (file.files.length) {
      take(file.files[0]);
      file.value = "";
    }
  });
}

function bindDrop() {
  const drop = byId("drop");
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

function onEnter(id, task) {
  byId(id).addEventListener("keydown",
    (e) => e.key === "Enter" && guard(task));
}

function onClick(id, task) {
  byId(id).addEventListener("click", () => guard(task));
}

function bindButtons() {
  const other = byId("other");
  const save = () => rename(other.value, other.value);
  byId("show-other").addEventListener("click", () => {
    byId("other-box").hidden = false;
    other.focus();
  });
  onClick("send-other", save);
  onEnter("other", save);
  onClick("send-known", sendWeight);
  onEnter("known-grams", sendWeight);
  onClick("not-food", () => rename("not_food", "ليس طعاماً"));
  onClick("retrain", retrain);
}

async function setup() {
  const stats = await api("stats");
  meal.role = stats.role;
  showStats(stats);
  if (stats.role === "admin") {
    showAdmin(stats, (await api("review/link")).url);
  }
}

function init() {
  setHandlers({
    choose,
    answer: (field, value) => guard(() => answer(field, value)),
    people: (value) => guard(() => setPeople(value)),
    rename: (label, shown) => guard(() => rename(label, shown)),
    where: () => {
      meal.where = !meal.where;
      draw();
      byId("frame").scrollIntoView({ behavior: "smooth", block: "center" });
    },
  });
  bindPick();
  bindDrop();
  bindPaste();
  bindButtons();
  watchMarks();
  openChat();
  guard(setup);
}

init();
