/* Vidéo de vœux 2027 plein écran à l'ouverture du site.
   Pour la retirer : supprimer la ligne <script src="assets/js/voeux.js"> dans index.html. */
(function () {
  "use strict";
  // Dernier jour d'affichage : 15 janvier 2027 inclus (heure de Tunis).
  if (Date.now() >= Date.parse("2027-01-16T00:00:00+01:00")) return;
  // Ne pas rejouer quand le visiteur revient d'une autre page du site.
  try {
    if (document.referrer && new URL(document.referrer).host === location.host) return;
  } catch (e) {}

  const css = document.createElement("style");
  css.textContent = `
    .voeux{position:fixed;inset:0;z-index:1000;display:flex;align-items:center;justify-content:center;
      background:radial-gradient(circle at 50% 45%,#16305f,#070d1f 75%);transition:opacity .6s}
    .voeux.fin{opacity:0;pointer-events:none}
    .voeux video,.voeux img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
    .voeux video::-webkit-media-controls-start-playback-button{display:none!important;-webkit-appearance:none}
    .voeux button{position:absolute;font:600 15px/1 Inter,system-ui,sans-serif;color:#fff;cursor:pointer;
      min-height:46px;padding:0 20px;border-radius:23px;border:1px solid rgba(232,207,142,.7);background:rgba(7,13,31,.75)}
    .voeux button:focus-visible{outline:3px solid #e8cf8e;outline-offset:3px}
    .voeux-passer{top:calc(16px + env(safe-area-inset-top));right:16px}
    .voeux-son{bottom:calc(24px + env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);white-space:nowrap}
    .voeux.muet{cursor:pointer}
    .voeux.muet .voeux-son{background:#e8cf8e;color:#0a0e1a;min-height:58px;border-radius:29px;padding:0 26px;font-size:17px;
      bottom:calc(12vh + env(safe-area-inset-bottom));animation:voeux-pouls 1.3s ease-in-out infinite}
    @keyframes voeux-pouls{50%{box-shadow:0 0 0 14px rgba(232,207,142,.22)}}
    @media (prefers-reduced-motion:reduce){.voeux.muet .voeux-son{animation:none}}
    @media (max-height:500px){.voeux.muet .voeux-son{bottom:12px;min-height:46px}}
`;
  document.head.appendChild(css);

  const box = document.createElement("div");
  box.className = "voeux";
  box.setAttribute("role", "dialog");
  box.setAttribute("aria-modal", "true");
  box.setAttribute("aria-label", "Vœux 2027 de International Shipping Company");
  box.innerHTML = `
    <video muted autoplay playsinline webkit-playsinline preload="auto" poster="assets/video/bonne-annee-2027.jpg" src="assets/video/bonne-annee-2027.mp4?v=2"></video>
    <button type="button" class="voeux-son">Couper le son</button>
    <button type="button" class="voeux-passer">Entrer sur le site</button>`;
  document.body.prepend(box);
  const racine = document.documentElement;
  racine.style.overflow = "hidden";

  const video = box.querySelector("video");
  const son = box.querySelector(".voeux-son");
  const passer = box.querySelector(".voeux-passer");
  let ferme = false;
  let secours = null; // image animée, si la vidéo ne peut pas démarrer seule
  let minuterie = 0;

  function fermer() {
    if (ferme) return;
    ferme = true;
    racine.style.overflow = "";
    document.removeEventListener("keydown", touche);
    clearTimeout(minuterie);
    video.pause();
    box.classList.add("fin");
    setTimeout(() => box.remove(), 650);
  }
  function touche(e) {
    if (e.key === "Escape") return fermer();
    if (e.key !== "Tab") return;
    // Garder le focus dans la fenêtre de vœux.
    const b = [...box.querySelectorAll("button:not([hidden])")];
    const i = b.indexOf(document.activeElement);
    e.preventDefault();
    b[(i + (e.shiftKey ? -1 : 1) + b.length) % b.length].focus();
  }

  passer.addEventListener("click", fermer);
  document.addEventListener("keydown", touche);
  video.addEventListener("ended", () => setTimeout(fermer, 800));
  video.addEventListener("error", fermer);

  function etat() {
    box.classList.toggle("muet", video.muted);
    son.textContent = video.muted ? "🔊 Touchez l'écran pour la musique" : "Couper le son";
  }
  // Vidéo refusée par le téléphone (ex. économie d'énergie iPhone) : la même
  // animation en image, que le navigateur anime toujours sans autorisation.
  function lancerImage() {
    if (ferme || secours) return;
    secours = new Image();
    secours.alt = "Bonne année 2027 — International Shipping Company";
    const finir = () => { minuterie = setTimeout(fermer, 11000); };
    secours.onload = finir;
    secours.onerror = finir;
    secours.src = "assets/video/bonne-annee-2027.webp";
    video.after(secours);
  }
  function lancerMuet() {
    if (ferme) return;
    video.muted = true;
    etat();
    video.play().catch(() => { if (video.paused) lancerImage(); });
  }
  function lancerAvecSon() {
    video.muted = false;
    etat();
    return video.play();
  }

  // Un toucher n'importe où : la vidéo repart du début avec la musique.
  box.addEventListener("click", (e) => {
    if (ferme || e.target === passer) return;
    if (video.muted || video.paused) {
      video.currentTime = 0;
      lancerAvecSon().catch(lancerMuet);
    } else if (e.target === son) {
      video.muted = true;
      etat();
    }
  });
  video.addEventListener("playing", () => {
    clearTimeout(minuterie);
    if (secours) { secours.remove(); secours = null; }
  });

  // Téléphones et tablettes : le son y est toujours bloqué avant un toucher, et une
  // tentative avec son peut empêcher le démarrage ; on lance donc tout de suite sans son.
  // Ordinateurs : essayer d'abord avec la musique.
  if (navigator.maxTouchPoints > 0) lancerMuet();
  else lancerAvecSon().catch(lancerMuet);
})();
