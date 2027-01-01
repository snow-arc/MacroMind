import { icon } from "./api.js";
import { el } from "./dom.js";

const MACROS = [
  ["protein", "بروتين"], ["carbs", "كربوهيدرات"], ["fat", "دهون"],
];

function calories(value) {
  return el("p", "kcal", icon("flame"),
    el("b", "", String(Math.round(value.kcal))), "سعرة");
}

function weight(value) {
  const range = `بين ${value.low} و${value.high} غ على الأرجح`;
  const count = value.pieces ? [el("span", "count",
    `العدد نحو ${value.pieces}`)] : [];
  return el("p", "weight", icon("scale"),
    el("b", "", `${Math.round(value.grams)} غ`), ...count,
    el("small", "", range));
}

function macro([key, text], value) {
  return el("span", key, text,
    el("b", "", `${value[key].toFixed(1)} غ`));
}

export function numbers(value) {
  return el("div", "numbers", calories(value), weight(value),
    el("div", "macros", ...MACROS.map((pair) => macro(pair, value))));
}
