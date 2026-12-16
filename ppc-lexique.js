/* Lexique du site PPC GT1 : termes reliés à leur définition, bulle au survol, filtre de la page du lexique,
   retour à la page lue. Les termes viennent de donnees/lexique.json, écrit par le générateur (ppc_site/lexique.py).
   Dans chaque page, la première occurrence d'un terme devient un lien vers sa ligne du lexique, avec une bulle ;
   les occurrences suivantes d'un sigle reçoivent une infobulle simple. Les expressions figées du lexique
   (charte/lexique-expressions.csv) couvrent les termes plus courts qu'elles contiennent sans être reliées. Sans JavaScript, la liste repliée
   « termes du lexique employés sur cette page », en bas de page, reste disponible.
   Association PPC, GT1. Code sous licence MIT. */
(() => {
  const SCRIPT = document.currentScript && document.currentScript.src || '';
  const BASE = SCRIPT ? SCRIPT.replace(/ppc-lexique\.js.*$/, '') : '/';
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const norm = (s) => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const lireProfil = () => { try { return JSON.parse(localStorage.getItem('ppc-profil') || '{}') || {}; } catch { return {}; } };

  /* ---------- Bulle de définition ---------- */
  let bulle = null, courant = null, minuterie = 0, tactile = false;
  function creer() {
    bulle = document.createElement('div');
    bulle.className = 'ppc-bulle';
    bulle.id = 'ppc-bulle';
    bulle.setAttribute('role', 'tooltip');
    bulle.hidden = true;
    bulle.addEventListener('mouseenter', () => clearTimeout(minuterie));
    bulle.addEventListener('mouseleave', () => cacher(250));
    document.body.appendChild(bulle);
  }
  function montrer(a) {
    if (!bulle) creer();
    clearTimeout(minuterie);
    if (courant && courant !== a) courant.removeAttribute('aria-describedby');
    courant = a;
    const d = a.dataset;
    bulle.innerHTML = `<p class="ppc-bulle-titre"><strong>${esc(d.terme)}</strong>${d.longue ? ` <span>${esc(d.longue)}</span>` : ''}</p>`
      + `<p>${esc(d.def || '')}</p><a href="${esc(a.href)}">Voir dans le lexique ›</a>`
      + (tactile ? '<button type="button" class="ppc-bulle-fermer" aria-label="Fermer">×</button>' : '');
    bulle.hidden = false;
    a.setAttribute('aria-describedby', 'ppc-bulle');
    const r = a.getBoundingClientRect();
    const l = Math.min(bulle.offsetWidth, innerWidth - 16);
    const x = Math.max(8, Math.min(r.left, innerWidth - l - 8));
    let y = r.bottom + 6;
    if (y + bulle.offsetHeight > innerHeight - 8 && r.top > bulle.offsetHeight + 14) y = r.top - bulle.offsetHeight - 6;
    bulle.style.left = `${x + scrollX}px`;
    bulle.style.top = `${y + scrollY}px`;
    bulle.querySelector('.ppc-bulle-fermer')?.addEventListener('click', () => cacher(0));
  }
  function cacher(delai = 150) {
    clearTimeout(minuterie);
    minuterie = setTimeout(() => {
      if (bulle) bulle.hidden = true;
      courant?.removeAttribute('aria-describedby');
      courant = null;
    }, delai);
  }
  const terme = (e) => e.target instanceof Element && e.target.closest('a.ppc-terme');
  document.addEventListener('pointerdown', (e) => { tactile = e.pointerType === 'touch' || e.pointerType === 'pen'; }, true);
  document.addEventListener('mouseover', (e) => { const a = terme(e); if (a && !tactile) { clearTimeout(minuterie); minuterie = setTimeout(() => montrer(a), 120); } });
  document.addEventListener('mouseout', (e) => { if (terme(e) && !tactile) cacher(250); });
  document.addEventListener('focusin', (e) => { const a = terme(e); if (a) montrer(a); });
  document.addEventListener('focusout', (e) => { if (terme(e)) cacher(300); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') cacher(0); });
  // Sur écran tactile, un premier toucher affiche la définition ; le lien de la bulle mène au lexique.
  document.addEventListener('click', (e) => {
    const a = terme(e);
    if (a && tactile && courant !== a) { e.preventDefault(); montrer(a); return; }
    if (!a && bulle && !bulle.hidden && !bulle.contains(e.target)) cacher(0);
  });

  /* ---------- Liens vers le lexique ---------- */
  const IGNORES = 'a, abbr, code, pre, kbd, script, style, svg, h1, h2, h3, h4, h5, h6, button, select, textarea, summary, '
    + 'figcaption, dt, th, .ppc-termes-page, .ppc-schema, .ppc-lexique-filtre, .ppc-repere, .ppc-etapes-parcours, .ppc-cycle, '
    + '.ppc-frise-jalons, .expressive-code, .ppc-sans-lexique, .ppc-etiquettes, .ppc-lexique-table';
  const echapper = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  function relier(termes) {
    const zone = document.querySelector('.sl-markdown-content');
    if (!zone || document.documentElement.lang === 'en' || /\/lexique\/$/.test(location.pathname)) return;
    const sens = new Map(), insens = new Map();
    for (const t of termes) for (const { f, c } of t.formes) {
      if (c) { if (!sens.has(f)) sens.set(f, t); } else if (!insens.has(f.toLowerCase())) insens.set(f.toLowerCase(), t);
    }
    const expr = (cles, dr) => {
      const alt = [...cles].sort((a, b) => b.length - a.length).map(echapper).join('|');
      // fin de forme : ni lettre, ni chiffre, ni tiret, ni point suivi d'un caractère (« kernel.org » n'est pas « kernel »)
      return alt ? new RegExp(`(?<![\\p{L}\\p{N}_/-])(${alt})(?![\\p{L}\\p{N}_-]|\\.[\\p{L}\\p{N}])`, dr) : null;
    };
    const rs = expr(sens.keys(), 'gu'), ri = expr(insens.keys(), 'giu');
    const vus = new Set();
    const marcheur = document.createTreeWalker(zone, NodeFilter.SHOW_TEXT, {
      acceptNode: (n) => (n.nodeValue.trim().length > 1 && !n.parentElement.closest(IGNORES) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT),
    });
    const noeuds = [];
    while (marcheur.nextNode()) noeuds.push(marcheur.currentNode);
    for (const n of noeuds) {
      const v = n.nodeValue, res = [];
      for (const [rx, table, nm, sigle] of [[rs, sens, (s) => s, true], [ri, insens, (s) => s.toLowerCase(), false]]) {
        if (!rx) continue;
        rx.lastIndex = 0;
        let m;
        while ((m = rx.exec(v))) { const t = table.get(nm(m[1])); if (t) res.push({ i: m.index, j: m.index + m[1].length, t, sigle }); }
      }
      if (!res.length) continue;
      res.sort((a, b) => a.i - b.i || b.j - a.j);
      const frag = document.createDocumentFragment();
      let pos = 0, fin = -1, change = false;
      for (const r of res) {
        if (r.i < fin) continue;
        fin = r.j;
        if (r.t.bloque) continue; // expression figée (« bande de roulement ») : le terme qu'elle contient n'est pas relié
        let el = null;
        if (!vus.has(r.t.id)) {
          vus.add(r.t.id);
          el = document.createElement('a');
          el.className = 'ppc-terme';
          el.href = `${BASE}lexique/#${r.t.id}`;
          el.dataset.terme = r.t.terme;
          if (r.t.longue) el.dataset.longue = r.t.longue;
          el.dataset.def = r.t.def;
        } else if (r.sigle && (r.t.longue || r.t.def)) {
          el = document.createElement('abbr');
          el.title = r.t.longue || r.t.def;
        }
        if (!el) continue;
        el.textContent = v.slice(r.i, r.j);
        frag.append(v.slice(pos, r.i), el);
        pos = r.j;
        change = true;
      }
      if (!change) continue;
      frag.append(v.slice(pos));
      n.replaceWith(frag);
    }
  }
  fetch(BASE + 'donnees/lexique.json').then((r) => r.json()).then(relier).catch(() => { /* hors ligne : pas de liens */ });

  /* ---------- Page du lexique ---------- */
  const filtre = document.querySelector('[data-ppc-lexique]');
  if (!filtre) return;
  const lignes = [...document.querySelectorAll('.ppc-lexique-table tbody tr')];
  const sections = [...document.querySelectorAll('.ppc-lexique-lettre')];
  const puces = [...filtre.querySelectorAll('.ppc-filtre-puce')];
  const champ = filtre.querySelector('[data-cherche]');
  const role = filtre.querySelector('[data-role]');
  const communs = filtre.querySelector('[data-transverse]');
  const compte = filtre.querySelector('[data-compte]');
  const p = lireProfil();
  const choisis = new Set(p.domaines || []);
  if (p.role) role.value = p.role;

  function appliquer() {
    const q = norm(champ.value.trim());
    let n = 0;
    for (const tr of lignes) {
      const doms = (tr.dataset.domaines || '').split(' ').filter(Boolean);
      const okDom = !choisis.size || doms.some((d) => choisis.has(d)) || (communs.checked && tr.dataset.transverse === '1');
      const okRole = !role.value || (tr.dataset.roles || '').split(' ').includes(role.value);
      const okTexte = !q || (tr.dataset.texte || '').includes(q);
      tr.hidden = !(okDom && okRole && okTexte);
      if (!tr.hidden) n++;
    }
    for (const s of sections) {
      const vide = !s.querySelector('tbody tr:not([hidden])');
      s.hidden = vide;
      const lien = document.querySelector(`.ppc-lexique-lettres a[href="#${s.dataset.lettre.toLowerCase()}"]`);
      lien?.classList.toggle('ppc-lettre-vide', vide);
    }
    for (const b of puces) b.setAttribute('aria-pressed', String(b.dataset.domaine ? choisis.has(b.dataset.domaine) : !choisis.size));
    compte.textContent = n === lignes.length ? `${n} termes affichés` : `${n} termes affichés sur ${lignes.length}`;
  }
  puces.forEach((b) => b.addEventListener('click', () => {
    const d = b.dataset.domaine;
    if (!d) choisis.clear();
    else if (choisis.has(d)) choisis.delete(d);
    else choisis.add(d);
    appliquer();
  }));
  champ.addEventListener('input', appliquer);
  role.addEventListener('change', appliquer);
  communs.addEventListener('change', appliquer);
  appliquer();

  // Arrivée sur un terme : ligne mise en évidence, visible même hors du filtre, et retour à la page lue.
  function cibler() {
    const id = decodeURIComponent(location.hash.slice(1));
    const tr = id && document.getElementById(id);
    if (!tr || tr.tagName !== 'TR') return;
    if (tr.hidden) { choisis.clear(); champ.value = ''; role.value = ''; appliquer(); }
    lignes.forEach((l) => l.classList.toggle('ppc-cible', l === tr));
    tr.scrollIntoView({ block: 'center' });
  }
  let pas = 1; // nombre d'entrées d'historique depuis l'arrivée (les ancres en ajoutent)
  addEventListener('hashchange', () => { pas++; cibler(); });
  cibler();
  let venant = '';
  try { const r = new URL(document.referrer); if (r.origin === location.origin && !r.pathname.includes('/lexique/')) venant = r.href; } catch { /* arrivée directe */ }
  if (venant) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'ppc-retour';
    b.textContent = '‹ Revenir à la page lue';
    b.addEventListener('click', () => (history.length > pas ? history.go(-pas) : (location.href = venant)));
    document.body.appendChild(b);
  }
})();
