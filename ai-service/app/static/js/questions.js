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
  if (!value && !asked.start) {
    return 1;
  }
  const from = Number(value || asked.start);
  const step = from < 3 ? asked.step : Math.max(1, asked.step);
  return Math.min(asked.max, Math.max(asked.min, from + way * step));
}

function step(asked, value, way, onChange) {
  const now = value || asked.start || "";
  const off = way < 0
    ? !now || Number(now) <= asked.min
    : Number(now) >= asked.max;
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

function shown(asked, value, onChange) {
  if (value || !asked.start) {
    return el("b", "", value || "؟");
  }
  const node = button("guess", `${asked.field}=`,
    () => onChange(String(asked.start)), `${asked.start}؟`);
  node.setAttribute("aria-label", `نعم، ${asked.start}`);
  return node;
}

function control(asked, value, onChange) {
  if (asked.choices) {
    return el("div", "picks", ...asked.choices.map(
      (choice) => pick(asked, choice, value, onChange)));
  }
  return el("div", "counter", step(asked, value, -1, onChange),
    shown(asked, value, onChange), step(asked, value, 1, onChange));
}

export function question(asked, value, onChange) {
  return el("div", "ask", el("p", "", asked.text),
    control(asked, value, onChange));
}
