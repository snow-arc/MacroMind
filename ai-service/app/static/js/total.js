import { byId } from "./api.js";
import { el } from "./dom.js";
import { numbers } from "./numbers.js";
import { question } from "./questions.js";
import { titleOf } from "./state.js";

function perPerson(total) {
  const { kcal, grams } = total.per_person;
  return el("p", "each numbers", `للشخص الواحد: ${Math.round(kcal)} سعرة،`
    + ` ${Math.round(grams)} غ`);
}

export function drawTotal(data) {
  const title = data.foods.length > 1 ? "المجموع" : titleOf(data.foods[0]);
  const parts = [el("div", "head", el("h2", "", title)),
    numbers(data.total)];
  if (Number(data.people) > 1) {
    parts.push(perPerson(data.total));
  }
  byId("total").replaceChildren(...parts);
}

export function drawPeople(questions, value, onChange) {
  const box = byId("people");
  box.hidden = !questions.length;
  box.replaceChildren(...questions.map(
    (asked) => question(asked, value, onChange)));
}
