/* Briques du portail PPC : grilles, calculateur par composant, portes d'entrée et carnet local.
   Données : donnees/briques.json, écrit à chaque construction depuis charte/briques.yaml.
   Rien n'est envoyé : les fiches restent dans le navigateur (localStorage « ppc-carnet »), exportables en JSON.
   Aucune note globale : chaque critère garde son niveau, un axe fort ne compense pas un axe faible.
   S'active sur une page qui contient .br-outil, .br-portes ou .br-carnet.
   Association PPC, GT1. Code sous licence MIT. */
(() => {
  const SCRIPT = document.currentScript && document.currentScript.src || '';
  const BASE = SCRIPT ? SCRIPT.replace(/ppc-briques\.js.*$/, '') : '/';
  const CLE = 'ppc-carnet';
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const lien = (u) => /^\//.test(u) ? BASE + u.replace(/^\//, '') : u;
  const nb = (x, d = 0) => x == null || isNaN(x) ? '' : Number(x).toLocaleString('fr-FR', { maximumFractionDigits: d, minimumFractionDigits: d });
  const aujourdhui = () => new Date().toISOString().slice(0, 10);
  const dateFr = (iso) => { try { return new Date(iso + 'T12:00:00').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }); } catch (e) { return iso; } };

  let donnees = null;
  async function charger() {
    if (donnees) return donnees;
    donnees = await (await fetch(BASE + 'donnees/briques.json')).json();
    return donnees;
  }
  const brique = (d, id) => d.briques.find((b) => b.id === id);
  const levier = (d, id) => (d.leviers.find((l) => l.id === id) || {}).titre || id;

  // Carnet local
  function lireCarnet() { try { const c = JSON.parse(localStorage.getItem(CLE) || '[]'); return Array.isArray(c) ? c : []; } catch (e) { return []; } }
  function ecrireCarnet(c) { try { localStorage.setItem(CLE, JSON.stringify(c)); return true; } catch (e) { return false; } }
  function ajouterFiche(f) { const c = lireCarnet(); c.push(f); return ecrireCarnet(c); }
  const nouvelId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);

  // Repères d'un élément : processus, moment, levier, axe
  function reperes(d, e) {
    const r = d.referentiels;
    return `<span class="br-reperes"><span>${esc(r.processus[e.processus] || e.processus)}</span><span>${esc(e.moment)} ${esc(r.moments[e.moment] || '')}</span><span>${esc(levier(d, e.levier))}</span><span>${esc(r.axes[e.axe] || e.axe)}</span></span>`;
  }
  const coul = (k, n) => n === 3 ? ['br-n0', 'br-n1', 'br-n3'][k] : 'br-n' + k;
  const sur4 = (k, n) => n === 3 ? [0, 1, 3][k] : k;
  const pastille = (n) => `<span class="br-pastille br-n${n == null ? 'x' : n}" aria-hidden="true"></span>`;

  // ------------------------------------------------------------------ grilles
  function outilGrille(boite, d, b) {
    const g = b.grille;
    const niveaux = (c) => c.niveaux || g.echelle;
    const ordonne = !g.type;
    const rep = {};
    const champs = g.criteres.map((c, i) => `<fieldset class="br-critere"><legend><strong>${i + 1}. ${esc(c.titre)}</strong> <span>${esc(c.aide)}</span></legend>
      <div class="br-choix${niveaux(c).length === 3 ? ' br-choix3' : ''}">${niveaux(c).map((n, k) => `<label class="${ordonne ? coul(k, niveaux(c).length) : 'br-nx'}"><input type="radio" name="br-${esc(b.id)}-${esc(c.id)}" value="${k}"><span>${esc(n)}</span></label>`).join('')}</div></fieldset>`).join('');
    boite.innerHTML = `<p class="br-consigne">${esc(g.consigne)}</p>
      <label class="br-produit">Produit ou famille de produits <input type="text" maxlength="80" placeholder="Par exemple : vélo à assistance électrique, gamme ville"></label>
      <form class="br-grille">${champs}</form>
      <div class="br-resultat" aria-live="polite"></div>
      <p class="br-actions"><button type="button" class="br-enregistrer">Enregistrer dans mon carnet</button> <button type="button" class="br-effacer">Recommencer</button> <a href="${lien('/demarche/briques/carnet/')}">Ouvrir mon carnet</a></p>
      <p class="br-message" aria-live="polite"></p>`;
    const elements = () => g.criteres.map((c) => {
      const n = rep[c.id];
      return { critere: c.id, titre: c.titre, niveau: n == null || !ordonne ? null : sur4(n, niveaux(c).length), rang: n == null ? null : n, libelle: n == null ? 'Sans réponse' : niveaux(c)[n],
        processus: c.processus, moment: c.moment, axe: c.axe, levier: c.levier, piste: c.piste };
    });
    const rendre = () => {
      if (g.type === 'choix') return rendreChoix();
      if (g.type === 'matrice') return rendreMatrice();
      const el = elements();
      const repondu = el.filter((e) => e.niveau != null).length;
      const ligne = (e) => `<li>${pastille(e.niveau)}<strong>${esc(e.titre)}</strong> : ${esc(e.libelle)}<br>${reperes(d, e)}${e.niveau != null && e.niveau < 2 ? ` <a class="br-piste" href="${esc(lien(e.piste[1]))}">${esc(e.piste[0])}</a>` : ''}</li>`;
      const lever = el.filter((e) => e.niveau != null && e.niveau < 2).sort((a, z) => a.niveau - z.niveau);
      const appui = el.filter((e) => e.niveau != null && e.niveau >= 2).sort((a, z) => z.niveau - a.niveau);
      const profil = `<div class="br-profil" role="img" aria-label="Niveau de chaque critère, sans total">${el.map((e, i) => { const nn = niveaux(g.criteres[i]).length; return `<div class="br-barre"><span class="br-barre-nom">${esc(e.titre)}</span><span class="br-barre-cases" style="grid-template-columns:repeat(${nn},1fr)">${[...Array(nn).keys()].map((k) => `<i class="${e.rang != null && k <= e.rang ? 'br-plein ' + coul(e.rang, nn) : ''}"></i>`).join('')}</span></div>`; }).join('')}</div>`;
      boite.querySelector('.br-resultat').innerHTML = repondu === 0 ? '<p class="br-vide">Choisissez un niveau pour au moins un critère : le résultat s\'affiche ici.</p>' :
        `<h3>Votre lecture, ${repondu} critère${repondu > 1 ? 's' : ''} sur ${el.length}</h3>${profil}
        <div class="br-colonnes"><div><h4>À lever d'abord</h4>${lever.length ? `<ul class="br-liste">${lever.map(ligne).join('')}</ul>` : '<p>Aucun critère aux niveaux 0 ou 1.</p>'}</div>
        <div><h4>Ce qui vous porte</h4>${appui.length ? `<ul class="br-liste">${appui.map(ligne).join('')}</ul>` : '<p>Aucun critère aux niveaux 2 ou 3 pour l\'instant.</p>'}</div></div>
        <p class="br-note">Pas de total : chaque critère se lit pour lui-même. Les liens mènent aux pages du site qui aident à lever un critère.</p>`;
    };
    const lienPiste = (c) => `<a class="br-piste" href="${esc(lien(c.piste[1]))}">${esc(c.piste[0])}</a>`;
    function rendreChoix() {
      const el = elements();
      boite.querySelector('.br-resultat').innerHTML = `<h3>Votre organisation, étape par étape</h3><div class="rv-defile"><table class="br-table"><thead><tr><th>Étape</th><th>Votre choix</th><th>Cas du livre</th><th>Pour aller plus loin</th></tr></thead><tbody>
        ${g.criteres.map((c, i) => `<tr><th scope="row">${esc(c.titre)}</th><td>${el[i].rang == null ? '<span class="br-note">à choisir</span>' : esc(el[i].libelle)}</td><td>${c.exemple == null ? '' : esc(niveaux(c)[c.exemple])}</td><td>${lienPiste(c)}</td></tr>`).join('')}
        </tbody></table></div><p class="br-note">${esc(g.note || 'Il n\'y a pas de bonne réponse unique : le cas du livre sert de point de comparaison, pas de modèle.')}</p>`;
    }
    function rendreMatrice() {
      const el = elements();
      const dans = (x, y) => g.criteres.map((c, i) => [c, el[i]]).filter(([c, e]) => e.rang != null && e.rang > 0 && c.x === x && (e.rang === 2 ? 0 : 1) === y);
      const caseM = (x, y) => { const k = g.cases[y][x], l = dans(x, y); return `<div class="br-case${l.length ? ' br-case-pleine' : ''}"><strong>${esc(k.titre)}</strong><span>${esc(k.texte)}</span>${l.length ? `<ul>${l.map(([c]) => `<li>${esc(c.titre)}</li>`).join('')}</ul>` : ''}</div>`; };
      const non = g.criteres.filter((c, i) => el[i].rang === 0).map((c) => c.titre);
      boite.querySelector('.br-resultat').innerHTML = `<h3>Votre matrice</h3>
        <div class="br-matrice"><span class="br-m-axe-x">${esc(g.axe_x.titre)}</span><span class="br-m-axe-y">${esc(g.axe_y.titre)}</span>
        <span class="br-m-col">${esc(g.axe_x.valeurs[0])}</span><span class="br-m-col">${esc(g.axe_x.valeurs[1])}</span>
        <span class="br-m-lig">${esc(g.axe_y.valeurs[0])}</span>${caseM(0, 0)}${caseM(1, 0)}
        <span class="br-m-lig">${esc(g.axe_y.valeurs[1])}</span>${caseM(0, 1)}${caseM(1, 1)}</div>
        ${non.length ? `<p class="br-note">Pas envisagées : ${esc(non.join(', '))}.</p>` : ''}
        <p class="br-note">Aucune voie n'est meilleure qu'une autre : la matrice montre celle que dessinent vos choix.</p>`;
    }
    boite.querySelector('.br-grille').addEventListener('change', (ev) => {
      const t = ev.target; if (!t.name) return;
      rep[t.name.replace(`br-${b.id}-`, '')] = +t.value; rendre();
    });
    boite.querySelector('.br-effacer').addEventListener('click', () => { boite.querySelector('.br-grille').reset(); Object.keys(rep).forEach((k) => delete rep[k]); rendre(); });
    boite.querySelector('.br-enregistrer').addEventListener('click', () => {
      const el = elements(); const msg = boite.querySelector('.br-message');
      if (!el.some((e) => e.rang != null)) { msg.textContent = 'Rien à enregistrer : faites au moins un choix.'; return; }
      const ok = ajouterFiche({ id: nouvelId(), brique: b.id, titre: b.court, produit: boite.querySelector('.br-produit input').value.trim(), date: aujourdhui(), elements: el });
      msg.innerHTML = ok ? `Fiche enregistrée dans votre carnet, datée du ${esc(dateFr(aujourdhui()))}. <a href="${lien('/demarche/briques/carnet/')}">Voir le carnet</a>` : 'Ce navigateur refuse l\'enregistrement local (navigation privée ?).';
    });
    rendre();
  }

  // ------------------------------------------------------------------ calculateur par composant
  function outilCalcul(boite, d, b) {
    const ref = b.calcul.reference;
    const copie = () => ({ lineaire: { ...ref.lineaire }, composants: ref.composants.map((c) => ({ ...c })) });
    let cas = copie();
    const num = (v) => { const s = String(v == null ? '' : v).replace(/\s/g, '').replace(',', '.'); if (s === '') return null; const x = parseFloat(s); return isNaN(x) ? null : x; };
    const champ = (cls, v, lab) => `<input class="${cls}" inputmode="decimal" value="${v == null ? '' : esc(String(v).replace('.', ','))}" aria-label="${esc(lab)}" placeholder="à renseigner">`;
    boite.innerHTML = `<p class="br-source">Cas ouvert : <strong>${esc(ref.nom)}</strong>. Source : ${esc(ref.source)}.</p>
      <label class="br-produit">Produit <input type="text" maxlength="80" value="${esc(ref.nom)}"></label>
      <div class="rv-defile"><table class="br-table"><thead><tr><th>Ensemble</th><th>Coût (euros)</th><th>Durée de vie réelle (ans)</th><th>Entretien et remise en état (euros par an)</th><th>Coût de réversion (euros)</th><th></th></tr></thead><tbody class="br-lignes"></tbody></table></div>
      <p><button type="button" class="br-ajout">Ajouter un ensemble</button> <button type="button" class="br-reprendre">Revenir au cas du livre</button></p>
      <fieldset class="br-lineaire"><legend>Pour comparer : la vente classique</legend>
      <label>Coût du produit vendu (euros) <input class="br-lin-cout" inputmode="decimal"></label>
      <label>Amorti sur (ans) <input class="br-lin-duree" inputmode="decimal"></label></fieldset>
      <div class="br-resultat" aria-live="polite"></div>
      <details class="br-notes"><summary>Notes sur les données du cas</summary><ul>${ref.notes.map((n) => `<li>${esc(n)}</li>`).join('')}</ul></details>
      <p class="br-actions"><button type="button" class="br-enregistrer">Enregistrer dans mon carnet</button> <a href="${lien('/demarche/briques/carnet/')}">Ouvrir mon carnet</a></p>
      <p class="br-message" aria-live="polite"></p>`;
    const corps = boite.querySelector('.br-lignes');
    const calculer = () => {
      const lignes = cas.composants.map((c) => {
        const manque = [];
        if (c.cout == null) manque.push('coût'); if (!c.duree) manque.push('durée de vie');
        const amort = c.cout != null && c.duree ? c.cout / c.duree : null;
        if (c.entretien == null) manque.push('entretien');
        const prov = c.reversion != null && c.duree ? c.reversion / c.duree : null;
        if (c.reversion == null) manque.push('coût de réversion');
        return { nom: c.nom, amort, entretien: c.entretien, prov, manque };
      });
      const somme = (k) => lignes.reduce((a, l) => a + (l[k] || 0), 0);
      const lin = cas.lineaire.cout != null && cas.lineaire.duree ? cas.lineaire.cout / cas.lineaire.duree : null;
      return { lignes, amort: somme('amort'), entretien: somme('entretien'), prov: somme('prov'), lin, complet: lignes.every((l) => !l.manque.length) };
    };
    const rendre = () => {
      const r = calculer();
      const total = r.amort + r.entretien + r.prov;
      const max = Math.max(total, r.lin || 0, 1);
      const barre = (lib, parts) => `<div class="br-cmp"><span class="br-cmp-nom">${esc(lib)}</span><span class="br-cmp-barre">${parts.map(([v, cls, t]) => v > 0 ? `<i class="${cls}" style="width:${(100 * v / max).toFixed(1)}%" title="${esc(t)}"></i>` : '').join('')}</span><span class="br-cmp-val">${nb(parts.reduce((a, p) => a + (p[0] || 0), 0), 1)} euros par an</span></div>`;
      boite.querySelector('.br-resultat').innerHTML = `<h3>Une année d'usage</h3>
        ${barre('Par composant', [[r.amort, 'br-amort', 'Amortissement'], [r.entretien, 'br-entretien', 'Entretien'], [r.prov, 'br-prov', 'Provision pour réversion']])}
        ${r.lin != null ? barre('Vente classique', [[r.lin, 'br-lin', 'Amortissement du produit vendu']]) : '<p class="br-note">Renseignez la vente classique pour comparer.</p>'}
        <p class="br-legende"><span><i class="br-amort"></i>Amortissement par composant</span><span><i class="br-entretien"></i>Entretien</span><span><i class="br-prov"></i>Provision pour réversion</span><span><i class="br-lin"></i>Vente classique</span></p>
        <div class="rv-defile"><table class="br-table"><thead><tr><th>Ensemble</th><th>Amortissement par an</th><th>Entretien par an</th><th>Provision pour réversion par an</th><th>À renseigner</th></tr></thead><tbody>
        ${r.lignes.map((l) => `<tr><th scope="row">${esc(l.nom)}</th><td>${l.amort == null ? 'à renseigner' : nb(l.amort, 1)}</td><td>${l.entretien == null ? 'à renseigner' : nb(l.entretien, 1)}</td><td>${l.prov == null ? 'à renseigner' : nb(l.prov, 1)}</td><td>${esc(l.manque.join(', '))}</td></tr>`).join('')}
        </tbody></table></div>
        ${r.complet ? '' : '<p class="br-alerte">Calcul partiel : les cases vides ne sont pas comptées comme zéro, elles sont signalées. Tant que le coût de réversion manque, la provision pour réversion reste à chiffrer et la comparaison flatte le modèle par composant.</p>'}`;
    };
    const editeur = () => {
      corps.innerHTML = cas.composants.map((c, i) => `<tr data-i="${i}"><td><input class="br-nom" value="${esc(c.nom)}" aria-label="Nom de l'ensemble"></td><td>${champ('br-cout', c.cout, 'Coût')}</td><td>${champ('br-duree', c.duree, 'Durée de vie réelle')}</td><td>${champ('br-entretien', c.entretien, 'Entretien par an')}</td><td>${champ('br-reversion', c.reversion, 'Coût de réversion')}</td><td><button type="button" class="br-suppr" aria-label="Retirer">×</button></td></tr>`).join('');
      boite.querySelector('.br-lin-cout').value = cas.lineaire.cout == null ? '' : String(cas.lineaire.cout).replace('.', ',');
      boite.querySelector('.br-lin-duree').value = cas.lineaire.duree == null ? '' : String(cas.lineaire.duree).replace('.', ',');
    };
    corps.addEventListener('input', (ev) => {
      const tr = ev.target.closest('tr'); if (!tr) return; const c = cas.composants[+tr.dataset.i];
      const k = { 'br-nom': 'nom', 'br-cout': 'cout', 'br-duree': 'duree', 'br-entretien': 'entretien', 'br-reversion': 'reversion' }[ev.target.className];
      if (!k) return; c[k] = k === 'nom' ? ev.target.value : num(ev.target.value); rendre();
    });
    corps.addEventListener('click', (ev) => {
      if (!ev.target.classList.contains('br-suppr')) return;
      cas.composants.splice(+ev.target.closest('tr').dataset.i, 1); editeur(); rendre();
    });
    boite.querySelector('.br-lin-cout').addEventListener('input', (ev) => { cas.lineaire.cout = num(ev.target.value); rendre(); });
    boite.querySelector('.br-lin-duree').addEventListener('input', (ev) => { cas.lineaire.duree = num(ev.target.value); rendre(); });
    boite.querySelector('.br-ajout').addEventListener('click', () => { cas.composants.push({ nom: `Ensemble ${cas.composants.length + 1}`, cout: null, duree: null, entretien: null, reversion: null }); editeur(); rendre(); });
    boite.querySelector('.br-reprendre').addEventListener('click', () => { cas = copie(); boite.querySelector('.br-produit input').value = ref.nom; editeur(); rendre(); });
    boite.querySelector('.br-enregistrer').addEventListener('click', () => {
      const r = calculer();
      const el = r.lignes.map((l) => ({ critere: 'composant', titre: l.nom, niveau: null,
        libelle: `${l.amort == null ? 'amortissement à renseigner' : nb(l.amort, 1) + ' euros par an'}${l.prov == null ? ', provision pour réversion à chiffrer' : ', provision ' + nb(l.prov, 1) + ' euros par an'}`,
        processus: 'p12', moment: 'M3', axe: 'profit', levier: 'composants', piste: ['Analyse de la valeur', '/specifier/analyse-de-la-valeur/'] }));
      if (r.lin != null) el.push({ critere: 'lineaire', titre: 'Vente classique', niveau: null, libelle: `${nb(r.lin, 1)} euros par an`, processus: 'p10', moment: 'M5', axe: 'croissance', levier: 'usage', piste: ['Simuler l\'économie d\'usage', '/economie/simuler-l-economie-d-usage/'] });
      const ok = ajouterFiche({ id: nouvelId(), brique: b.id, titre: b.court, produit: boite.querySelector('.br-produit input').value.trim(), date: aujourdhui(), elements: el, calcul: JSON.parse(JSON.stringify(cas)) });
      boite.querySelector('.br-message').innerHTML = ok ? `Fiche enregistrée dans votre carnet. <a href="${lien('/demarche/briques/carnet/')}">Voir le carnet</a>` : 'Ce navigateur refuse l\'enregistrement local.';
    });
    editeur(); rendre();
  }

  // ------------------------------------------------------------------ bilan et VSM matière
  function outilVsm(boite, d, b) {
    const ref = b.calcul.reference, DEST = b.calcul.destinations;
    const COUL = { interne: 'br-d-interne', recyclee: 'br-d-recyclee', dissipee: 'br-d-dissipee', enfouie: 'br-d-enfouie', inconnue: 'br-d-inconnue' };
    const copie = () => ref.etapes.map((e) => { const o = { nom: e.nom, entree: e.entree, sortie: e.sortie }; DEST.forEach((x) => { o[x.id] = null; }); (e.pertes || []).forEach((p) => { o[p.destination] = p.masse; }); return o; });
    let etapes = copie();
    const num = (v) => { const t = String(v == null ? '' : v).replace(/\s/g, '').replace(',', '.'); if (t === '') return null; const x = parseFloat(t); return isNaN(x) ? null : x; };
    const val = (v) => v == null ? '' : esc(String(v).replace('.', ','));
    boite.innerHTML = `<p class="br-source">Exemple ouvert : <strong>${esc(ref.nom)}</strong>. ${esc(ref.source)}. Masses en ${esc(ref.unite)}.</p>
      <label class="br-produit">Ligne ou produit <input type="text" maxlength="80" value="${esc(ref.nom)}"></label>
      <div class="rv-defile"><table class="br-table br-vsm-saisie"><thead><tr><th>Étape</th><th>Entre</th><th>Sort utile</th>${DEST.map((x) => `<th title="${esc(x.detail)}">${esc(x.titre)}</th>`).join('')}<th></th></tr></thead><tbody class="br-lignes"></tbody></table></div>
      <p><button type="button" class="br-ajout">Ajouter une étape</button> <button type="button" class="br-reprendre">Revenir à l'exemple</button></p>
      <div class="br-resultat" aria-live="polite"></div>
      <p class="br-actions"><button type="button" class="br-enregistrer">Enregistrer dans mon carnet</button> <a href="${lien('/demarche/briques/carnet/')}">Ouvrir mon carnet</a></p>
      <p class="br-message" aria-live="polite"></p>`;
    const corps = boite.querySelector('.br-lignes');
    const editeur = () => {
      corps.innerHTML = etapes.map((e, i) => `<tr data-i="${i}"><td><input data-k="nom" class="br-nom" value="${esc(e.nom)}" aria-label="Étape"></td><td><input data-k="entree" inputmode="decimal" value="${val(e.entree)}" aria-label="Entre"></td><td><input data-k="sortie" inputmode="decimal" value="${val(e.sortie)}" aria-label="Sort utile"></td>${DEST.map((x) => `<td><input data-k="${x.id}" inputmode="decimal" value="${val(e[x.id])}" aria-label="${esc(x.titre)}"></td>`).join('')}<td><button type="button" class="br-suppr" aria-label="Retirer">×</button></td></tr>`).join('');
    };
    const calculer = () => etapes.map((e) => {
      const pertes = DEST.reduce((a, x) => a + (e[x.id] || 0), 0);
      const ecart = e.entree != null && e.sortie != null ? e.entree - e.sortie - pertes : null;
      return { ...e, pertes, ecart };
    });
    const rendre = () => {
      const r = calculer();
      const max = Math.max(1, ...r.map((e) => e.entree || 0));
      const total = (k) => r.reduce((a, e) => a + (e[k] || 0), 0);
      const entree = r.length && r[0].entree != null ? r[0].entree : null, sortie = r.length ? r[r.length - 1].sortie : null;
      const pire = r.filter((e) => e.pertes > 0).sort((a, z) => z.pertes - a.pertes)[0];
      const nonTrace = r.filter((e) => e.ecart != null && Math.abs(e.ecart) > 1e-6);
      const reviennent = total('interne'), perdues = DEST.filter((x) => x.id !== 'interne').reduce((a, x) => a + total(x.id), 0);
      const flux = r.map((e) => `<div class="br-vsm-etape"><span class="br-vsm-nom">${esc(e.nom)}</span><span class="br-vsm-barre"><i class="br-d-utile" style="width:${(100 * (e.sortie || 0) / max).toFixed(1)}%" title="Sort utile"></i>${DEST.map((x) => e[x.id] ? `<i class="${COUL[x.id]}" style="width:${(100 * e[x.id] / max).toFixed(1)}%" title="${esc(x.titre)}"></i>` : '').join('')}${e.ecart > 1e-6 ? `<i class="br-d-ecart" style="width:${(100 * e.ecart / max).toFixed(1)}%" title="Non tracé"></i>` : ''}</span><span class="br-vsm-val">${nb(e.pertes, 1)} ${esc(ref.unite)} perdus</span></div>`).join('');
      boite.querySelector('.br-resultat').innerHTML = `<h3>Bilan matière</h3>
        ${entree != null && sortie != null ? `<p><strong>${nb(entree, 1)} ${esc(ref.unite)}</strong> entrent, <strong>${nb(sortie, 1)} ${esc(ref.unite)}</strong> sortent utiles, soit une matière utile de <strong>${nb(100 * sortie / entree, 0)} %</strong> de la matière consommée.</p>` : ''}
        <div class="br-vsm">${flux}</div>
        <p class="br-legende"><span><i class="br-d-utile"></i>Sort utile</span>${DEST.map((x) => `<span><i class="${COUL[x.id]}"></i>${esc(x.titre)}</span>`).join('')}<span><i class="br-d-ecart"></i>Non tracé</span></p>
        ${pire ? `<p>L'étape qui perd le plus : <strong>${esc(pire.nom)}</strong> (${nb(pire.pertes, 1)} ${esc(ref.unite)}).</p>` : ''}
        <p>Sur les pertes, <strong>${nb(reviennent, 1)} ${esc(ref.unite)}</strong> reviennent dans le procédé ; <strong>${nb(perdues, 1)} ${esc(ref.unite)}</strong> quittent le site, dont ${nb(total('recyclee'), 1)} recyclés, ${nb(total('dissipee'), 1)} dissipés, ${nb(total('enfouie'), 1)} enfouis ou incinérés, ${nb(total('inconnue'), 1)} de destination inconnue.</p>
        ${nonTrace.length ? `<p class="br-alerte">Bilan non bouclé à ${nonTrace.length > 1 ? 'ces étapes' : 'cette étape'} : ${nonTrace.map((e) => `${esc(e.nom)} (${e.ecart > 0 ? nb(e.ecart, 1) + ' ' + esc(ref.unite) + ' non tracés' : nb(-e.ecart, 1) + ' ' + esc(ref.unite) + ' de trop'})`).join(', ')}. Chaque matière qui entre doit ressortir utile ou être tracée comme perte.</p>` : '<p class="br-note">Bilan bouclé : chaque matière qui entre ressort utile ou est tracée comme perte.</p>'}`;
    };
    corps.addEventListener('input', (ev) => { const tr = ev.target.closest('tr'); if (!tr) return; const k = ev.target.dataset.k; const e = etapes[+tr.dataset.i]; e[k] = k === 'nom' ? ev.target.value : num(ev.target.value); rendre(); });
    corps.addEventListener('click', (ev) => { if (!ev.target.classList.contains('br-suppr')) return; etapes.splice(+ev.target.closest('tr').dataset.i, 1); editeur(); rendre(); });
    boite.querySelector('.br-ajout').addEventListener('click', () => { const prec = etapes[etapes.length - 1]; const o = { nom: `Étape ${etapes.length + 1}`, entree: prec ? prec.sortie : null, sortie: null }; DEST.forEach((x) => { o[x.id] = null; }); etapes.push(o); editeur(); rendre(); });
    boite.querySelector('.br-reprendre').addEventListener('click', () => { etapes = copie(); boite.querySelector('.br-produit input').value = ref.nom; editeur(); rendre(); });
    boite.querySelector('.br-enregistrer').addEventListener('click', () => {
      const r = calculer();
      const el = r.map((e) => ({ critere: 'etape', titre: e.nom, niveau: null, libelle: `${nb(e.pertes, 1)} ${ref.unite} perdus sur ${nb(e.entree, 1)}${e.ecart > 1e-6 ? ', ' + nb(e.ecart, 1) + ' non tracés' : ''}`,
        processus: 'p8', moment: 'M3', axe: 'naturel', levier: 'matieres', piste: ['DMAIC de la sobriété', '/demarche/briques/dmaic/'] }));
      const ok = ajouterFiche({ id: nouvelId(), brique: b.id, titre: b.court, produit: boite.querySelector('.br-produit input').value.trim(), date: aujourdhui(), elements: el, calcul: JSON.parse(JSON.stringify(etapes)) });
      boite.querySelector('.br-message').innerHTML = ok ? `Fiche enregistrée dans votre carnet. <a href="${lien('/demarche/briques/carnet/')}">Voir le carnet</a>` : 'Ce navigateur refuse l\'enregistrement local.';
    });
    editeur(); rendre();
  }

  // ------------------------------------------------------------------ portes d'entrée
  function portes(bloc) {
    const filtres = bloc.querySelector('.br-filtres');
    const cartes = [...bloc.querySelectorAll('.br-carte')];
    const selects = [...filtres.querySelectorAll('select')];
    const appliquer = () => {
      let n = 0;
      cartes.forEach((c) => {
        const ok = selects.every((s) => !s.value || (s.dataset.filtre === 'temps' ? c.dataset.temps === s.value : (c.dataset[s.dataset.filtre] || '').split(' ').includes(s.value)));
        c.classList.toggle('br-efface', !ok); if (ok) n++;
      });
      filtres.querySelector('.br-compte').textContent = `${n} brique${n > 1 ? 's' : ''} sur ${cartes.length} pour ce choix.`;
    };
    selects.forEach((s) => s.addEventListener('change', appliquer));
    try { const r = (JSON.parse(localStorage.getItem('ppc-profil') || '{}') || {}).role; const s = filtres.querySelector('[data-filtre="roles"]'); if (r && s.querySelector(`option[value="${r}"]`)) s.value = r; } catch (e) { /* profil absent */ }
    filtres.hidden = false; appliquer();
  }

  // ------------------------------------------------------------------ carnet
  function carnet(bloc, d) {
    const r = d.referentiels;
    let vue = 'processus';
    const rendre = () => {
      const fiches = lireCarnet();
      const items = fiches.flatMap((f) => (f.elements || []).map((e) => ({ ...e, fiche: f })));
      const puce = (e) => `<li class="br-item">${pastille(e.niveau)}<span><strong>${esc(e.titre)}</strong> : ${esc(e.libelle)} <small>${esc(e.fiche.titre)}${e.fiche.produit ? ', ' + esc(e.fiche.produit) : ''}, ${esc(dateFr(e.fiche.date))}</small></span></li>`;
      const groupe = (cle, ordre, nom) => ordre.map((k) => {
        const l = items.filter((e) => e[cle] === k);
        return `<div class="br-groupe${l.length ? '' : ' br-groupe-vide'}"><h4>${esc(nom(k))} <small>${l.length || ''}</small></h4>${l.length ? `<ul>${l.map(puce).join('')}</ul>` : ''}</div>`;
      }).join('');
      let corps = '';
      if (!fiches.length) corps = `<p class="br-vide">Votre carnet est vide. Ouvrez une brique depuis <a href="${lien('/demarche/briques/')}">Par où commencer</a> et enregistrez votre première fiche.</p>`;
      else if (vue === 'processus') corps = `<div class="br-vue-processus">${groupe('processus', Object.keys(r.processus), (k) => r.processus[k])}</div>`;
      else if (vue === 'cycle') corps = `<div class="br-frise">${groupe('moment', Object.keys(r.moments), (k) => `${k} ${r.moments[k]}`)}</div>`;
      else corps = `<h3>Par levier</h3><div class="br-vue-processus">${groupe('levier', d.leviers.map((l) => l.id), (k) => levier(d, k))}</div><h3>Par axe de valeur</h3><div class="br-vue-processus">${groupe('axe', Object.keys(r.axes), (k) => r.axes[k])}</div>`;
      const liste = fiches.map((f, i) => `<li><strong>${esc(f.titre)}</strong>${f.produit ? ', ' + esc(f.produit) : ''}, ${esc(dateFr(f.date))} <a href="${esc(lien((brique(d, f.brique) || {}).page || '/demarche/briques/'))}">rouvrir la brique</a> <button type="button" class="br-suppr-fiche" data-i="${i}">Retirer</button></li>`).join('');
      bloc.innerHTML = `<div class="br-onglets" role="tablist">${[['processus', 'Par processus'], ['cycle', 'Sur le cycle de vie'], ['leviers', 'Par leviers et axes']].map(([k, t]) => `<button type="button" role="tab" aria-selected="${vue === k}" data-vue="${k}">${t}</button>`).join('')}</div>
        <div class="br-vue">${corps}</div>
        <p class="br-legende br-legende-niveaux">${pastille(0)} niveau 0 ${pastille(1)} niveau 1 ${pastille(2)} niveau 2 ${pastille(3)} niveau 3 ${pastille(null)} calcul ou sans niveau</p>
        <h3>Fiches enregistrées (${fiches.length})</h3>${fiches.length ? `<ul class="br-fiches">${liste}</ul>` : ''}
        <p class="br-actions"><button type="button" class="br-export">Exporter le carnet</button> <label class="br-import">Importer un carnet <input type="file" accept="application/json,.json"></label> <button type="button" class="br-vider">Tout effacer</button></p>
        <p class="br-message" aria-live="polite"></p>`;
      bloc.querySelectorAll('[data-vue]').forEach((x) => x.addEventListener('click', () => { vue = x.dataset.vue; rendre(); }));
      bloc.querySelectorAll('.br-suppr-fiche').forEach((x) => x.addEventListener('click', () => { const c = lireCarnet(); c.splice(+x.dataset.i, 1); ecrireCarnet(c); rendre(); }));
      bloc.querySelector('.br-export').addEventListener('click', () => {
        const url = URL.createObjectURL(new Blob([JSON.stringify({ format: 'ppc-carnet', version: 1, exporte: aujourdhui(), fiches: lireCarnet() }, null, 1)], { type: 'application/json' }));
        const a = document.createElement('a'); a.href = url; a.download = `carnet-ppc-${aujourdhui()}.json`; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000);
      });
      bloc.querySelector('.br-import input').addEventListener('change', async (ev) => {
        const f = ev.target.files[0]; if (!f) return; const msg = bloc.querySelector('.br-message');
        try {
          const j = JSON.parse(await f.text()); const nouvelles = Array.isArray(j) ? j : j.fiches;
          if (!Array.isArray(nouvelles)) throw new Error('format');
          const c = lireCarnet(); const vus = new Set(c.map((x) => x.id));
          const ajout = nouvelles.filter((x) => x && x.brique && Array.isArray(x.elements) && !vus.has(x.id));
          ecrireCarnet(c.concat(ajout)); rendre(); bloc.querySelector('.br-message').textContent = `${ajout.length} fiche${ajout.length > 1 ? 's' : ''} importée${ajout.length > 1 ? 's' : ''}.`;
        } catch (e) { msg.textContent = 'Ce fichier n\'est pas un carnet PPC.'; }
      });
      const vider = bloc.querySelector('.br-vider');
      vider.addEventListener('click', () => {
        if (vider.dataset.confirmer) { ecrireCarnet([]); rendre(); return; }
        vider.dataset.confirmer = '1'; vider.textContent = 'Confirmer : tout effacer ?';
      });
    };
    bloc.hidden = false; rendre();
  }

  async function demarrer() {
    const outils = document.querySelectorAll('.br-outil'), portesB = document.querySelectorAll('.br-portes'), carnets = document.querySelectorAll('.br-carnet');
    portesB.forEach(portes);
    if (!outils.length && !carnets.length) return;
    let d; try { d = await charger(); } catch (e) { return; }
    outils.forEach((boite) => {
      const b = brique(d, boite.dataset.brique); if (!b) return;
      if (b.grille) outilGrille(boite, d, b); else if (b.calcul && b.calcul.type === 'vsm') outilVsm(boite, d, b); else if (b.calcul) outilCalcul(boite, d, b); else return;
      boite.hidden = false;
      const s = boite.parentElement.querySelector('.br-statique'); if (s) s.hidden = true;
    });
    carnets.forEach((bloc) => { carnet(bloc, d); const s = bloc.parentElement.querySelector('.br-statique'); if (s) s.hidden = true; });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', demarrer); else demarrer();
})();
