import { button, el } from "./dom.js";

function pick(asked, choice, value, onChange) {
  const on = value === choice.value;
  const node = button(on ? "pick on" : "pick",
    `${asked.field}-${choice.value}`,
    () => onChange(on ? "" : choice.value), choice.label);
  node.setAttribute("aria-pressed", on);
  return node;
}

function nextValue(asked, value, way) {
  if (!value) {
    return 1;
  }
  const moved = Number(value) + way * asked.step;
  return Math.min(asked.max, Math.max(asked.min, moved));
}

function step(asked, value, way, onChange) {
  const off = way < 0
    ? !value || Number(value) <= asked.min
    : Number(value) >= asked.max;
  const node = button("step", `${asked.field}${way}`, () => {
    if (!off) {
      onChange(String(nextValue(asked, value, way)));
    }
  }, way < 0 ? "−" : "+");
  node.setAttribute("aria-label",
    `${way < 0 ? "أنقص" : "زد"}: ${asked.text}`);
  node.setAttribute("aria-disabled", off);
  return node;
}

function control(asked, value, onChange) {
  if (asked.choices) {
    return el("div", "picks", ...asked.choices.map(
      (choice) => pick(asked, choice, value, onChange)));
  }
  return el("div", "counter", step(asked, value, -1, onChange),
    el("b", "", value || "؟"), step(asked, value, 1, onChange));
}

export function question(asked, value, onChange) {
  return el("div", "ask", el("p", "", asked.text),
    control(asked, value, onChange));
}
