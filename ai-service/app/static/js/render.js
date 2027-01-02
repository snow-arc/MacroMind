import { byId, setMessage } from "./api.js";
import { drawChips, drawFood } from "./food.js";
import { drawMarks } from "./marks.js";
import { drawNames } from "./names.js";
import { chosenFood, meal } from "./state.js";
import { drawPeople, drawTotal } from "./total.js";

let handlers = {};

export function setHandlers(given) {
  handlers = given;
}

export function hideMeal() {
  byId("meal").hidden = true;
  byId("marks").replaceChildren();
}

function drawChosen(data) {
  const food = chosenFood();
  const memory = meal.memory.get(food.id);
  drawFood(food, data.foods.length < 2, memory.answers, handlers);
  drawNames(meal.first.get(food.id), memory.label, meal.token,
    handlers.rename);
}

function drawParts(data) {
  drawMarks(data.foods, meal.chosen, handlers.choose);
  drawTotal(data);
  drawPeople(data, meal.people, handlers.people);
  drawChips(data.foods, meal.chosen, handlers.choose);
  drawChosen(data);
  byId("known").hidden = meal.role !== "admin";
}

export function draw() {
  const data = meal.data;
  if (!data) {
    return;
  }
  byId("meal").classList.toggle("busy", meal.running > 0);
  if (!data.total || !data.foods.length) {
    hideMeal();
    setMessage("لا أرى طعاماً في هذه الصورة. صوّر الطبق من قريب وبإضاءة جيدة");
    return;
  }
  const focused = document.activeElement?.dataset.key;
  if (!chosenFood()) {
    meal.chosen = data.foods[0].id;
  }
  byId("meal").hidden = false;
  drawParts(data);
  if (focused) {
    document.querySelector(`[data-key="${focused}"]`)?.focus();
  }
}
