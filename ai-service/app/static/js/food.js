import { byId } from "./api.js";
import { button, el } from "./dom.js";
import { inside } from "./inside.js";
import { numbers } from "./numbers.js";
import { question } from "./questions.js";
import { meal, titleOf } from "./state.js";

function head(food) {
  const box = el("div", "head", el("h2", "", titleOf(food)));
  if (!food.known) {
    box.append(el("span", "badge", "من الصورة وحدها"));
  }
  return box;
}

function values(food, single) {
  if (!food.estimate) {
    return [el("p", "muted", "لا تتوفر سعرات لهذا الطبق بعد")];
  }
  return single ? [] : [numbers(food.estimate)];
}

function asks(questions, answers, onAnswer) {
  if (!questions.length) {
    return [];
  }
  const rows = questions.map((asked) => question(asked,
    answers[asked.field], (value) => onAnswer(asked.field, value)));
  return [el("div", "asks",
    el("h3", "", "أجب عمّا تعرف ليصير التقدير أدقّ"), ...rows)];
}

export function drawFood(food, single, answers, handlers) {
  byId("food").replaceChildren(head(food), ...values(food, single),
    ...inside(food, meal.where, handlers.where),
    ...asks(food.questions, answers, handlers.answer));
}

export function drawChips(foods, chosen, onChoose) {
  const box = byId("foods");
  box.hidden = foods.length < 2;
  box.replaceChildren(...foods.map((food) => {
    const on = food.id === chosen;
    const chip = button(on ? "chip on" : "chip", `chip-${food.id}`,
      () => onChoose(food.id), el("span", "", titleOf(food)));
    if (food.estimate) {
      chip.append(el("small", "", `${food.estimate.grams} غ`));
    }
    chip.setAttribute("aria-pressed", on);
    return chip;
  }));
}
