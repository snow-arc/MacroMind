import { byId } from "./api.js";

export function showStats(stats) {
  const pct = stats.photos
    ? Math.round((100 * stats.correct) / stats.photos)
    : 0;
  byId("score-value").textContent = `${pct}%`;
  byId("score").title = `أصاب في ${stats.correct} من ${stats.photos} صورة`;
  byId("new-count").textContent = (stats.new || 0) +
    (stats.new_weights || 0);
  const list = byId("classes");
  list.replaceChildren(...stats.classes.map((name) => new Option(name)));
}

export function showAdmin(stats, url) {
  const share = byId("share");
  byId("admin").hidden = false;
  byId("queued").textContent = stats.queued;
  share.disabled = !url;
  share.title = url || "الرابط غير متاح الآن";
  share.onclick = () => navigator.clipboard.writeText(url)
    .then(() => { byId("share-state").textContent = "نُسخ"; });
}
