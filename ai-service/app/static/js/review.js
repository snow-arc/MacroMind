import { api, byId, icon, setMessage } from "./api.js";

const rejected = new Set();
let items = [];

function count() {
  const keep = items.length - rejected.size;
  byId("approve-label").textContent = rejected.size
    ? `اعتمد ${keep} وارفض ${rejected.size}`
    : `اعتمد ${keep}`;
}

function tile(item) {
  const box = document.createElement("figure");
  const img = document.createElement("img");
  const caption = document.createElement("figcaption");
  const guess = document.createElement("small");
  box.className = item.predicted === item.label ? "tile" : "tile differs";
  img.src = `image/${item.file}`;
  img.loading = "lazy";
  caption.textContent = item.name;
  guess.textContent = item.predicted === item.label ? "" : item.guess;
  caption.append(guess);
  box.append(img, caption, icon("x"));
  box.addEventListener("click", () => {
    if (!rejected.delete(item.file)) {
      rejected.add(item.file);
    }
    box.classList.toggle("rejected", rejected.has(item.file));
    count();
  });
  return box;
}

async function load() {
  rejected.clear();
  const data = await api("items");
  items = data.items;
  byId("summary").textContent = data.total
    ? `${items.length} من ${data.total}`
    : "لا شيء بانتظارك";
  byId("grid").replaceChildren(...items.map(tile));
  byId("approve").disabled = !items.length;
  count();
}

async function decide() {
  const files = items.map((item) => item.file);
  const res = await api("decide", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      approve: files.filter((file) => !rejected.has(file)),
      reject: files.filter((file) => rejected.has(file)),
    }),
  });
  setMessage(`اعتُمدت ${res.approved} ورُفضت ${res.rejected}`);
  await load();
}

function init() {
  const fail = (err) => setMessage(`خطأ: ${err.message}`);
  byId("approve").addEventListener("click", () => decide().catch(fail));
  load().catch(fail);
}

init();
