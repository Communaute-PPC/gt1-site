/* Feuille de route de la valeur de la PPC : sélection d'un processus ou d'un inducteur de valeur,
   mise en avant sur le poster, liens vers les processus avec lesquels il échange, panneau de détail.
   Lit donnees/feuille-de-route.json, produit à chaque construction depuis charte/feuille-de-route-valeur.yaml.
   Sans dépendance. Association PPC, GT1. Code sous licence MIT. */
(() => {
  const SCRIPT = document.currentScript && document.currentScript.src || '';
  const BASE = SCRIPT ? SCRIPT.replace(/ppc-feuille-route\.js.*$/, '') : '/';
  const NS = 'http://www.w3.org/2000/svg';
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const lien = p => BASE + String(p).replace(/^\//, '');

  function demarrer(boite) {
    const svg = boite.querySelector('svg');
    const panneau = document.querySelector('.fr-panneau');
    if (!svg || !panneau) return;
    const bascule = document.createElement('button');
    bascule.type = 'button';
    bascule.className = 'fr-bascule';
    const maj = () => { bascule.textContent = boite.classList.contains('fr-ajuste') ? 'Afficher en taille réelle' : "Ajuster à la largeur de l'écran"; };
    bascule.addEventListener('click', () => { boite.classList.toggle('fr-ajuste'); maj(); });
    maj();
    boite.parentNode.insertBefore(bascule, boite);
    // Plein écran : un cadre regroupe les barres, le poster et le panneau ; API Fullscreen si elle existe, sinon cadre fixe.
    const cadre = document.createElement('div');
    cadre.className = 'fr-cadre';
    bascule.parentNode.insertBefore(cadre, bascule);
    const plein = document.createElement('button');
    plein.type = 'button';
    plein.className = 'fr-bascule fr-plein-btn';
    const estPlein = () => cadre.classList.contains('fr-plein');
    const majPlein = () => { plein.textContent = estPlein() ? 'Quitter le plein écran' : 'Ouvrir en plein écran'; };
    const sortir = () => { cadre.classList.remove('fr-plein'); document.documentElement.classList.remove('fr-sans-defile'); majPlein(); };
    plein.addEventListener('click', () => {
      if (estPlein()) { if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); sortir(); return; }
      cadre.classList.add('fr-plein'); document.documentElement.classList.add('fr-sans-defile'); majPlein();
      if (cadre.requestFullscreen) cadre.requestFullscreen().catch(() => {});
    });
    document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement && estPlein()) sortir(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && estPlein()) sortir(); });
    majPlein();
    const outils = document.createElement('div');
    outils.className = 'fr-outils';
    const boutons = document.createElement('div');
    boutons.className = 'fr-boutons';
    boutons.append(plein, bascule);
    outils.append(boutons);
    cadre.append(outils, boite, panneau);
    fetch(BASE + boite.dataset.source).then(r => r.json()).then(d => brancher(d, svg, panneau, boite)).catch(() => {});
  }

  function brancher(d, svg, panneau, boite) {
    const calque = svg.querySelector('.fr-liens');
    const P = id => d.processus[id];
    const nomP = id => `${id} ${P(id) ? P(id).nom : ''}`;
    const puceP = id => `<button type="button" class="fr-puce" data-p="${esc(id)}" style="border-color:${esc(d.domaines[P(id).domaine].couleur)}">${esc(nomP(id))}</button>`;
    const puceI = id => `<button type="button" class="fr-puce fr-puce-i" data-i="${esc(id)}" style="border-color:${esc(d.objectifs[d.inducteurs[id].objectif].couleur)}">${esc(d.inducteurs[id].libelle)}</button>`;
    const barre = id => svg.querySelector(`.fr-proc[data-p="${id}"] .fr-barre`);
    const ORDRE = Object.keys(d.moments);
    const rang = m => ORDRE.indexOf(m);
    // Un processus agit au moment m si m est dans sa barre ; un échange vaut à m si ses deux processus y agissent,
    // ou si la charte précise les moments de l'échange (champ moments de fournit).
    const agit = (id, m) => { const p = P(id); return !!p && rang(p.de) <= rang(m) && rang(m) <= rang(p.a); };
    const echangeA = (de, vers, moments, m) => moments && moments.length ? moments.includes(m) : agit(de, m) && agit(vers, m);
    const etat = { moment: '', profil: '' };
    function colonne(m) {
      const r = svg.querySelector(`.fr-moment[data-moment="${m}"] rect`);
      return r ? { x: +r.getAttribute('x'), w: +r.getAttribute('width') } : null;
    }

    function vider() {
      svg.classList.remove('fr-actif');
      svg.querySelectorAll('.fr-on, .fr-lie, .fr-col-on').forEach(e => e.classList.remove('fr-on', 'fr-lie', 'fr-col-on'));
      while (calque.firstChild) calque.removeChild(calque.firstChild);
      if (etat.moment) surligner(etat.moment);
    }
    function surligner(m) {
      const col = colonne(m);
      if (!col) return;
      const r = document.createElementNS(NS, 'rect');
      const h = +(svg.getAttribute('viewBox') || '0 0 0 0').split(/\s+/)[3] || 0;
      r.setAttribute('x', col.x); r.setAttribute('y', 0); r.setAttribute('width', col.w + 2); r.setAttribute('height', h);
      r.setAttribute('class', 'fr-col-moment');
      calque.appendChild(r);
    }

    function relier(de, vers, sortant) {
      const a = barre(de), b = barre(vers);
      if (!a || !b) return;
      const ya = +a.dataset.y, yb = +b.dataset.y;
      let xa = +a.dataset.x + Math.min(+a.dataset.w, 60) / 2, xb = +b.dataset.x + Math.min(+b.dataset.w, 60) / 2;
      let xc = Math.min(xa, xb) - 40 - Math.abs(ya - yb) * 0.08;
      const col = etat.moment && colonne(etat.moment);
      if (col) { xa = xb = col.x + col.w / 2; xc = xa + 18 + Math.abs(ya - yb) * 0.06; }
      const path = document.createElementNS(NS, 'path');
      path.setAttribute('d', `M${xa} ${ya} C${xc} ${ya} ${xc} ${yb} ${xb} ${yb}`);
      path.setAttribute('class', sortant ? 'fr-lien fr-sortant' : 'fr-lien fr-entrant');
      calque.appendChild(path);
      const pt = document.createElementNS(NS, 'circle');
      pt.setAttribute('cx', sortant ? xb : xa); pt.setAttribute('cy', sortant ? yb : ya); pt.setAttribute('r', 3.5);
      pt.setAttribute('class', sortant ? 'fr-bout fr-sortant' : 'fr-bout fr-entrant');
      calque.appendChild(pt);
    }

    function processus(id) {
      const p = P(id);
      if (!p) return;
      vider();
      svg.classList.add('fr-actif');
      const g = svg.querySelector(`.fr-proc[data-p="${id}"]`);
      if (g) g.classList.add('fr-on');
      p.inducteurs.forEach(i => { const c = svg.querySelector(`.fr-ind[data-i="${i}"]`); if (c) c.classList.add('fr-col-on'); });
      const m = etat.moment;
      const fournit = m ? p.fournit.filter(e => echangeA(id, e.vers, e.moments, m)) : p.fournit;
      const recoit = m ? p.recoit.filter(e => echangeA(e.de, id, e.moments, m)) : p.recoit;
      fournit.forEach(e => { const x = svg.querySelector(`.fr-proc[data-p="${e.vers}"]`); if (x) x.classList.add('fr-lie'); relier(id, e.vers, true); });
      recoit.forEach(e => { const x = svg.querySelector(`.fr-proc[data-p="${e.de}"]`); if (x) x.classList.add('fr-lie'); relier(e.de, id, false); });
      const dom = d.domaines[p.domaine];
      const refs = (p.references || []).map(r => d.references[r]).filter(Boolean)
        .map(r => r.url ? `<a href="${esc(r.url)}">${esc(r.nom)}</a>` : esc(r.nom)).join(' ; ');
      const pages = (p.pages || []).map(x => `<a href="${esc(lien(x))}">${esc(x.replace(/^\/|\/$/g, ''))}</a>`).join(', ');
      const mom = p.de === p.a ? `${p.de} ${d.moments[p.de]}` : `${p.de} ${d.moments[p.de]} à ${p.a} ${d.moments[p.a]}`;
      panneau.innerHTML = `<p class="fr-tag" style="background:${esc(dom.couleur)}">${esc(dom.libelle)}</p>
        <h2>${esc(id)} ${esc(p.nom)}</h2>
        <p class="fr-doux">${esc(mom)}${p.ptc ? ` · équivalent dans le poster de référence : ${esc(p.ptc)}` : ' · processus ajouté par la PPC'}</p>
        <p>${esc(p.finalite)}</p>
        <h3>Pratiques clés</h3><ul>${p.pratiques.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
        <h3>Inducteurs de valeur servis</h3><p>${p.inducteurs.map(puceI).join(' ')}</p>
        <ul class="fr-doux">${p.inducteurs.map(k => { const i = d.inducteurs[k], c = (d.dictionnaire || {})[i.indicateur]; return c ? `<li>${c.sens === 'hausse' ? '\u2191' : '\u2193'} ${esc(c.libelle)} (${esc(c.unite)})</li>` : ''; }).join('')}</ul>
        ${m ? `<p class="fr-doux">Échanges filtrés sur ${esc(m)} ${esc(d.moments[m])}${agit(id, m) ? '' : ' : ce processus n\'agit pas à ce moment'}.</p>` : ''}
        ${fournit.length ? `<h3>Ce qu'il fournit</h3><ul>${fournit.map(e => `<li><span class="fr-fl fr-sortant">vers</span> ${puceP(e.vers)} ${esc(e.objet)}</li>`).join('')}</ul>` : ''}
        ${recoit.length ? `<h3>Ce qu'il reçoit</h3><ul>${recoit.map(e => `<li><span class="fr-fl fr-entrant">de</span> ${puceP(e.de)} ${esc(e.objet)}</li>`).join('')}</ul>` : ''}
        ${(p.indicateurs_dv || []).length ? `<h3>Indicateurs du dictionnaire qu'il alimente</h3><ul>${p.indicateurs_dv.map(k => `<li><strong>${esc(k)} ${esc(d.dictionnaire[k].libelle)}</strong> <span class="fr-doux">(${esc(d.dictionnaire[k].jalons.join(', '))})</span></li>`).join('')}</ul>` : ''}
        ${refs ? `<h3>Références</h3><p class="fr-doux">${refs}</p>` : ''}
        <p class="fr-action">${p.fiche ? `<a class="fr-bouton" href="${esc(lien(p.fiche))}">Ouvrir la fiche complète du processus</a>` : `<a class="fr-bouton" href="${esc(lien(p.attente))}">Ouvrir la fiche du processus</a> <span class="fr-doux">(fiche d'attente, à compléter avec la grille en neuf éléments)</span>`}
        ${pages ? ` <span class="fr-doux">Pages du site : ${pages}</span>` : ''}</p>`;
    }

    function inducteur(id) {
      const i = d.inducteurs[id];
      if (!i) return;
      vider();
      svg.classList.add('fr-actif');
      const c = svg.querySelector(`.fr-ind[data-i="${id}"]`);
      if (c) c.classList.add('fr-col-on');
      const ps = Object.keys(d.processus).filter(k => P(k).inducteurs.includes(id));
      ps.forEach(k => { const g = svg.querySelector(`.fr-proc[data-p="${k}"]`); if (g) g.classList.add('fr-on'); });
      const ob = d.objectifs[i.objectif];
      const dv = Object.values(d.dictionnaire || {}).filter(x => x.inducteur === id);
      const cle = (d.dictionnaire || {})[i.indicateur];
      const ex = ((d.exemple || {}).valeurs || {})[id], ev = ((d.evaluation || {}).inducteurs || {})[id];
      const fl = x => x === 'hausse' ? '\u2191' : '\u2193';
      const axes = (i.axes || []).map(a => (d.axes || {})[a] || a).join(', ');
      const nb = x => Number(x).toLocaleString('fr-FR');
      const mesure = cle ? `<div class="fr-cle"><h3>Ce que vaut cet inducteur</h3>
        <p><strong>${esc(cle.id)} ${esc(cle.libelle)}</strong> <span class="fr-sens">${fl(cle.sens)} ${cle.sens === 'hausse' ? 'à faire monter' : 'à faire baisser'}</span></p>
        <p class="fr-doux"><b>Unité :</b> ${esc(cle.unite)}<br><b>Formule :</b> ${esc(cle.formule)}<br><b>Preuve attendue :</b> ${esc((d.preuves || {})[cle.preuve] || cle.preuve)}<br>
        <b>Axes de la valeur :</b> ${esc(axes)} ; objectif « ${esc(ob.libelle)} »<br><b>À chiffrer :</b> en prévu à ${esc(cle.jalons[0])}, en réalisé à ${esc(cle.jalons.slice(1).join(', ') || cle.jalons[0])}</p>
        ${ex && ev ? `<p class="fr-ex"><b>Exemple fictif</b> (${esc(d.exemple.titre)}) : ${nb(ex.avant)} puis ${nb(ex.apres)} ${esc(ex.unite)} pour un ${esc(i.limite)} de ${nb(ex.seuil)}, <b>${esc(ev.etat)}</b>, ${ev.apres === 'dedans' ? 'dans les seuils' : 'hors des seuils'}${ex.note ? ' : ' + esc(ex.note) : ''}. <a href="${esc(lien('/demarche/valeur-partagee/'))}">Voir le donut de la valeur</a></p>` : ''}</div>` : '';
      panneau.innerHTML = `<p class="fr-tag" style="background:${esc(ob.couleur)}">${esc(ob.libelle)}</p>
        <h2>${esc(i.libelle)}</h2><p class="fr-doux">Famille : ${esc(d.familles[i.famille])}</p>${mesure}
        <h3>Constats actuels</h3><ul>${i.constats.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
        <h3>Mesures</h3><ul>${i.mesures.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
        <h3>Processus qui le servent</h3><p>${ps.map(puceP).join(' ')}</p>
        ${dv.length ? `<h3>Coûts cachés et indicateurs</h3>${dv.map(x => `<div class="fr-dv"><strong>${esc(x.id)} ${esc(x.libelle)}</strong>
          <p>${esc(x.cache)}</p>
          <p class="fr-doux"><b>Aujourd'hui dans les comptes :</b> ${esc(x.ecriture)}<br><b>Formule :</b> ${esc(x.formule)}<br>
          <b>À chiffrer aux jalons :</b> ${esc(x.jalons.join(', '))}${x.esrs.length ? `<br><b>Donnée de durabilité :</b> ${esc(x.esrs.join(' ; '))}` : ''}
          <br><b>Capital :</b> ${esc(x.capitaux.map(c => d.capitaux[c]).join(', '))}${x.impact ? `<br><b>Indicateur d'impact :</b> ${esc(x.impact)}` : ''}</p></div>`).join('')}
          <p><a href="${esc(lien('/demarche/dictionnaire-valeur/'))}">Le dictionnaire complet</a></p>` : ''}`;
    }

    // Filtre par profil : met en avant les processus où le profil agit le plus (charte, rubrique profils).
    function profil(r) {
      etat.profil = (d.profils || {})[r] ? r : '';
      barreP.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.r === r)));
      if (etat.moment) { vue(); return; }
      const lst = (d.profils || {})[r];
      if (!lst) { vider(); return; }
      vider();
      svg.classList.add('fr-actif');
      lst.forEach(k => { const g = svg.querySelector(`.fr-proc[data-p="${k}"]`); if (g) g.classList.add('fr-on'); });
      const inds = [...new Set(lst.flatMap(k => P(k) ? P(k).inducteurs : []))];
      inds.forEach(i => { const c = svg.querySelector(`.fr-ind[data-i="${i}"]`); if (c) c.classList.add('fr-col-on'); });
      panneau.innerHTML = `<p class="fr-tag" style="background:#1f3a5f">Profil</p><h2>${esc(d.noms_profils[r] || r)}</h2>
        <p>Les processus où ce profil agit le plus. Cliquer un processus pour voir ce qu'il fournit, ce qu'il reçoit et la valeur qu'il sert.</p>
        <h3>Vos processus</h3><p>${lst.filter(P).map(puceP).join(' ')}</p>
        <h3>Inducteurs de valeur concernés</h3><p>${inds.map(puceI).join(' ')}</p>
        <p class="fr-action"><a class="fr-bouton" href="${esc(lien('/parcours/' + r + '/'))}">Revenir au parcours de ce profil</a></p>`;
    }
    // Vue par moment du cycle de vie : processus qui agissent à ce moment, échanges entre eux, filtrés par profil si choisi.
    function vue() {
      const m = etat.moment;
      barreM.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.m === m)));
      if (!m) { if (etat.profil) profil(etat.profil); else { vider(); panneau.innerHTML = '<p>Choisissez un processus ou un inducteur de valeur sur le poster.</p>'; } return; }
      vider();
      svg.classList.add('fr-actif');
      const lst = etat.profil ? new Set((d.profils[etat.profil] || [])) : null;
      const actifs = Object.keys(d.processus).filter(k => agit(k, m));
      const vus = actifs.filter(k => !lst || lst.has(k));
      const ech = [];
      actifs.forEach(k => P(k).fournit.forEach(e => {
        if (!echangeA(k, e.vers, e.moments, m)) return;
        if (lst && !lst.has(k) && !lst.has(e.vers)) return;
        ech.push({ de: k, vers: e.vers, objet: e.objet });
      }));
      vus.forEach(k => { const g = svg.querySelector(`.fr-proc[data-p="${k}"]`); if (g) g.classList.add('fr-on'); });
      ech.forEach(e => [e.de, e.vers].forEach(k => { const g = svg.querySelector(`.fr-proc[data-p="${k}"]`); if (g && !g.classList.contains('fr-on')) g.classList.add('fr-lie'); }));
      ech.forEach(e => relier(e.de, e.vers, true));
      const inds = [...new Set(vus.flatMap(k => P(k).inducteurs))];
      inds.forEach(i => { const c = svg.querySelector(`.fr-ind[data-i="${i}"]`); if (c) c.classList.add('fr-col-on'); });
      const qui = etat.profil ? ` pour le profil « ${esc(d.noms_profils[etat.profil] || etat.profil)} »` : '';
      panneau.innerHTML = `<p class="fr-tag" style="background:#1a8c8c">Moment du cycle de vie</p><h2>${esc(m)} ${esc(d.moments[m])}</h2>
        <p>Les processus qui agissent à ce moment${qui}, et les échanges entre eux. Un échange est retenu quand les deux processus agissent à ce moment, ou quand la carte précise qu'il a lieu à ce moment. Cliquer un processus pour ne voir que ses échanges à ce moment.</p>
        <h3>Processus actifs (${vus.length})</h3><p>${vus.map(puceP).join(' ') || '<span class="fr-doux">Aucun.</span>'}</p>
        <h3>Échanges à ce moment (${ech.length})</h3>${ech.length ? `<ul>${ech.map(e => `<li>${puceP(e.de)} <span class="fr-fl fr-sortant">vers</span> ${puceP(e.vers)} ${esc(e.objet)}</li>`).join('')}</ul>` : '<p class="fr-doux">Aucun échange décrit.</p>'}
        <h3>Inducteurs de valeur concernés</h3><p>${inds.map(puceI).join(' ')}</p>`;
    }
    const barreM = document.createElement('div');
    barreM.className = 'fr-profils fr-moments';
    barreM.innerHTML = '<span>Cycle de vie :</span>' + ORDRE.map(m =>
      `<button type="button" data-m="${esc(m)}" aria-pressed="false" title="${esc(d.moments[m])}">${esc(m)} ${esc(d.moments[m])}</button>`).join('')
      + '<button type="button" data-m="" aria-pressed="true">Tout le cycle</button>';
    barreM.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; etat.moment = b.dataset.m; vue(); });
    svg.addEventListener('click', e => {
      const g = e.target.closest && e.target.closest('.fr-moment');
      if (g) { e.stopImmediatePropagation(); etat.moment = etat.moment === g.dataset.moment ? '' : g.dataset.moment; vue(); }
    }, true);
    const barreP = document.createElement('div');
    barreP.className = 'fr-profils';
    barreP.innerHTML = '<span>Voir pour :</span>' + Object.keys(d.profils || {}).map(r =>
      `<button type="button" data-r="${esc(r)}" aria-pressed="false">${esc(d.noms_profils[r] || r)}</button>`).join('')
      + '<button type="button" data-r="" aria-pressed="false">Tous</button>';
    barreP.addEventListener('click', e => { const b = e.target.closest('button'); if (b) profil(b.dataset.r); });
    const outils = boite.parentNode.querySelector('.fr-outils');
    if (outils) outils.prepend(barreP, barreM); else { boite.parentNode.insertBefore(barreP, boite); boite.parentNode.insertBefore(barreM, boite); }
    const mDepart = new URLSearchParams(location.search).get('moment');
    const pDepart = new URLSearchParams(location.search).get('processus');
    let depart = new URLSearchParams(location.search).get('profil');
    if (!depart) { try { depart = (JSON.parse(localStorage.getItem('ppc-profil') || '{}') || {}).role; } catch (e) { depart = null; } }
    if (depart && (d.profils || {})[depart]) profil(depart);
    if (mDepart && ORDRE.includes(mDepart)) { etat.moment = mDepart; vue(); }
    if (pDepart && P(pDepart)) { processus(pDepart); const g = svg.querySelector(`.fr-proc[data-p="${pDepart}"]`); if (g && g.scrollIntoView) g.scrollIntoView({ block: 'center' }); }

    function choisir(e) {
      const g = e.target.closest && e.target.closest('.fr-proc, .fr-ind');
      if (!g) { if (etat.moment) vue(); else vider(); return; }
      if (g.classList.contains('fr-proc')) processus(g.dataset.p); else inducteur(g.dataset.i);
    }
    svg.addEventListener('click', choisir);
    svg.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); choisir(e); } });
    panneau.addEventListener('click', e => {
      const b = e.target.closest && e.target.closest('.fr-puce');
      if (!b) return;
      if (b.dataset.p) processus(b.dataset.p); else inducteur(b.dataset.i);
      const g = svg.querySelector(b.dataset.p ? `.fr-proc[data-p="${b.dataset.p}"]` : `.fr-ind[data-i="${b.dataset.i}"]`);
      if (g && g.scrollIntoView) g.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'smooth' });
    });
  }

  const go = () => document.querySelectorAll('.fr-boite[data-source]').forEach(demarrer);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();

/* Valeur partagée : donut avant et après, grille processus par partie prenante, filtre par profil. */
(() => {
  const boites = document.querySelectorAll('.vp-boite, .vp-grille-boite');
  if (!boites.length) return;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const sc = [...document.scripts].map(x => x.src).find(x => /ppc-feuille-route\.js/.test(x));
  const base = sc ? sc.replace(/ppc-feuille-route\.js.*$/, '') : '/';
  const src = boites[0].dataset.source;
  fetch(base + src).then(r => r.json()).then(d => {
    const nb = x => Number(x).toLocaleString('fr-FR');
    const PLACE = {dedans: "dans l'espace sûr et juste", manque: 'sous le plancher : manque', depasse: 'au-dessus du plafond : dépassement', inconnu: 'non chiffré'};
    const ETAT = {progresse: 'progresse', stable: 'stable', recule: 'recule'};
    const fiche = id => {
      const i = d.inducteurs[id], c = d.dictionnaire[i.indicateur], e = d.exemple.valeurs[id], r = d.evaluation.inducteurs[id];
      const q = d.parties[i.pour], proc = Object.keys(d.processus).filter(k => d.processus[k].inducteurs.includes(id));
      return `<div class="vp-fiche"><p class="vp-tag">${esc(q.court)}</p><h3>${esc(i.libelle)}</h3>
        <p><strong>${esc(c.id)} ${esc(c.libelle)}</strong> (${esc(c.unite)}), ${c.sens === 'hausse' ? '↑ à faire monter' : '↓ à faire baisser'}</p>
        <p>Exemple fictif : ${nb(e.avant)} avant, ${nb(e.apres)} après, pour un ${i.limite} de ${nb(e.seuil)} ${esc(e.unite)}.<br>
        Avant : <b>${PLACE[r.avant]}</b>. Après : <b>${PLACE[r.apres]}</b> ; l'indicateur ${ETAT[r.etat]}.${e.note ? ' ' + esc(e.note) : ''}</p>
        <p class="vp-doux">Processus qui le servent : ${proc.map(esc).join(', ')}.</p></div>`;
    };
    document.querySelectorAll('.vp-boite').forEach(b => {
      const pan = b.querySelector('.vp-panneau');
      b.querySelectorAll('.vp-bascule button').forEach(bt => bt.addEventListener('click', () => {
        b.querySelectorAll('.vp-bascule button').forEach(x => x.setAttribute('aria-pressed', String(x === bt)));
        b.querySelectorAll('.vp-fig').forEach(f => f.hidden = f.dataset.quand !== bt.dataset.quand);
      }));
      const montrer = g => {
        b.querySelectorAll('.vp-s').forEach(x => x.classList.toggle('vp-on', x === g));
        if (g.dataset.i) pan.innerHTML = fiche(g.dataset.i);
        else pan.innerHTML = `<p>${esc(g.querySelector('title').textContent)}</p>`;
      };
      b.addEventListener('click', e => { const g = e.target.closest('.vp-s'); if (g) montrer(g); });
      b.addEventListener('keydown', e => { const g = e.target.closest('.vp-s'); if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); montrer(g); } });
    });
    document.querySelectorAll('.vp-grille-boite').forEach(b => {
      const pan = b.querySelector('.vp-panneau-g'), sel = b.querySelector('.vp-profil');
      const filtrer = r => b.querySelectorAll('tbody tr[data-profils]').forEach(tr => tr.classList.toggle('vp-terne', !!r && !tr.dataset.profils.split(' ').includes(r)));
      const r0 = new URLSearchParams(location.search).get('profil');
      if (r0 && sel.querySelector(`option[value="${r0}"]`)) { sel.value = r0; filtrer(r0); }
      sel.addEventListener('change', () => filtrer(sel.value));
      const ouvrir = td => {
        b.querySelectorAll('td.vp-on').forEach(x => x.classList.remove('vp-on')); td.classList.add('vp-on');
        const p = d.processus[td.dataset.p], q = d.parties[td.dataset.q];
        const ids = p.inducteurs.filter(i => d.inducteurs[i].pour === td.dataset.q);
        pan.innerHTML = `<h3>${esc(td.dataset.p)} ${esc(p.nom)}, pour ${esc(q.court.toLowerCase())}</h3><p class="vp-doux">${esc(q.attend)}.</p>${ids.map(fiche).join('')}`;
      };
      b.addEventListener('click', e => { const td = e.target.closest('td[role=button]'); if (td) ouvrir(td); });
      b.addEventListener('keydown', e => { const td = e.target.closest('td[role=button]'); if (td && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); ouvrir(td); } });
    });
  }).catch(() => {});
})();
