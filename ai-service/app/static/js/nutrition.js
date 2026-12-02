import { byId } from "./api.js";

const KIND = {
  exact: "USDA",
  recipe: "وصفة",
  proxy: "تقريبي",
};
let portion = null;

export function setPortion(value) {
  portion = value;
}

function showRange() {
  byId("nut-range").hidden = !portion;
  if (portion) {
    byId("nut-range-text").textContent =
      `من الصورة: بين ${portion.low} و${portion.high} غ`;
  }
}

function render(info, grams) {
  const part = grams / 100;
  byId("nut-grams").textContent = grams;
  byId("nut-kcal").textContent = Math.round(info.per100.kcal * part);
  byId("nut-protein").textContent = (info.per100.protein * part).toFixed(1);
  byId("nut-carbs").textContent = (info.per100.carbs * part).toFixed(1);
  byId("nut-fat").textContent = (info.per100.fat * part).toFixed(1);
}

export function showNutrition(info, name) {
  byId("nutrition").hidden = !info;
  byId("nut-missing").hidden = Boolean(info);
  if (!info) {
    return;
  }
  const slider = byId("nut-slider");
  byId("nut-title").textContent = name;
  byId("nut-kind").textContent = KIND[info.kind] || "";
  slider.value = portion ? portion.grams : info.serving_g;
  slider.oninput = () => render(info, Number(slider.value));
  render(info, Number(slider.value));
  showRange();
}
