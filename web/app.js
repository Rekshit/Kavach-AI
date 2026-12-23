const $ = id => document.getElementById(id);
const T = {
  en: {top:"🔥 Top headlines", rest:"More news", clear:"Clear", hero:"Know before you forward.", sub:"News from your channels, with a trust card for every story.", brief:"⚡ Listen to the latest top 5 stories", more:"Show more", evidence:"🔍 View analysis and evidence", search:"Search news", claim:"⚠️ Suspicious claim", channels:"channels", channel:"channel", videos:"videos", video:"video", none:"No stories match. Try another word or topic.", why:"Reported by"},
  hi: {top:"🔥 मुख्य सुर्खियाँ", rest:"और खबरें", clear:"हटाएँ", hero:"आगे भेजने से पहले जानें।", sub:"आपके चैनलों की खबरें, हर खबर के साथ ट्रस्ट कार्ड।", brief:"⚡ ताज़ा टॉप 5 खबरें सुनें", more:"और दिखाएँ", evidence:"🔍 विश्लेषण और सबूत देखें", search:"खबर खोजें", claim:"⚠️ संदिग्ध दावा", channels:"चैनल", channel:"चैनल", videos:"वीडियो", video:"वीडियो", none:"कोई खबर नहीं मिली। दूसरा शब्द या विषय आज़माएँ।", why:"इन चैनलों ने बताया"}
};
const ICON = {All:"🌐",Corruption:"💰",Politics:"🏛️",Technology:"💻",Health:"🩺",Crime:"🚨",Business:"💼",Economy:"📈",International:"🌍",Education:"🎓",Environment:"🌱",Sports:"🏏"};
// Only stories with a YouTube link; the most widely sourced come first.
const data = (window.FEED || []).filter(e => e.u.length)
  .sort((a, b) => b.src.length - a.src.length || b.u.length - a.u.length || b.d.localeCompare(a.d));
let lang = "en", cat = "All", limit = 18;
const t = k => T[lang][k];
const el = (tag, text = "", cls = "") => Object.assign(document.createElement(tag), {textContent:text, className:cls});
const link = (text, href) => Object.assign(el("a", text), {href, target:"_blank", rel:"noopener"});
const tr = e => lang === "hi" ? (window.HI || {})[e.h] || e : e;
const count = (n, one, many) => n + " " + t(n > 1 ? many : one);
let used = new Set();  // thumbnails already on screen, so no photo repeats

function cover(e) {
  const hue = [...e.h].reduce((s, ch) => s + ch.charCodeAt(0), 0) % 360;
  const box = el("div", ICON[e.c] || "📰", "cover");
  box.style.background = `linear-gradient(135deg,hsl(${hue} 85% 88%),hsl(${(hue + 70) % 360} 85% 80%))`;
  return box;
}
function card(e) {
  const x = tr(e), a = el("article"), head = el("div", "", "head"), hero = el("div", "", "hero"), links = el("div", "", "links");
  head.append(el("b", e.src[0] + (e.src.length > 1 ? " +" + (e.src.length - 1) : "") + ", " + e.d),
    el("span", count(e.src.length, "channel", "channels") + " · " + count(e.u.length, "video", "videos"), "pill " + (e.src.length > 1 ? "ok" : "mid")));
  const id = e.u.map(u => u.split("v=")[1]).find(v => v && !used.has(v));
  if (id) {
    used.add(id);
    const img = Object.assign(el("img"), {src:`https://i.ytimg.com/vi/${id}/hqdefault.jpg`, alt:"", loading:"lazy"});
    img.onerror = () => img.replaceWith(cover(e));
    hero.append(img);
  } else hero.append(cover(e));
  hero.append(el("span", (ICON[e.c] || "📰") + " " + e.c, "clay"));
  e.u.slice(0, 6).forEach((u, i) => links.append(Object.assign(link("▶ YouTube " + (i + 1), u), {className:"clay"})));
  const d = el("details");
  d.append(el("summary", t("evidence")), el("p", x.s), el("p", t("why") + ": " + e.src.join(", ")));
  a.append(head, hero, el("h2", x.h), el("p", x.s, "tldr"), links, d);
  const tilt = (px, py) => a.style.transform = `perspective(800px) rotateY(${px * 12}deg) rotateX(${-py * 12}deg)`;
  a.onpointermove = v => { if (d.open) return tilt(0, 0); const r = a.getBoundingClientRect(); tilt((v.clientX - r.left) / r.width - .5, (v.clientY - r.top) / r.height - .5); };
  a.onpointerleave = a.onpointercancel = () => a.style.transform = "";
  return a;
}
function render() {
  const q = $("q").value.toLowerCase(), date = $("date").value;
  const hits = data.filter(e => (cat === "All" || e.c === cat) && (!date || e.d === date) && [tr(e).h, tr(e).s, e.h, e.l, ...e.src].join(" ").toLowerCase().includes(q));
  const top = hits.filter(e => e.u.length > 1).slice(0, 6), rest = hits.filter(e => !top.includes(e));
  used = new Set();
  $("top").replaceChildren(...top.map(card));
  $("list").replaceChildren(...rest.slice(0, limit).map(card));
  if (!hits.length) $("list").append(el("p", t("none")));
  $("topTitle").hidden = !top.length;
  $("restTitle").hidden = !rest.length;
  $("more").hidden = rest.length <= limit;
  [...$("cats").children].forEach(b => b.setAttribute("aria-pressed", b.dataset.c === cat));
}
Object.entries(ICON).forEach(([c, i]) => {
  const b = el("button", i + " " + c, "clay"); b.dataset.c = c;
  b.onclick = () => { cat = c; limit = 18; render(); }; $("cats").append(b);
});
function labels() {
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-t]").forEach(n => n.textContent = t(n.dataset.t));
  $("q").placeholder = t("search"); render();
}

