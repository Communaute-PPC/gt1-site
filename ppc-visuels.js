/* Vues interactives du site PPC GT1 : carte des liens, diagnostic pas à pas, grille des fiches.
   Elles lisent donnees/guides/<guide>.json, produit par le générateur à partir des CSV des guides.
   Association PPC, GT1. Code sous licence MIT. */
(() => {
  const SCRIPT = document.currentScript && document.currentScript.src || '';
  const BASE = SCRIPT ? SCRIPT.replace(/ppc-visuels\.js.*$/, '') : '/';
  const NS = 'http://www.w3.org/2000/svg';
  const cache = {};
  const charger = id => cache[id] || (cache[id] = fetch(BASE + 'donnees/guides/' + id + '.json').then(r => r.json()));
  const lien = p => BASE + String(p).replace(/^\//, '');
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const icone = (trace, cls = '') => `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${trace}</svg>`;
  const NATURE = { defaut: 'Défaut de conception', obsolescence: 'Obsolescence' };

  function index(D) {
    D.EX = {}; D.expositions.forEach((e, i) => { e.i = i; D.EX[e.code] = e; });
    D.FI = {}; D.fiches.forEach(f => { D.FI[f.id] = f; });
    return D;
  }
  const puce = (D, c, sec) => {
    const e = D.EX[c]; if (!e) return '';
    return `<span class="ppc-puce${sec ? ' ppc-puce-s' : ''}" style="--c:${e.couleur}" title="${esc(e.libelle)}">${icone(e.icone)}${esc(e.court)}</span>`;
  };

  /* ---------- Carte des liens : expositions, fiches, symptômes ---------- */
  function graphe(cadre, D) {
    const L = D.L, W = 1000, X = [0, 385, 770], LW = [215, 235, 230], PAS = 40, TOP = 58, HN = 30;
    const E = D.expositions.map(x => ({ t: 'E', id: x.code, lib: x.court, c: x.couleur, x0: x }));
    const poids = {};
    D.fiches.forEach(f => { let s = 0, n = 0; f.expo_p.forEach(c => { s += 2 * D.EX[c].i; n += 2; }); f.expo_s.forEach(c => { s += D.EX[c].i; n += 1; }); poids[f.id] = n ? s / n : 0; });
    const C = [...D.fiches].sort((a, b) => poids[a.id] - poids[b.id]).map(f => ({ t: 'C', id: f.id, lib: f.nom, f }));
    const pos = {}; C.forEach((n, i) => { pos[n.id] = i; });
    const S = D.symptomes.map(s => ({ t: 'S', id: s.id, lib: s.court, s, b: s.fiches.reduce((a, i) => a + (pos[i] || 0), 0) / Math.max(1, s.fiches.length) })).sort((a, b) => a.b - b.b);
    const lignes = Math.max(C.length, E.length, S.length), H = TOP + lignes * PAS;
    const place = (arr, col) => { const p = (lignes * PAS) / arr.length; arr.forEach((n, i) => { n.x = X[col]; n.w = LW[col]; n.y = TOP + i * p + (p - HN) / 2; n.cy = n.y + HN / 2; }); };
    place(E, 0); place(C, 1); place(S, 2);
    const idx = {}; [...E, ...C, ...S].forEach(n => { idx[n.t + n.id] = n; });

    cadre.innerHTML = `<div class="ppc-graphe-tete"><div><h3>${esc(L.carte_titre || 'Carte des liens')}</h3><p>${esc(L.carte_intro || '')}</p></div></div>
      <p class="ppc-glisser">\u2194 Faites glisser la carte vers la gauche pour voir les symptômes.</p>
      <div class="ppc-graphe-defile"><svg role="img" aria-label="Carte des liens"></svg></div>
      <div class="ppc-legende"><span><i></i>${esc(L.legende_p || 'principale')}</span><span><i class="s"></i>${esc(L.legende_s || 'secondaire')}</span><span><i class="m"></i>symptôme causé (trait épais : suspect n° 1)</span></div>
      <div class="ppc-graphe-info" aria-live="polite"></div>`;
    const svg = cadre.querySelector('svg'), info = cadre.querySelector('.ppc-graphe-info');
    svg.setAttribute('viewBox', `0 0 ${W} ${H + 8}`);
    const mk = (t, a, p) => { const n = document.createElementNS(NS, t); for (const k in a) n.setAttribute(k, a[k]); (p || svg).appendChild(n); return n; };
    const cols = L.carte_colonnes || [['Ce que subit le produit', '{n} expositions'], ['Ce qui casse', 'points fragiles'], ['Ce que l\'on constate', 'symptômes']];
    cols.forEach((h, i) => {
      mk('text', { x: X[i], y: 20, class: 'ppc-entete' }).textContent = h[0];
      mk('text', { x: X[i], y: 39, class: 'ppc-entete2' }).textContent = String(h[1]).replace('{n}', D.expositions.length);
    });
    const gL = mk('g', {}), gN = mk('g', {});
    const liens = [];
    const courbe = (a, b) => { const x1 = a.x + a.w, x2 = b.x, m = (x1 + x2) / 2; return `M${x1},${a.cy} C${m},${a.cy} ${m},${b.cy} ${x2},${b.cy}`; };
    C.forEach(n => {
      n.f.expo_p.forEach(c => idx['E' + c] && liens.push({ a: idx['E' + c], b: n, col: D.EX[c].couleur, w: 4, p: 1 }));
      n.f.expo_s.forEach(c => idx['E' + c] && liens.push({ a: idx['E' + c], b: n, col: D.EX[c].couleur, w: 1.6, p: 0 }));
    });
    S.forEach(n => n.s.fiches.forEach((fid, k) => idx['C' + fid] && liens.push({ a: idx['C' + fid], b: n, col: '#5B6B7C', w: k === 0 ? 3 : 1.6, p: 1 })));
    liens.forEach(l => { l.el = mk('path', { d: courbe(l.a, l.b), class: 'ppc-lien', stroke: l.col, 'stroke-width': l.w, opacity: l.a.t === 'E' ? (l.p ? .55 : .4) : .22, 'stroke-dasharray': l.p ? '' : '5 4', fill: 'none' }, gL); });
    [...E, ...C, ...S].forEach(n => {
      const g = mk('g', { class: 'ppc-noeud ppc-noeud-' + n.t, tabindex: 0, role: 'button', 'aria-label': n.lib }, gN); n.el = g;
      mk('rect', { x: n.x, y: n.y, width: n.w, height: HN, rx: 9, fill: n.t === 'E' ? n.c : '#fff', stroke: n.t === 'E' ? n.c : (n.t === 'C' ? '#1A8C8C' : '#5B6B7C'), 'stroke-width': n.t === 'E' ? 0 : 1.5 }, g);
      if (n.t === 'C' && n.f.expo_p[0]) mk('rect', { x: n.x, y: n.y, width: 6, height: HN, rx: 3, fill: D.EX[n.f.expo_p[0]].couleur }, g);
      if (n.t === 'E') { const ic = mk('g', { transform: `translate(${n.x + 8},${n.y + 4}) scale(.9)`, fill: 'none', stroke: '#fff', 'stroke-width': 2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, g); ic.innerHTML = n.x0.icone; }
      const t = mk('text', { x: n.t === 'E' ? n.x + 36 : n.x + 14, y: n.cy + 4.5, fill: n.t === 'E' ? '#fff' : '#1B2633', 'font-weight': n.t === 'S' ? 400 : 700, 'font-size': 13.5 }, g);
      t.textContent = n.lib.length > 30 ? n.lib.slice(0, 29) + '…' : n.lib;
      mk('title', {}, g).textContent = n.t === 'C' ? n.f.composant : (n.t === 'E' ? n.x0.libelle : n.s.symptome);
    });
    const voisins = n => {
      const on = new Set([n]), ls = new Set();
      const de = x => liens.filter(l => l.a === x), vers = x => liens.filter(l => l.b === x);
      if (n.t === 'E') de(n).forEach(l => { ls.add(l); on.add(l.b); de(l.b).forEach(m => { ls.add(m); on.add(m.b); }); });
      if (n.t === 'C') { vers(n).forEach(l => { ls.add(l); on.add(l.a); }); de(n).forEach(l => { ls.add(l); on.add(l.b); }); }
      if (n.t === 'S') vers(n).forEach(l => { ls.add(l); on.add(l.a); vers(l.a).forEach(m => { ls.add(m); on.add(m.a); }); });
      return { on, ls };
    };
    let fixe = null;
    const tous = [...E, ...C, ...S];
    const surligne = n => {
      svg.classList.toggle('ppc-focus', !!n);
      liens.forEach(l => l.el.classList.remove('on')); tous.forEach(x => x.el.classList.remove('on'));
      if (!n) return; const v = voisins(n); v.ls.forEach(l => l.el.classList.add('on')); v.on.forEach(x => x.el.classList.add('on'));
    };
    const diag = cadre.dataset.diagnostic || lien(D.base + '/diagnostic/');
    const decrire = n => {
      if (!n) { info.innerHTML = '<span class="ppc-vide">Survolez ou touchez un élément pour suivre ses liens. Un point fragile ouvre sa fiche, un symptôme lance le diagnostic.</span>'; return; }
      if (n.t === 'E') {
        const cs = C.filter(c => c.f.expo_p.includes(n.id) || c.f.expo_s.includes(n.id));
        info.innerHTML = `${puce(D, n.id)} <b>${esc(n.x0.libelle)}</b> <span class="ppc-doux">${esc(n.x0.exemples)}</span><div class="ppc-liens">${cs.map(c => `<a href="${lien(c.f.lien)}">${esc(c.lib)}</a>`).join('')}</div>`;
      }
      if (n.t === 'C') info.innerHTML = `<b>${esc(n.f.composant)}</b> <span class="ppc-doux">${esc(n.f.message)}</span> <a class="ppc-bouton" href="${lien(n.f.lien)}">Ouvrir la fiche</a>`;
      if (n.t === 'S') info.innerHTML = `<b>${esc(n.s.symptome)}</b> <span class="ppc-doux">Premier test : ${esc(n.s.test)}</span> <a class="ppc-bouton ppc-fort" href="${diag}?s=${encodeURIComponent(n.id)}">Lancer le diagnostic</a>`;
    };
    decrire(null);
    tous.forEach(n => {
      n.el.addEventListener('mouseenter', () => { if (!fixe) { surligne(n); decrire(n); } });
      n.el.addEventListener('mouseleave', () => { if (!fixe) surligne(null); });
      const act = () => { fixe = fixe === n ? null : n; surligne(fixe); decrire(fixe || n); };
      n.el.addEventListener('click', act);
      n.el.addEventListener('dblclick', () => { if (n.t === 'C') location.href = lien(n.f.lien); });
      n.el.addEventListener('keydown', ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); act(); } });
    });
    svg.addEventListener('click', ev => { if (ev.target === svg) { fixe = null; surligne(null); decrire(null); } });
  }

  /* ---------- Diagnostic pas à pas ---------- */
  function diagnostic(cadre, D) {
    const L = D.L, etat = { s: new URLSearchParams(location.search).get('s'), e: new Set() };
    cadre.innerHTML = `
      <div class="ppc-pas"><span>1</span><h3>Que constate-t-on ?</h3></div>
      <div class="ppc-tuiles">${D.symptomes.map(s => `<button type="button" data-s="${esc(s.id)}" aria-pressed="false"><b>${esc(s.court)}</b><small>${s.fiches.length} suspect${s.fiches.length > 1 ? 's' : ''}</small></button>`).join('')}</div>
      <div class="ppc-pas"><span>2</span><h3>${esc(L.pas2 || 'Dans quelles conditions le produit vit-il ?')} <small>(facultatif, affine le classement)</small></h3></div>
      <div class="ppc-filtre-ligne">${D.expositions.map(e => `<button type="button" data-e="${e.code}" aria-pressed="false" style="--c:${e.couleur}">${icone(e.icone)}${esc(e.court)}</button>`).join('')}</div>
      <div class="ppc-pas ppc-pas-3"><span>3</span><h3>Suspects, tests et remèdes</h3></div>
      <div class="ppc-resultats" aria-live="polite"></div>`;
    const res = cadre.querySelector('.ppc-resultats');
    const maj = () => {
      cadre.querySelectorAll('[data-s]').forEach(b => b.setAttribute('aria-pressed', b.dataset.s === etat.s));
      cadre.querySelectorAll('[data-e]').forEach(b => b.setAttribute('aria-pressed', etat.e.has(b.dataset.e)));
      if (!etat.s) { res.innerHTML = '<div class="ppc-vide-carte">Choisissez un symptôme à l\'étape 1 : les suspects apparaissent ici, classés, avec le test qui les confirme.</div>'; return; }
      const s = D.symptomes.find(x => x.id === etat.s); if (!s) return;
      const n = s.fiches.length;
      const cl = s.fiches.filter(id => D.FI[id]).map((id, k) => {
        const f = D.FI[id], p = f.expo_p.filter(c => etat.e.has(c)), q = f.expo_s.filter(c => etat.e.has(c));
        return { f, k, p, q, sc: (n - k) + 3 * p.length + q.length };
      }).sort((a, b) => b.sc - a.sc || a.k - b.k);
      res.innerHTML = `<div class="ppc-premier"><b>${esc(s.symptome)}</b><span>Premier test conseillé : ${esc(s.test)}</span></div>
        <ol class="ppc-suspects">${cl.map((x, i) => `<li><div class="ppc-rang">${i + 1}</div><div class="ppc-suspect">
          <div class="ppc-suspect-tete"><h4><a href="${lien(x.f.lien)}">${esc(x.f.composant)}</a></h4><div>${x.f.expo_p.map(c => puce(D, c)).join('')}${x.f.expo_s.map(c => puce(D, c, 1)).join('')}</div></div>
          <div class="ppc-flux"><div><b>Test rapide</b>${esc(x.f.test)}</div><div><b>Seuil de décision</b>${esc(x.f.seuil)}</div><div><b>Remède</b>${esc(x.f.remede)}</div></div>
          ${x.f.securite ? `<p class="ppc-secu"><b>Sécurité :</b> ${esc(x.f.securite)}</p>` : ''}
          <p class="ppc-doux">${x.p.length || x.q.length ? esc(L.remonte || 'Remonte avec') + ' : ' + [...x.p, ...x.q].map(c => D.EX[c].court.toLowerCase()).join(', ') : (etat.e.size ? esc(L.aucune_cause || 'Aucune condition choisie ne le favorise') : 'Ordre de probabilité de la base')}</p>
        </div></li>`).join('')}</ol>`;
    };
    cadre.querySelectorAll('[data-s]').forEach(b => b.addEventListener('click', () => {
      etat.s = etat.s === b.dataset.s ? null : b.dataset.s; maj();
      if (etat.s) cadre.querySelector('.ppc-pas-3').scrollIntoView({ behavior: 'smooth', block: 'start' });
    }));
    cadre.querySelectorAll('[data-e]').forEach(b => b.addEventListener('click', () => { const c = b.dataset.e; etat.e.has(c) ? etat.e.delete(c) : etat.e.add(c); maj(); }));
    maj();
    if (etat.s) setTimeout(() => cadre.querySelector('.ppc-pas-3').scrollIntoView({ block: 'start' }), 200);
  }

  /* ---------- Grille des fiches, filtrable ---------- */
  function fiches(cadre, D) {
    const ORDRE = ['tronc-commun', 'embarque', 'applications', 'cloud'];
    const rang = f => { const i = ORDRE.indexOf(f.volet); return i < 0 ? 99 : i; };
    D.fiches.sort((a, b) => rang(a) - rang(b));
    const volets = [...new Set(D.fiches.map(f => f.volet ? f.famille : '').filter(Boolean))];
    const etat = { e: null, v: null, n: null, t: '' };
    cadre.innerHTML = `<div class="ppc-filtres">
        ${volets.length ? `<div class="ppc-filtre-ligne ppc-volets"><span class="ppc-filtre-lib">Volet</span>${volets.map(v => `<button type="button" data-v="${esc(v)}" aria-pressed="false">${esc(v)}</button>`).join('')}</div>` : ''}
        <div class="ppc-filtre-ligne"><span class="ppc-filtre-lib">Cause</span>${D.expositions.map(e => `<button type="button" data-e="${e.code}" aria-pressed="false" style="--c:${e.couleur}">${icone(e.icone)}${esc(e.court)}</button>`).join('')}</div>
        <div class="ppc-filtres-bas">${D.fiches.some(f => f.nature) ? `<div class="ppc-filtre-ligne"><span class="ppc-filtre-lib">Nature</span>${Object.entries(NATURE).map(([k, v]) => `<button type="button" data-n="${k}" aria-pressed="false">${v}</button>`).join('')}</div>` : ''}
        <input type="search" placeholder="Rechercher un point fragile" aria-label="Rechercher une fiche"><span class="ppc-compteur" aria-live="polite"></span></div>
      </div><div class="ppc-grille"></div>`;
    const grille = cadre.querySelector('.ppc-grille'), compteur = cadre.querySelector('.ppc-compteur');
    const carte = (f, groupe) => `<a class="ppc-carte" href="${lien(f.lien)}">
        <span class="ppc-barre">${f.expo_p.map(c => `<i style="background:${D.EX[c] ? D.EX[c].couleur : '#999'}"></i>`).join('')}</span>
        <span class="ppc-carte-corps">${f.volet && !groupe ? `<span class="ppc-sur">${esc(f.famille)}</span>` : ''}
        <strong>${esc(f.composant)}</strong><span class="ppc-msg">${esc(f.message)}</span>
        <span class="ppc-carte-bas"><span>${f.expo_p.map(c => puce(D, c)).join('')}</span>${f.nature ? `<span class="ppc-nature ppc-nature-${f.nature}">${NATURE[f.nature] || f.nature}</span>` : ''}</span></span></a>`;
    const maj = () => {
      cadre.querySelectorAll('[data-e]').forEach(b => b.setAttribute('aria-pressed', b.dataset.e === etat.e));
      cadre.querySelectorAll('[data-v]').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === etat.v));
      cadre.querySelectorAll('[data-n]').forEach(b => b.setAttribute('aria-pressed', b.dataset.n === etat.n));
      const nz = x => String(x).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
      const t = nz(etat.t.trim());
      const fs = D.fiches.filter(f => (!etat.e || f.expo_p.includes(etat.e) || f.expo_s.includes(etat.e)) && (!etat.v || f.famille === etat.v)
        && (!etat.n || f.nature === etat.n) && (!t || nz([f.composant, f.message, f.nom, f.famille, f.test, f.remede].join(' ')).includes(t)));
      compteur.textContent = `${fs.length} fiche${fs.length > 1 ? 's' : ''} sur ${D.fiches.length}`;
      if (volets.length && !etat.v && !etat.e && !etat.n && !t) {
        grille.innerHTML = volets.map(v => `<h3 class="ppc-grille-titre">${esc(v)}</h3>` + D.fiches.filter(f => f.famille === v).map(f => carte(f, true)).join('')).join('');
      } else grille.innerHTML = fs.map(f => carte(f)).join('') || '<div class="ppc-vide-carte">Aucune fiche ne correspond : retirez un filtre.</div>';
    };
    const bascule = (cle, val) => { etat[cle] = etat[cle] === val ? null : val; maj(); };
    cadre.querySelectorAll('[data-e]').forEach(b => b.addEventListener('click', () => bascule('e', b.dataset.e)));
    cadre.querySelectorAll('[data-v]').forEach(b => b.addEventListener('click', () => bascule('v', b.dataset.v)));
    cadre.querySelectorAll('[data-n]').forEach(b => b.addEventListener('click', () => bascule('n', b.dataset.n)));
    cadre.querySelector('input').addEventListener('input', ev => { etat.t = ev.target.value; maj(); });
    maj();
  }

  const VUES = { 'ppc-graphe': graphe, 'ppc-diag': diagnostic, 'ppc-fiches': fiches };
  function lancer() {
    Object.entries(VUES).forEach(([cls, f]) => document.querySelectorAll('.' + cls + '[data-guide]').forEach(cadre => {
      charger(cadre.dataset.guide).then(D => f(cadre, D.EX ? D : index(D))).catch(() => { cadre.innerHTML = '<p class="ppc-doux">Vue interactive indisponible : les mêmes informations figurent dans les pages du guide.</p>'; });
    }));
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', lancer); else lancer();
})();

// Volets repliés : une ancre (#section) ouvre le volet visé et y descend (cartes « Dans cette page », liens internes).
(function () {
  function ouvrir() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (!id) return;
    var el = document.getElementById(id);
    if (!el) return;
    // Ancre posée juste avant un volet (repère seul dans son paragraphe) : on ouvre le volet qui suit
    if (el.tagName !== 'DETAILS' && el.classList.contains('ppc-ancre')) {
      var bloc = el.parentElement && el.parentElement.tagName === 'P' ? el.parentElement : el;
      var suivant = bloc.nextElementSibling;
      if (suivant && suivant.tagName === 'DETAILS') el = suivant;
    }
    // Ancre à l'intérieur d'un volet fermé : on ouvre le volet
    var parent = el.tagName === 'DETAILS' ? el : el.closest('details');
    if (parent) { parent.open = true; el.scrollIntoView({ block: 'start' }); }
  }
  window.addEventListener('hashchange', ouvrir);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ouvrir); else ouvrir();
})();
