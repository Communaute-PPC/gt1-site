/* Poster des rôles, processus et interactions de la PPC : sélection d'un rôle, d'un moment, d'une case ou d'une flèche,
   mise en avant sur le poster et panneau « ce que vous recevez, ce que vous transmettez ».
   Lit donnees/processus.json, produit à chaque construction depuis charte/processus.yaml.
   Sans dépendance. Association PPC, GT1. Code sous licence MIT. */
(() => {
  const SCRIPT = document.currentScript && document.currentScript.src || '';
  const BASE = SCRIPT ? SCRIPT.replace(/ppc-processus\.js.*$/, '') : '/';
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const lien = p => BASE + String(p).replace(/^\//, '');
  const liste = v => Array.isArray(v) ? v : (v ? [v] : []);

  function demarrer(boite) {
    const svg = boite.querySelector('svg');
    const panneau = document.querySelector('.pp-panneau');
    if (!svg || !panneau) return;
    fetch(BASE + boite.dataset.source).then(r => r.json()).then(d => brancher(d, svg, panneau)).catch(() => {});
  }

  function brancher(d, svg, panneau) {
    const R = r => d.roles[r] ? d.roles[r].libelle : r;
    const M = m => d.moments[m] ? m + ' ' + d.moments[m].titre : m;
    const outils = ids => liste(ids).filter(t => d.outils[t]).map(t =>
      `<a class="pp-puce" href="${esc(lien(d.outils[t].page))}">${esc(d.outils[t].nom)}</a>`).join(' ');
    const pages = ps => liste(ps).map(p => `<a href="${esc(lien(p))}">${esc(p.replace(/^\/|\/$/g, '').split('/').pop().replace(/-/g, ' '))}</a>`).join(', ');
    const inter = i => `<li><span class="pp-num" style="background:${esc(d.roles[i.de].couleur)}">${i.n}</span>
      <strong>${esc(R(i.de))}</strong> vers <strong>${esc(R(i.vers))}</strong> (${esc(M(i.moment))}) : ${esc(i.objet)}
      ${i.jalon ? `<span class="pp-j">${esc(i.jalon)}</span>` : ''} ${outils(i.outils)}</li>`;
    const bloc = (titre, items) => items.length ? `<h3>${titre}</h3><ul class="pp-liste">${items.map(inter).join('')}</ul>` : '';
    const jalon = js => js.filter(j => d.jalons[j]).map(j => `<div class="pp-jalon-q"><strong>${esc(j)} ${esc(d.jalons[j].titre)}</strong> : ${esc(d.jalons[j].question)}${
      liste(d.jalons[j].preuves).length ? `<br><span class="pp-doux">Preuves attendues : ${esc(liste(d.jalons[j].preuves).join(' ; '))}</span>` : ''}</div>`).join('');
    const question = (r, m, objet) => `<div class="pp-connecteur"><strong>Question type pour le connecteur</strong>
      <q>Je suis ${esc(R(r).replace(/^Je /, '').replace(/^J'/, ''))} au moment ${esc(M(m))}. ${objet ? esc(objet) + ' : que dois-je préparer et quelles preuves ou fiches validées existent ?' : 'Que dois-je recevoir, que dois-je transmettre et quelles fiches validées m’aident ?'}</q>
      <span class="pp-doux">Site en version bêta : la question sert à construire et tester l'échange.</span></div>`;

    function marquer(filtre) {
      svg.classList.toggle('pp-actif', !!filtre);
      svg.querySelectorAll('.pp-cell, .pp-inter, .pp-role, .pp-moment').forEach(g => {
        g.classList.toggle('pp-on', !!filtre && filtre(g));
      });
    }

    function role(r) {
      marquer(g => g.dataset.role === r || g.dataset.de === r || g.dataset.vers === r);
      const recu = d.interactions.filter(i => i.vers === r), donne = d.interactions.filter(i => i.de === r);
      const acts = Object.entries(d.activites[r] || {}).map(([m, a]) => `<li><strong>${esc(M(m))}</strong> : ${esc(a.texte)} ${outils(a.outils)}</li>`).join('');
      panneau.innerHTML = `<h2>${esc(R(r))}</h2><p class="pp-doux">${esc(d.roles[r].detail || '')}</p>
        ${acts ? `<h3>Ce que vous faites</h3><ul class="pp-liste">${acts}</ul>` : ''}
        ${d.transversal[r] ? `<p>${esc(d.transversal[r].texte)} ${pages(d.transversal[r].pages)}</p>` : ''}
        ${bloc('Ce que vous recevez', recu)}${bloc('Ce que vous transmettez', donne)}`;
    }

    function moment(m) {
      marquer(g => g.dataset.moment === m || g.dataset.moment === '*');
      const ii = d.interactions.filter(i => i.moment === m);
      const acts = Object.entries(d.activites).filter(([, v]) => v[m]).map(([r, v]) => `<li><strong>${esc(R(r))}</strong> : ${esc(v[m].texte)} ${outils(v[m].outils)}</li>`).join('');
      panneau.innerHTML = `<h2>${esc(M(m))}</h2><p class="pp-doux">${esc(d.moments[m].detail || '')}</p>${jalon(d.moments[m].jalons)}
        <h3>Qui fait quoi</h3><ul class="pp-liste">${acts}</ul>${bloc('Ce qui circule entre les rôles', ii)}`;
    }

    function cellule(r, m) {
      if (m === '*') return role(r);
      marquer(g => (g.dataset.role === r && g.dataset.moment === m) ||
        (g.classList.contains('pp-inter') && g.dataset.moment === m && (g.dataset.de === r || g.dataset.vers === r)));
      const a = (d.activites[r] || {})[m] || {};
      const recu = d.interactions.filter(i => i.moment === m && i.vers === r), donne = d.interactions.filter(i => i.moment === m && i.de === r);
      const js = Array.from(new Set(recu.concat(donne).map(i => i.jalon).filter(Boolean).concat(d.moments[m].jalons)));
      panneau.innerHTML = `<h2>${esc(R(r))} · ${esc(M(m))}</h2><p>${esc(a.texte || '')} ${outils(a.outils)}</p>
        ${a.pages ? `<p class="pp-doux">Pour aller plus loin : ${pages(a.pages)}</p>` : ''}
        ${bloc('Ce que vous recevez', recu)}${bloc('Ce que vous transmettez', donne)}${jalon(js)}
        ${question(r, m, (donne[0] || recu[0] || {}).objet)}`;
    }

    function fleche(n) {
      const i = d.interactions.find(x => String(x.n) === String(n));
      if (!i) return;
      marquer(g => (g.classList.contains('pp-inter') && g.dataset.i === String(n)) ||
        (g.classList.contains('pp-cell') && g.dataset.moment === i.moment && (g.dataset.role === i.de || g.dataset.role === i.vers)));
      panneau.innerHTML = `<h2>Interaction ${i.n} · ${esc(M(i.moment))}</h2><ul class="pp-liste">${inter(i)}</ul>
        ${i.pages ? `<p class="pp-doux">Pour aller plus loin : ${pages(i.pages)}</p>` : ''}${jalon(liste(i.jalon))}${question(i.vers, i.moment, i.objet)}`;
    }

    function choisir(g) {
      if (g.classList.contains('pp-inter')) fleche(g.dataset.i);
      else if (g.classList.contains('pp-cell')) cellule(g.dataset.role, g.dataset.moment);
      else if (g.classList.contains('pp-role')) role(g.dataset.role);
      else if (g.classList.contains('pp-moment')) moment(g.dataset.moment);
    }

    const cible = e => e.target.closest && e.target.closest('.pp-inter, .pp-cell, .pp-role, .pp-moment');
    svg.addEventListener('click', e => { const g = cible(e); if (g) choisir(g); else { marquer(null); } });
    svg.addEventListener('keydown', e => { if (e.key !== 'Enter' && e.key !== ' ') return; const g = cible(e); if (g) { e.preventDefault(); choisir(g); } });
  }

  const go = () => document.querySelectorAll('.pp-poster[data-source]').forEach(demarrer);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