// 60-second brief: newest dates first, then most widely reported
const top5 = data.slice().sort((a, b) => b.d.localeCompare(a.d) || b.src.length - a.src.length).slice(0, 5);
let n = 0, rate = 1.25, run = 0;
function play() {
  const e = top5[n], x = tr(e), mine = ++run;
  speechSynthesis.cancel();
  $("bars").replaceChildren(...top5.map((_, i) => el("i", "", i <= n ? "on" : "")));
  $("ptitle").textContent = x.h;
  const words = x.s.split(/(\s+)/).map(w => el("span", w));
  $("caption").replaceChildren(...words);
  const voiceLang = x === e ? "en-IN" : "hi-IN";
  const u = new SpeechSynthesisUtterance(x.s);
  u.lang = voiceLang; u.rate = rate;
  const v = speechSynthesis.getVoices().find(v => v.lang.replace("_", "-") === voiceLang); if (v) u.voice = v;
  u.onstart = () => $("anchor").classList.add("talk");
  u.onboundary = b => { let pos = 0; words.forEach(w => { const hit = b.charIndex >= pos && b.charIndex < (pos += w.textContent.length); if (hit) w.replaceChildren(el("mark", w.textContent)); else w.textContent = w.textContent; }); };
  u.onend = () => { if (mine !== run) return; $("anchor").classList.remove("talk"); if (n < top5.length - 1) { n++; play(); } };
  speechSynthesis.speak(u);
}
const stop = () => { run++; speechSynthesis.cancel(); $("anchor").classList.remove("talk"); };
const go = step => { n = Math.max(0, Math.min(top5.length - 1, n + step)); play(); };
$("brief").onclick = () => { if (!top5.length) return; n = 0; $("player").showModal(); play(); };
$("close").onclick = () => $("player").close();
$("player").onclose = stop;
$("prev").onclick = () => go(-1); $("next").onclick = () => go(1);
$("speed").onclick = () => { rate = {1:1.25, 1.25:1.5, 1.5:1}[rate]; $("speed").textContent = rate + "x"; play(); };
$("proof").onclick = () => {
  const e = top5[n]; $("player").close(); cat = "All"; $("date").value = ""; $("q").value = e.h; render();
  const d = document.querySelector(".grid details"); if (d) { d.open = true; d.scrollIntoView({block:"center"}); }
};
$("lang").onclick = () => { lang = lang === "en" ? "hi" : "en"; labels(); };
$("q").oninput = () => { limit = 18; render(); };
const days = data.map(e => e.d).sort();
$("date").min = days[0] || ""; $("date").max = days[days.length - 1] || "";
$("date").onchange = () => { limit = 18; render(); };
$("clear").onclick = () => { $("date").value = ""; $("q").value = ""; cat = "All"; limit = 18; render(); };
$("more").onclick = () => { limit += 18; render(); };
labels();

// 3D shield and lens: follows the cursor, turns on scroll
if (window.THREE) try {
  const c = $("shield"), r = new THREE.WebGLRenderer({canvas:c, alpha:true, antialias:true});
  r.setPixelRatio(Math.min(devicePixelRatio, 2));
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(38, 1, .1, 100), g = new THREE.Group();
  cam.position.z = 9.5;
  const mat = color => new THREE.MeshPhongMaterial({color, shininess:90, specular:0x666666});
  const shape = new THREE.Shape();
  shape.moveTo(0, 2.3); shape.quadraticCurveTo(1, 1.8, 2, 1.7); shape.quadraticCurveTo(2, -1.2, 0, -2.5);
  shape.quadraticCurveTo(-2, -1.2, -2, 1.7); shape.quadraticCurveTo(-1, 1.8, 0, 2.3);
  const body = new THREE.ExtrudeGeometry(shape, {depth:.4, bevelThickness:.3, bevelSize:.25, bevelSegments:8, curveSegments:32}); body.center();
  const lens = new THREE.Group();
  const ring = new THREE.Mesh(new THREE.TorusGeometry(.95, .2, 24, 64), mat(0xffffff));
  const glass = new THREE.Mesh(new THREE.CircleGeometry(.85, 48), new THREE.MeshPhongMaterial({color:0xbae6fd, transparent:true, opacity:.6, shininess:200}));
  const grip = new THREE.Mesh(new THREE.CylinderGeometry(.2, .2, 1.4, 24), mat(0xfb923c));
  grip.position.set(1.15, -1.15, 0); grip.rotation.z = Math.PI / 4;
  lens.add(ring, glass, grip); lens.position.set(.3, .2, 1.1);
  g.add(new THREE.Mesh(body, mat(0x4f46e5)), lens);
  const sun = new THREE.DirectionalLight(0xffffff, .7); sun.position.set(-3, 4, 6);
  scene.add(g, sun, new THREE.HemisphereLight(0xffffff, 0xc7d2fe, .7));
  let mx = 0, my = 0;
  addEventListener("pointermove", e => { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; });
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  (function loop(time = 0) {
    r.setSize(c.clientWidth, c.clientHeight, false); cam.aspect = c.clientWidth / c.clientHeight; cam.updateProjectionMatrix();
    if (!still) { g.rotation.y = mx * .9 + scrollY / 250 + Math.sin(time / 1500) * .2; g.rotation.x = my * .4; lens.position.y = .2 + Math.sin(time / 700) * .15; }
    r.render(scene, cam); requestAnimationFrame(loop);
  })();
} catch (err) { $("shield").hidden = true; }
