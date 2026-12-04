/* Cartographie de l'écosystème de la PPC : réseau navigable, filtres de contexte, fiche par acteur.
   Lit donnees/ecosysteme.json, produit à chaque construction par le générateur depuis charte/ecosysteme.yaml.
   Sans dépendance. Association PPC, GT1. Code sous licence MIT. */
(() => {
  const SCRIPT = document.currentScript && document.currentScript.src || '';
  const BASE = SCRIPT ? SCRIPT.replace(/ppc-ecosysteme\.js.*$/, '') : '/';
  const NS = 'http://www.w3.org/2000/svg';
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const lienSite = p => BASE + String(p).replace(/^\//, '');
  const ROLES = { conception: 'Conception', fabrication: 'Fabrication', integration: 'Intégration', vente: 'Vente',
    reparation: 'Réparation', decision: 'Achat', pilotage: 'Pilotage et financement', formation: 'Formation' };
  const TRAIT = { 'apport-mutuel': { l: 2.6, d: '' }, alimente: { l: 1.6, d: '' }, partenaire: { l: 1.2, d: '' },
    intervient: { l: 1.4, d: '2 3' }, finance: { l: 1.8, d: '' }, outil: { l: 1.2, d: '' }, reference: { l: 1, d: '4 4' } };
  const W = 900, H = 600;

  function el(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }

  function disposer(noeuds, liens, familles) {
    const fams = Object.keys(familles);
    const ancre = {};
    fams.forEach((f, i) => {
      const a = -Math.PI / 2 + 2 * Math.PI * i / fams.length;
      ancre[f] = { x: W / 2 + Math.cos(a) * W * 0.33, y: H / 2 + Math.sin(a) * H * 0.36 };
    });
    ancre.ppc = { x: W / 2, y: H / 2 };
    noeuds.forEach((n, i) => {
      if (n.x == null) {
        const a = ancre[n.famille] || ancre.ppc;
        n.x = a.x + Math.cos(i * 2.4) * 40; n.y = a.y + Math.sin(i * 2.4) * 40;
      }
      n.vx = 0; n.vy = 0;
    });
    const par = Object.fromEntries(noeuds.map(n => [n.id, n]));
    const L = liens.map(l => [par[l.de], par[l.vers], l]).filter(x => x[0] && x[1]);
    for (let t = 0; t < 360; t++) {
      const k = 1 - t / 360;
      for (let i = 0; i < noeuds.length; i++) {
        const a = noeuds[i];
        for (let j = i + 1; j < noeuds.length; j++) {
          const b = noeuds[j];
          let dx = a.x - b.x, dy = a.y - b.y, d2 = dx * dx + dy * dy || 0.01;
          const f = 4200 / d2;
          const d = Math.sqrt(d2);
          dx /= d; dy /= d;
          a.vx += dx * f; a.vy += dy * f; b.vx -= dx * f; b.vy -= dy * f;
        }
      }
      L.forEach(([a, b, l]) => {
        const lg = l.type === 'outil' ? 80 : 140;
        const dx = b.x - a.x, dy = b.y - a.y, d = Math.sqrt(dx * dx + dy * dy) || 1;
        const f = (d - lg) * 0.02;
        a.vx += dx / d * f; a.vy += dy / d * f; b.vx -= dx / d * f; b.vy -= dy / d * f;
      });
      noeuds.forEach(n => {
        const a = ancre[n.famille] || ancre.ppc;
        n.vx += (a.x - n.x) * 0.02; n.vy += (a.y - n.y) * 0.02;
        if (n.fixe) { n.vx = 0; n.vy = 0; return; }
        n.x += Math.max(-12, Math.min(12, n.vx * k)); n.y += Math.max(-12, Math.min(12, n.vy * k));
        n.x = Math.max(30, Math.min(W - 30, n.x)); n.y = Math.max(30, Math.min(H - 30, n.y));
        n.vx *= 0.5; n.vy *= 0.5;
      });
    }
  }

  function monter(cadre, D) {
    const par = Object.fromEntries(D.noeuds.map(n => [n.id, n]));
    const degre = {};
    D.liens.forEach(l => { degre[l.de] = (degre[l.de] || 0) + 1; degre[l.vers] = (degre[l.vers] || 0) + 1; });
    const ppc = par.ppc; if (ppc) { ppc.x = W / 2; ppc.y = H / 2; ppc.fixe = true; }
    const etat = {
      familles: new Set(Object.keys(D.familles).filter(f => f !== 'source')),
      types: new Set(Object.keys(D.relations)), statuts: new Set(Object.keys(D.statuts)),
      role: '', echelle: '', texte: '', vue: 'reseau', choix: null
    };
    const puces = (nom, objet, libelle, couleur) => Object.entries(objet).map(([k, v]) =>
      `<button type="button" class="ppc-eco-puce" data-${nom}="${esc(k)}" ${couleur ? `style="--c:${esc(v.couleur)}"` : ''}><i aria-hidden="true"></i>${esc(libelle(v))}</button>`).join('');
    cadre.innerHTML = `
      <div class="ppc-eco-barre">
        <input type="search" class="ppc-eco-cherche" placeholder="Chercher un acteur, un outil" aria-label="Chercher un acteur ou un outil">
        <select class="ppc-eco-role" aria-label="Filtrer par rôle"><option value="">Tous les rôles</option>${Object.entries(ROLES).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select>
        <select class="ppc-eco-echelle" aria-label="Filtrer par échelle"><option value="">Toutes les échelles</option>${Object.entries(D.echelles).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select>
        <span class="ppc-eco-vues" role="group" aria-label="Vue">
          <button type="button" data-vue="reseau" aria-pressed="true">Réseau</button><button type="button" data-vue="liste" aria-pressed="false">Liste</button>
        </span>
      </div>
      <div class="ppc-eco-filtres">
        <div><span>Familles</span>${puces('famille', D.familles, v => v.libelle, true)}</div>
        <div><span>Liens</span>${Object.entries(D.relations).map(([k, v]) => `<button type="button" class="ppc-eco-puce ppc-eco-t-${esc(k)}" data-type="${esc(k)}"><i aria-hidden="true"></i>${esc(v.libelle)}</button>`).join('')}</div>
        <div><span>Statut</span>${Object.entries(D.statuts).map(([k, v]) => `<button type="button" class="ppc-eco-puce ppc-eco-s-${k}" data-statut="${k}"><i aria-hidden="true"></i>${esc(v)}</button>`).join('')}</div>
      </div>
      <div class="ppc-eco-corps">
        <div class="ppc-eco-scene"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Réseau des acteurs de l'écosystème de la PPC"></svg>
          <p class="ppc-eco-aide">Cliquez un acteur pour voir sa fiche et ses liens, sous la carte. Molette pour zoomer, glisser pour déplacer.</p></div>
        <div class="ppc-eco-liste" hidden></div>
        <aside class="ppc-eco-fiche" aria-live="polite"><p class="ppc-eco-vide">Choisissez un acteur dans la carte ou la liste.</p></aside>
      </div>`;
    const svg = cadre.querySelector('svg');
    const defs = el('defs', {}, svg);
    const m = el('marker', { id: 'ppc-eco-fleche', viewBox: '0 0 10 10', refX: '9', refY: '5', markerWidth: '6', markerHeight: '6', orient: 'auto-start-reverse' }, defs);
    el('path', { d: 'M0 0L10 5L0 10z', fill: 'currentColor' }, m);
    const monde = el('g', {}, svg);
    let vb = { x: 0, y: 0, w: W, h: H };
    const appliquerVb = () => svg.setAttribute('viewBox', `${vb.x} ${vb.y} ${vb.w} ${vb.h}`);

    const visibleNoeud = n => {
      if (!etat.familles.has(n.famille)) return false;
      if (etat.role && n.roles && !n.roles.includes(etat.role)) return false;
      if (etat.role && !n.roles && n.famille !== 'source') return false;
      if (etat.echelle && n.echelles && !n.echelles.includes(etat.echelle)) return false;
      if (etat.echelle && !n.echelles) return false;
      if (etat.texte) {
        const t = (n.nom + ' ' + (n.role || '')).toLowerCase();
        if (!t.includes(etat.texte)) return false;
      }
      return true;
    };
    const visibleLien = (l, vis) => vis.has(l.de) && vis.has(l.vers) && etat.types.has(l.type) && etat.statuts.has(l.statut);

    function dessiner() {
      const vis = new Set(D.noeuds.filter(visibleNoeud).map(n => n.id));
      if (par.ppc && etat.familles.has('ppc')) vis.add('ppc');
      const ns = D.noeuds.filter(n => vis.has(n.id));
      const ls = D.liens.filter(l => visibleLien(l, vis));
      disposer(ns, ls, D.familles);
      if (ns.length) {
        const xs = ns.map(n => n.x), ys = ns.map(n => n.y), m = 45;
        const x0 = Math.min(...xs) - m, x1 = Math.max(...xs) + m, y0 = Math.min(...ys) - m, y1 = Math.max(...ys) + m + 14;
        const w = Math.max(x1 - x0, 300), h = Math.max(y1 - y0, 200), r = W / H;
        vb = w / h > r ? { x: x0, y: (y0 + y1) / 2 - w / r / 2, w, h: w / r } : { x: (x0 + x1) / 2 - h * r / 2, y: y0, w: h * r, h };
        appliquerVb();
      }
      monde.innerHTML = '';
      const voisins = new Set();
      if (etat.choix) { voisins.add(etat.choix); ls.forEach(l => { if (l.de === etat.choix) voisins.add(l.vers); if (l.vers === etat.choix) voisins.add(l.de); }); }
      const gL = el('g', { class: 'ppc-eco-liens' }, monde);
      ls.forEach(l => {
        const a = par[l.de], b = par[l.vers], t = TRAIT[l.type] || TRAIT.reference;
        const actif = !etat.choix || (l.de === etat.choix || l.vers === etat.choix);
        const ligne = el('line', { x1: a.x, y1: a.y, x2: b.x, y2: b.y, 'stroke-width': t.l,
          class: `ppc-eco-l ppc-eco-l-${l.type}${l.statut === 'envisage' ? ' ppc-eco-envisage' : ''}${actif ? '' : ' ppc-eco-pale'}` }, gL);
        if (t.d) ligne.setAttribute('stroke-dasharray', t.d);
        if (l.type === 'alimente') {
          const dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1, r = rayon(b) + 3;
          ligne.setAttribute('x2', b.x - dx / d * r); ligne.setAttribute('y2', b.y - dy / d * r);
          ligne.setAttribute('marker-end', 'url(#ppc-eco-fleche)');
        }
        const ti = el('title', {}, ligne);
        ti.textContent = `${a.nom} : ${D.relations[l.type].libelle.toLowerCase()} avec ${b.nom} (${D.statuts[l.statut].toLowerCase()})`;
      });
      const gN = el('g', {}, monde);
      ns.forEach(n => {
        const actif = !etat.choix || voisins.has(n.id);
        const g = el('g', { class: `ppc-eco-n${actif ? '' : ' ppc-eco-pale'}${etat.choix === n.id ? ' ppc-eco-choisi' : ''}${n.auto ? ' ppc-eco-auto' : ''}`,
          transform: `translate(${n.x},${n.y})`, tabindex: '0', role: 'button', 'aria-label': n.nom }, gN);
        el('circle', { r: rayon(n), fill: (D.familles[n.famille] || {}).couleur || '#888' }, g);
        if (!n.auto || etat.choix === n.id || voisins.has(n.id)) {
          const tx = el('text', { y: rayon(n) + 14, 'text-anchor': 'middle' }, g);
          tx.textContent = n.nom.length > 30 ? n.nom.slice(0, 28) + '…' : n.nom;
        }
        g.addEventListener('click', () => choisir(n.id));
        g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); choisir(n.id); } });
        glisser(g, n);
      });
      listerEtFiche(ns, ls);
    }
    const rayon = n => n.id === 'ppc' ? 18 : n.auto ? 5 : 8 + 2.2 * Math.sqrt(degre[n.id] || 0);

    function glisser(g, n) {
      g.addEventListener('pointerdown', e => {
        e.stopPropagation();
        const pt = svg.createSVGPoint();
        const bouger = ev => {
          pt.x = ev.clientX; pt.y = ev.clientY;
          const p = pt.matrixTransform(svg.getScreenCTM().inverse());
          n.x = p.x; n.y = p.y; n.fixe = true;
          g.setAttribute('transform', `translate(${n.x},${n.y})`);
        };
        const fin = () => { window.removeEventListener('pointermove', bouger); window.removeEventListener('pointerup', fin); };
        window.addEventListener('pointermove', bouger); window.addEventListener('pointerup', fin);
      });
    }
    svg.addEventListener('wheel', e => {
      e.preventDefault();
      const f = e.deltaY > 0 ? 1.12 : 1 / 1.12;
      const r = svg.getBoundingClientRect();
      const px = vb.x + (e.clientX - r.left) / r.width * vb.w, py = vb.y + (e.clientY - r.top) / r.height * vb.h;
      vb = { x: px - (px - vb.x) * f, y: py - (py - vb.y) * f, w: vb.w * f, h: vb.h * f };
      appliquerVb();
    }, { passive: false });
    svg.addEventListener('pointerdown', e => {
      const x0 = e.clientX, y0 = e.clientY, v0 = { ...vb }, r = svg.getBoundingClientRect();
      const bouger = ev => { vb.x = v0.x - (ev.clientX - x0) / r.width * vb.w; vb.y = v0.y - (ev.clientY - y0) / r.height * vb.h; appliquerVb(); };
      const fin = () => { window.removeEventListener('pointermove', bouger); window.removeEventListener('pointerup', fin); };
      window.addEventListener('pointermove', bouger); window.addEventListener('pointerup', fin);
    });

    function fiche(n) {
      const ls = D.liens.filter(l => l.de === n.id || l.vers === n.id);
      const f = D.familles[n.famille] || {};
      const liste = (titre, xs) => xs && xs.length ? `<h4>${titre}</h4><ul>${xs.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : '';
      const pages = (titre, ps) => ps && ps.length ? `<h4>${titre}</h4><ul>${ps.slice(0, 12).map(p => `<li><a href="${esc(lienSite(p.url))}">${esc(p.titre)}</a></li>`).join('')}${ps.length > 12 ? `<li>et ${ps.length - 12} autres pages</li>` : ''}</ul>` : '';
      const liens = ls.length ? `<h4>Liens</h4><ul class="ppc-eco-rel">${ls.map(l => {
        const autre = par[l.de === n.id ? l.vers : l.de];
        const sens = l.type === 'alimente' ? (l.de === n.id ? 'alimente' : 'est alimenté par') : D.relations[l.type].libelle.toLowerCase();
        const det = [l.ppc_apporte && `<span><b>La PPC apporte :</b> ${esc(l.ppc_apporte)}</span>`,
          l.ppc_recoit && `<span><b>La PPC reçoit :</b> ${esc(l.ppc_recoit)}</span>`, l.note && `<span>${esc(l.note)}</span>`].filter(Boolean).join('');
        return `<li><button type="button" class="ppc-eco-aller" data-id="${esc(autre.id)}">${esc(autre.nom)}</button> <small>${esc(sens)}, ${esc(D.statuts[l.statut].toLowerCase())}</small>${det ? `<div>${det}</div>` : ''}</li>`;
      }).join('')}</ul>` : '';
      return `<p class="ppc-eco-fam" style="--c:${esc(f.couleur)}"><i></i>${esc(f.libelle)}</p>
        <h3>${n.url ? `<a href="${esc(n.url)}" rel="noopener">${esc(n.nom)}</a>` : esc(n.nom)}</h3>
        <p>${esc(n.role)}</p>
        ${n.roles ? `<p class="ppc-eco-meta">Rôles : ${n.roles.map(r => esc(ROLES[r] || r)).join(', ')}</p>` : ''}
        ${n.echelles ? `<p class="ppc-eco-meta">Échelles : ${n.echelles.map(e => esc(D.echelles[e] || e)).join(', ')}</p>` : ''}
        ${liste('Apporte', n.apporte)}${liste('Cherche', n.cherche)}${liens}
        ${pages('Pages du site', n.pages)}${pages('Cité dans le site', n.citee_par)}`;
    }

    function listerEtFiche(ns, ls) {
      const liste = cadre.querySelector('.ppc-eco-liste');
      const ordre = Object.keys(D.familles);
      liste.innerHTML = ordre.map(f => {
        const xs = ns.filter(n => n.famille === f);
        if (!xs.length) return '';
        return `<h4 style="--c:${esc(D.familles[f].couleur)}"><i></i>${esc(D.familles[f].libelle)} (${xs.length})</h4><ul>${xs.map(n =>
          `<li><button type="button" class="ppc-eco-aller" data-id="${esc(n.id)}" aria-pressed="${etat.choix === n.id}">${esc(n.nom)}</button><span>${esc(n.role)}</span></li>`).join('')}</ul>`;
      }).join('') || '<p>Aucun acteur ne correspond à ces filtres.</p>';
      const zone = cadre.querySelector('.ppc-eco-fiche');
      const n = etat.choix && par[etat.choix];
      zone.innerHTML = n ? fiche(n) : `<p class="ppc-eco-vide">${ns.length} acteurs et ${ls.length} liens affichés. Choisissez un acteur dans la carte ou la liste.</p>`;
      cadre.querySelectorAll('.ppc-eco-aller').forEach(b => b.addEventListener('click', () => choisir(b.dataset.id)));
    }

    function choisir(id) {
      const n = par[id];
      if (!n) return;
      if (!etat.familles.has(n.famille)) { etat.familles.add(n.famille); majBoutons(); }
      etat.choix = etat.choix === id ? null : id;
      try { history.replaceState(null, '', etat.choix ? '#acteur=' + etat.choix : location.pathname + location.search); } catch (e) { /* aperçu */ }
      dessiner();
      const zone = cadre.querySelector('.ppc-eco-fiche');
      if (etat.choix && etat.vue === 'reseau' && zone.getBoundingClientRect().top > window.innerHeight - 80) zone.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function majBoutons() {
      cadre.querySelectorAll('[data-famille]').forEach(b => b.setAttribute('aria-pressed', etat.familles.has(b.dataset.famille)));
      cadre.querySelectorAll('[data-type]').forEach(b => b.setAttribute('aria-pressed', etat.types.has(b.dataset.type)));
      cadre.querySelectorAll('[data-statut]').forEach(b => b.setAttribute('aria-pressed', etat.statuts.has(b.dataset.statut)));
      cadre.querySelectorAll('[data-vue]').forEach(b => b.setAttribute('aria-pressed', b.dataset.vue === etat.vue));
      cadre.querySelector('.ppc-eco-scene').hidden = etat.vue !== 'reseau';
      cadre.querySelector('.ppc-eco-liste').hidden = etat.vue !== 'liste';
    }
    const basculer = (ens, k) => { ens.has(k) ? ens.delete(k) : ens.add(k); majBoutons(); dessiner(); };
    cadre.querySelectorAll('[data-famille]').forEach(b => b.addEventListener('click', () => basculer(etat.familles, b.dataset.famille)));
    cadre.querySelectorAll('[data-type]').forEach(b => b.addEventListener('click', () => basculer(etat.types, b.dataset.type)));
    cadre.querySelectorAll('[data-statut]').forEach(b => b.addEventListener('click', () => basculer(etat.statuts, b.dataset.statut)));
    cadre.querySelectorAll('[data-vue]').forEach(b => b.addEventListener('click', () => { etat.vue = b.dataset.vue; majBoutons(); }));
    cadre.querySelector('.ppc-eco-role').addEventListener('change', e => { etat.role = e.target.value; dessiner(); });
    cadre.querySelector('.ppc-eco-echelle').addEventListener('change', e => { etat.echelle = e.target.value; dessiner(); });
    let minuterie;
    cadre.querySelector('.ppc-eco-cherche').addEventListener('input', e => {
      clearTimeout(minuterie);
      minuterie = setTimeout(() => { etat.texte = e.target.value.trim().toLowerCase(); dessiner(); }, 200);
    });
    const m0 = /acteur=([a-z0-9-]+)/.exec(location.hash);
    if (m0 && par[m0[1]]) { etat.choix = m0[1]; if (!etat.familles.has(par[m0[1]].famille)) etat.familles.add(par[m0[1]].famille); }
    majBoutons();
    dessiner();
  }

  function demarrer() {
    document.querySelectorAll('.ppc-eco[data-source]').forEach(cadre => {
      fetch(lienSite(cadre.dataset.source)).then(r => r.json()).then(D => monter(cadre, D))
        .catch(() => { cadre.innerHTML = '<p>La carte n\'a pas pu être chargée. Le tableau ci-dessous reprend les mêmes informations.</p>'; });
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', demarrer); else demarrer();
})();
