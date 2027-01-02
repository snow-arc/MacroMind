import { byId, postJson } from "./api.js";
import { ideaCard } from "./ideas.js";
import { button, el } from "./dom.js";
import { applyChanges } from "./edits.js";
import { guard } from "./guard.js";
import { insideMeal } from "./inside.js";
import { chosenFood, meal } from "./state.js";

const HELLO = {
  text: "أهلاً! قبل الصورة، شو الأكلة؟ الجواب اختياري، وبيخلّي الرقم أدق.",
  choices: ["بدي أصوّر أكلي", "اقترحلي أكلة", "كم سعرة بالمقلوبة؟"],
  cards: [],
};
const FAMILY = [1, 2, 4, 6];
let state = null;
let waiting = false;

function bubble(who, text) {
  const talk = byId("talk");
  talk.append(el("p", `bubble ${who}`, text));
  talk.scrollTop = talk.scrollHeight;
}

function show(reply) {
  bubble("helper", reply.text);
  byId("talk").append(...reply.cards.map(ideaCard));
  byId("talk").scrollTop = byId("talk").scrollHeight;
  byId("replies").replaceChildren(...reply.choices.map((text) =>
    button("pick", text, () => guard(() => send(text)), text)));
  byId("drop").classList.toggle("ready", Boolean(reply.ready));
}

function seenPhoto() {
  const data = meal.data;
  if (!data?.total) {
    return null;
  }
  const { kcal, protein, carbs, fat } = data.total.per_person;
  const first = chosenFood()?.label ?? data.foods[0].label;
  const foods = new Set([first, ...data.foods.map((food) => food.label)]);
  const guess = data.family ? data.questions[0].start : null;
  return {
    foods: [...foods].slice(0, 8), kcal, protein, carbs, fat, guess,
    inside: insideMeal(data),
  };
}

async function send(text) {
  const clean = text.trim();
  if (!clean || waiting) {
    return;
  }
  waiting = true;
  bubble("me", clean);
  try {
    const reply = await postJson("chat",
      { text: clean, state, photo: seenPhoto() });
    state = reply.state;
    meal.told = reply.photo || {};
    show(reply);
    if (await applyChanges(reply.changes)) {
      bubble("helper", `صارت تقريباً ${perPerson(meal.data)}.`);
    }
  } finally {
    waiting = false;
  }
}

function perPerson(data) {
  const whom = Number(data.people) > 1 || data.eaten ? " للشخص" : "";
  return `${Math.round(data.total.per_person.kcal)} سعرة${whom}`;
}

function forPeople(count) {
  const few = { 1: "لشخص واحد", 2: "لشخصين" };
  return few[count] || `لـ${count} ${count > 10 ? "شخصاً" : "أشخاص"}`;
}

function notSeen(data) {
  const asked = data.foods.flatMap((food) => food.questions)
    .find((one) => one.field === "pieces" && one.text.startsWith("لا أرى"));
  return asked ? `${asked.text.split(" (")[0]} ` : "";
}

export function greetPhoto(data) {
  if (!data.total) {
    return;
  }
  const sure = data.foods.filter((food) => food.confident)
    .map((food) => food.name).join(" و");
  const text = `وصلت الصورة${sure ? `: ${sure}` : ""}.`
    + ` تقريباً ${perPerson(data)}. ${notSeen(data)}`;
  const guess = data.questions[0]?.start;
  show(data.family
    ? { text: `${text}شكلها ${forPeople(guess)}. صح؟`,
      choices: [...new Set([guess, ...FAMILY])].map(forPeople), cards: [] }
    : { text: `${text}إذا في إشي غلط احكيلي وبعدّله.`,
      choices: ["كم بروتين فيها؟", "شو أتعشى؟"], cards: [] });
}

export function openChat() {
  show(HELLO);
  byId("say").addEventListener("submit", (e) => {
    e.preventDefault();
    const text = byId("said").value;
    if (!waiting) {
      byId("said").value = "";
      guard(() => send(text));
    }
  });
}
