/* Vœux 2027 : page d'accueil « Entrer », puis vidéo plein écran avec musique.
   L'appui sur « Entrer » est ce qui autorise le son (règle iPhone/Android/Chrome).
   Pour la retirer : supprimer la ligne <script src="assets/js/voeux.js"> dans index.html. */
(function () {
  "use strict";
  // Dernier jour d'affichage : 15 janvier 2027 inclus (heure de Tunis).
  if (Date.now() >= Date.parse("2027-01-16T00:00:00+01:00")) return;
  // Retour d'une autre page du site : ne pas rejouer si la vidéo a déjà été lancée dans cet
  // onglet, ou si le lien vise une section (#contact). Une actualisation la réaffiche toujours.
  try {
    const nav = performance.getEntriesByType("navigation")[0];
    const interne = document.referrer && new URL(document.referrer).host === location.host;
    if (interne && !(nav && nav.type === "reload") &&
        (location.hash || sessionStorage.getItem("voeux2027"))) return;
  } catch (e) {}

  const css = document.createElement("style");
  css.textContent = `
    .voeux{position:fixed;inset:0;z-index:1000;background:radial-gradient(circle at 50% 45%,#16305f,#070d1f 75%);transition:opacity .6s}
    .voeux.fin{opacity:0;pointer-events:none}
    .voeux video{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
    .voeux button{font:600 15px/1 Inter,system-ui,sans-serif;color:#fff;cursor:pointer;
      min-height:46px;padding:0 20px;border-radius:23px;border:1px solid rgba(232,207,142,.7);background:rgba(7,13,31,.75)}
    .voeux button:focus-visible{outline:3px solid #fff;outline-offset:4px}
    .voeux-accueil{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;
      gap:clamp(14px,3.5vh,30px);padding:20px;text-align:center;color:#fff}
    .voeux-accueil img{width:min(46vw,34vh,230px);height:auto;border-radius:24px;background:#fff;box-shadow:0 18px 50px rgba(0,0,0,.45)}
    .voeux-accueil p{margin:0;font:700 clamp(21px,6vw,34px)/1.25 "Playfair Display",Georgia,serif;color:#fff}
    .voeux .voeux-entrer{min-height:62px;padding:0 54px;border-radius:31px;border:0;font-size:20px;color:#0a0e1a;
      background:linear-gradient(135deg,#e8cf8e,#c9a961);box-shadow:0 10px 30px rgba(201,169,97,.35)}
    .voeux-flash{display:inline-flex;align-items:center;min-height:56px;padding:0 30px;border-radius:28px;text-decoration:none;
      font:700 18px/1 Inter,system-ui,sans-serif;color:#fff;background:#c4261d;box-shadow:0 10px 30px rgba(196,38,29,.4)}
    .voeux-flash:focus-visible{outline:3px solid #fff;outline-offset:4px}
    .voeux-passer{position:absolute;top:calc(16px + env(safe-area-inset-top));right:16px}
    .voeux-son{position:absolute;bottom:calc(24px + env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);white-space:nowrap}
    .voeux [hidden]{display:none}`;
  document.head.appendChild(css);

  const box = document.createElement("div");
  box.className = "voeux";
  box.setAttribute("role", "dialog");
  box.setAttribute("aria-modal", "true");
  box.setAttribute("aria-label", "International Shipping Company");
  box.innerHTML = `
    <video playsinline webkit-playsinline preload="auto" src="assets/video/bonne-annee-2027.mp4?v=2" hidden></video>
    <button type="button" class="voeux-son" hidden>Couper le son</button>
    <button type="button" class="voeux-passer" hidden>Passer</button>
    <div class="voeux-accueil">
      <img src="assets/img/logo-isc.jpg" alt="Logo ISC" />
      <p>International Shipping Company</p>
      <button type="button" class="voeux-entrer">Entrer</button>
      <a class="voeux-flash" href="actualites.html">Flash News Shipping</a>
    </div>`;
  document.body.prepend(box);
  const racine = document.documentElement;
  racine.style.overflow = "hidden";

  const video = box.querySelector("video");
  const accueil = box.querySelector(".voeux-accueil");
  const entrer = box.querySelector(".voeux-entrer");
  const son = box.querySelector(".voeux-son");
  const passer = box.querySelector(".voeux-passer");
  let ferme = false;

  function fermer() {
    if (ferme) return;
    ferme = true;
    racine.style.overflow = "";
    document.removeEventListener("keydown", touche);
    video.pause();
    box.classList.add("fin");
    setTimeout(() => box.remove(), 650);
  }
  function touche(e) {
    if (e.key === "Escape") return fermer();
    if (e.key !== "Tab") return;
    // Garder le focus dans la fenêtre de vœux.
    const b = [...box.querySelectorAll("button, a")].filter((x) => x.offsetParent !== null || x.getClientRects().length);
    const i = b.indexOf(document.activeElement);
    e.preventDefault();
    b[(i + (e.shiftKey ? -1 : 1) + b.length) % b.length].focus();
  }
  document.addEventListener("keydown", touche);

  entrer.addEventListener("click", () => {
    try { sessionStorage.setItem("voeux2027", "1"); } catch (e) {}
    accueil.hidden = true;
    video.hidden = son.hidden = passer.hidden = false;
    // Vidéo illisible : ne jamais bloquer l'accès au site.
    if (video.error) return fermer();
    video.addEventListener("error", fermer);
    video.muted = false;
    video.play().catch(fermer);
  });
  son.addEventListener("click", () => {
    video.muted = !video.muted;
    son.textContent = video.muted ? "Remettre le son" : "Couper le son";
  });
  passer.addEventListener("click", fermer);
  video.addEventListener("ended", () => setTimeout(fermer, 800));
})();
