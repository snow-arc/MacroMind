import { byId } from "./api.js";
import { el } from "./dom.js";
import { numbers } from "./numbers.js";
import { question } from "./questions.js";
import { titleOf } from "./state.js";

function perPerson({ total, eaten }) {
  const { kcal, grams } = total.per_person;
  const what = eaten && eaten !== 1 ? "المأكول" : "للشخص الواحد";
  return el("p", "each numbers", `${what}: ${Math.round(kcal)} سعرة،`
    + ` ${Math.round(grams)} غ`);
}

export function drawTotal(data) {
  const title = data.foods.length > 1 ? "المجموع" : titleOf(data.foods[0]);
  const parts = [el("div", "head", el("h2", "", title)),
    numbers(data.total)];
  if (Number(data.people) > 1 || data.eaten) {
    parts.push(perPerson(data));
  }
  byId("total").replaceChildren(...parts);
}

export function drawPeople(data, value, onChange) {
  const box = byId("people");
  box.hidden = !data.questions.length;
  box.classList.toggle("wanted", Boolean(data.family));
  box.replaceChildren(...data.questions.map(
    (asked) => question(asked, value, onChange)));
}
