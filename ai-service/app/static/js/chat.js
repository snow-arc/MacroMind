import { byId, postJson } from "./api.js";
import { ideaCard } from "./ideas.js";
import { button, el } from "./dom.js";
import { renameFrom } from "./edits.js";
import { guard } from "./guard.js";
import { meal } from "./state.js";

const HELLO = {
  text: "أهلاً! قبل الصورة، شو الأكلة؟ الجواب اختياري، وبيخلّي الرقم أدق.",
  choices: ["بدي أصوّر أكلي", "اقترحلي أكلة", "كم سعرة بالمقلوبة؟"],
  cards: [],
};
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
  const foods = data.foods.map((food) => food.label).slice(0, 8);
  return { foods, kcal, protein, carbs, fat };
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
    if (reply.change) {
      await renameFrom(reply.change);
    }
  } finally {
    waiting = false;
  }
}

export function greetPhoto(data) {
  if (!data.total) {
    return;
  }
  const sure = data.foods.filter((food) => food.confident)
    .map((food) => food.name).join(" و");
  const whom = Number(data.people) > 1 ? " للشخص" : "";
  const kcal = Math.round(data.total.per_person.kcal);
  show({
    text: `وصلت الصورة${sure ? `: ${sure}` : ""}. تقريباً ${kcal} سعرة${whom}.`
      + " إذا في إشي غلط احكيلي وبعدّله.",
    choices: ["كم بروتين فيها؟", "شو أتعشى؟"],
    cards: [],
  });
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
