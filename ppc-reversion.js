/* Estimer la part réversée d'un produit, dans le navigateur, sans IA et sans chiffre inventé.
   Méthode : principe de réversibilité matière, Stanislas Moreau (Techniques de l'Ingénieur, doc. AG 134, 2026),
   https://rev.rsible.org/, utilisée avec son accord. Données : donnees/reversion.json, écrit à chaque construction
   depuis charte/reversion.yaml. Le calcul est le même que outils/calcul-reversion/code/reversion.py ; un test
   vérifie que les deux donnent le même résultat. S'active sur la page qui contient un bloc .rv-outil.
   Association PPC, GT1. Code sous licence MIT. */
const PPC_REVERSION = (() => {
  const CLES = ['recycle', 'reverse', 'dissipe', 'enfoui'];
  const norm = (s) => String(s == null ? '' : s).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().split(/\s+/).filter(Boolean).join(' ');
  const arrondi = (x) => Math.floor(x * 10 + 0.5) / 10;
  const intervalle = (v) => {
    if (v == null) return null;
    if (Array.isArray(v)) { const a = +v[0], b = +v[1]; return [Math.min(a, b), Math.max(a, b)]; }
    return [+v, +v];
  };
  function couleur(cle, iv, s) {
    if (!iv) return null;
    if (cle === 'reverse') { const v = iv[0]; return v >= s.reverse.vert ? 'vert' : v >= s.reverse.orange ? 'orange' : 'rouge'; }
    const v = iv[1]; return v <= s.autres.vert ? 'vert' : v <= s.autres.orange ? 'orange' : 'rouge';
  }
  function couleurTemps(t, usage) {
    if (!t) return null;
    if (t.ans == null) return norm(t.texte) === 'jamais' ? 'rouge' : null;
    if (!usage || usage.ans == null) return null;
    return t.ans < usage.ans ? 'vert' : 'rouge';
  }
  function verifierParts(parts) {
    const ivs = CLES.map((k) => intervalle(parts[k]));
    if (ivs.some((iv) => !iv)) return ['parts incomplètes'];
    const bas = ivs.reduce((a, iv) => a + iv[0], 0), haut = ivs.reduce((a, iv) => a + iv[1], 0);
    if (ivs.some((iv) => iv[0] < 0 || iv[1] > 100)) return ['part hors de 0 à 100 %'];
    if (!(bas - 0.05 <= 100 && 100 <= haut + 0.05)) return [`les quatre parts ne peuvent pas faire 100 % (entre ${arrondi(bas)} et ${arrondi(haut)} %)`];
    return [];
  }
  function composition(m) {
    const comp = (m && m.composition) || {};
    let out = {}, base = null;
    for (const [el, v] of Object.entries(comp)) {
      if (v === 'reste') base = el; else out[el] = intervalle(v);
    }
    if (base) {
      const connues = Object.values(out).filter(Boolean);
      const b = [arrondi(100 - connues.reduce((a, iv) => a + iv[1], 0)), arrondi(100 - connues.reduce((a, iv) => a + iv[0], 0))];
      out = Object.assign({ [base]: b }, out);
    }
    return out;
  }
  const g = (x) => String(+x);
  // Devenir de ce qui ne revient pas : dissipé, enfoui, ou les deux sans que la part de chacun soit chiffrée.
  const RESTE = { dissipe: 'dissipé', enfoui: 'enfoui ou laissé dans les résidus',
    incertain: "en partie dissipé, en partie enfoui, la part de chacun n'étant pas chiffrée" };
  function estimation(m, ref) {
    const j = m && m.jugement;
    const el = j ? (ref.elements || {})[j.element] : null;
    if (!j || !el || !el.eol_rr) return null;
    const a = +el.eol_rr[0], b = +el.eol_rr[1];
    const perte = [arrondi(100 - b), arrondi(100 - a)];
    const parts = { recycle: 0, reverse: 0, dissipe: 0, enfoui: 0 };
    if (j.meme_nuance === 'oui') parts.reverse = [a, b];
    else if (j.meme_nuance === 'non') parts.recycle = [a, b];
    else { parts.reverse = [0, b]; parts.recycle = [0, b]; }
    if (j.perte === 'incertain') { parts.dissipe = [0, perte[1]]; parts.enfoui = [0, perte[1]]; }
    else parts[j.perte === 'dissipe' ? 'dissipe' : 'enfoui'] = perte;
    const revenu = a !== b ? `${g(a)} à ${g(b)} %` : `${g(a)} %`;
    const sort = { oui: 'revient à la même nuance : réversée', non: 'ne revient pas à la même nuance : recyclée (décyclée)',
      incertain: 'retour à la même nuance incertain : réversée ou recyclée' }[j.meme_nuance];
    const calcul = (`Estimation du GT1 à valider. Part qui revient = taux de recyclage en fin de vie de l'élément principal `
      + `(${el.nom.toLowerCase()}, ${revenu}, PNUE 2011, monde) ; ${sort} ; le reste est `
      + `${RESTE[j.perte]}. ${j.texte || ''}`).trim();
    return { zone: 'Monde', annee: 2011, perimetre: 'toute la matière en fin de vie, collectée ou non (PNUE, monde)',
      parts, temps: j.meme_nuance === 'non' ? { texte: 'jamais', ans: null } : null,
      statut: 'estime', calcul, sources: ['pnue-2011'].concat(m.source_composition || []) };
  }
  function donneesDe(m, ref) {
    const d = ((m && m.donnees) || []).slice();
    if (!d.some((x) => x.zone === 'Monde')) { const e = estimation(m, ref); if (e) d.push(e); }
    return d;
  }
  const donnee = (m, z, ref) => donneesDe(m, ref).find((d) => d.zone === z) || null;
  function choisirZone(ref, matieres, demandee) {
    const chaine = ref.zones, i = Math.max(0, chaine.indexOf(demandee));
    const renseignees = matieres.filter((m) => m && donneesDe(m, ref).length);
    let meilleure = chaine[i], score = -1;
    for (const z of chaine.slice(i)) {
      const n = renseignees.filter((m) => donnee(m, z, ref)).length;
      if (n === renseignees.length) return z;
      if (n > score) { meilleure = z; score = n; }
    }
    return meilleure;
  }
  function liaison(ref, nom) {
    if (!nom) return null;
    return ref.liaisons.find((l) => norm(l.motcle) === norm(nom))
      || { motcle: nom, reversibilite: 'Inconnue', cause: 'liaison absente de la table de référence', levier: '' };
  }
  const arr2 = (iv) => [arrondi(iv[0]), arrondi(iv[1])];

  function estimer(cas, ref, zone) {
    const mat = Object.fromEntries(ref.matieres.map((m) => [m.id, m]));
    const seuils = ref.seuils;
    const demandee = zone || cas.zone || ref.zones[0];
    const cons = cas.constituants || [];
    const alertes = [];
    for (const c of cons) if (!(c.matiere in mat)) alertes.push(`${c.nom} : matière « ${c.matiere} » absente du référentiel`);
    const z = choisirZone(ref, cons.map((c) => mat[c.matiere]), demandee);
    if (z !== demandee) alertes.push(`Chiffres ${demandee} incomplets : tout le tableau passe à la zone ${z}`);
    const masses = cons.map((c) => intervalle(c.masse));
    const total = masses.filter(Boolean).reduce((a, m) => a + (m[0] + m[1]) / 2, 0);
    const usage = cas.usage || null;
    const lignes = [], sources = new Set();
    cons.forEach((c, i) => {
      const m = masses[i], matiere = mat[c.matiere] || null, d = donnee(matiere, z, ref);
      const famille = matiere ? matiere.famille : null;
      const ligne = {
        nom: c.nom, matiere: c.matiere, matiere_nom: matiere ? matiere.nom : null, famille,
        part_masse: m && total ? arrondi(100 * (m[0] + m[1]) / 2 / total) : null,
        parts: null, couleurs: null, temps: null, couleur_temps: null, statut: null, calcul: null, perimetre: null, sources: [],
        liaison: liaison(ref, c.liaison), elements: Object.keys(composition(matiere)),
        regle_famille: (ref.familles[famille] || {}).regle || null,
      };
      if (!m) alertes.push(`${c.nom} : masse non disponible, ligne exclue des moyennes`);
      if (d) {
        const parts = Object.fromEntries(CLES.map((k) => [k, intervalle(d.parts[k])]));
        for (const e of verifierParts(d.parts)) alertes.push(`${c.nom} : ${e}`);
        Object.assign(ligne, {
          parts: Object.fromEntries(CLES.map((k) => [k, arr2(parts[k])])),
          couleurs: Object.fromEntries(CLES.map((k) => [k, couleur(k, parts[k], seuils)])),
          temps: d.temps || null, couleur_temps: couleurTemps(d.temps, usage), statut: d.statut || null,
          calcul: d.calcul || null, perimetre: d.perimetre || null, sources: d.sources || [],
        });
        ligne.sources.forEach((s) => sources.add(s));
        if (d.statut === 'a_valider') alertes.push(`${c.nom} : lecture du GT1 à faire valider`);
        if (d.statut === 'estime') alertes.push(`${c.nom} : estimation du GT1 (taux de recyclage du PNUE et jugement à valider)`);
      } else {
        alertes.push(`${c.nom} : part réversée non disponible pour la zone ${z}`);
      }
      lignes.push(ligne);
    });
    const pris = lignes.filter((l) => l.parts && l.part_masse != null);
    const couverture = pris.length ? arrondi(pris.reduce((a, l) => a + l.part_masse, 0)) : 0;
    let synthese = null;
    if (pris.length) {
      const poids = pris.reduce((a, l) => a + l.part_masse, 0);
      const p = Object.fromEntries(CLES.map((k) => [k, [
        arrondi(pris.reduce((a, l) => a + l.part_masse * l.parts[k][0], 0) / poids),
        arrondi(pris.reduce((a, l) => a + l.part_masse * l.parts[k][1], 0) / poids)]]));
      synthese = { parts: p, couleurs: Object.fromEntries(CLES.map((k) => [k, couleur(k, p[k], seuils)])) };
    }
    const emissions = [];
    for (const e of cas.emissions || []) {
      const r = ref.emissions[e.id];
      if (!r) { alertes.push(`émission « ${e.id} » absente du référentiel`); continue; }
      const parts = Object.fromEntries(CLES.map((k) => [k, intervalle(r.parts[k])]));
      emissions.push({
        id: e.id, nom: r.nom, limite: r.limite || null, quantite: e.quantite == null ? null : e.quantite,
        parts: Object.fromEntries(CLES.map((k) => [k, arr2(parts[k])])),
        couleurs: Object.fromEntries(CLES.map((k) => [k, couleur(k, parts[k], seuils)])),
        au_plus: r.au_plus || [], temps: r.temps || null, couleur_temps: 'rouge', note: r.note || null, zone: r.zone || null,
      });
      (r.sources || []).forEach((s) => sources.add(s));
    }
    const tab = new Map();
    cons.forEach((c, i) => {
      const m = masses[i], matiere = mat[c.matiere] || null, comp = composition(matiere);
      if (Object.keys(comp).length) ((matiere && matiere.source_composition) || []).forEach((s) => sources.add(s));
      for (const [el, iv] of Object.entries(comp)) {
        if (!tab.has(el)) tab.set(el, { masse: [0, 0], connue: true, dans: [], electronique: true });
        const t = tab.get(el);
        if (!matiere || matiere.secteur !== 'electronique') t.electronique = false;
        if (!t.dans.includes(c.nom)) t.dans.push(c.nom);
        if (!m || !iv) t.connue = false;
        else { const mm = (m[0] + m[1]) / 2; t.masse[0] += mm * iv[0] / 100; t.masse[1] += mm * iv[1] / 100; }
      }
    });
    const elements = [];
    for (const [el, t] of tab) {
      const info = (ref.elements || {})[el] || {};
      const masse = t.masse[1] > 0 ? [arrondi(t.masse[0]), arrondi(t.masse[1])] : null;
      elements.push({ symbole: el, nom: info.nom || el, masse, complet: t.connue,
        part: masse && total ? [arrondi(100 * masse[0] / total), arrondi(100 * masse[1] / total)] : null,
        eol_rr: info.eol_rr || null, electronique: info.electronique || null, dans: t.dans,
        eol_rr_retenu: (t.electronique && info.electronique) ? info.electronique : (info.eol_rr || null) });
    }
    const cmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
    elements.sort((x, y) => ((x.masse === null) - (y.masse === null)) || (-(x.masse || [0, 0])[1] + (y.masse || [0, 0])[1]) || cmp(x.symbole, y.symbole));
    if (elements.length) sources.add('pnue-2011');
    return {
      cas: cas.id || null, nom: cas.nom || null, zone_demandee: demandee, zone: z, usage, unite_masse: cas.unite_masse || null,
      lignes, elements, synthese, couverture, emissions,
      sources: [...sources].sort().filter((s) => s in ref.sources).map((s) => Object.assign({ id: s }, ref.sources[s])),
      alertes, mention: ref.methode.mention,
    };
  }
  return { estimer, couleur, verifierParts };
})();

if (typeof module !== 'undefined' && module.exports) {
  module.exports = PPC_REVERSION;
} else {
  (() => {
    const SCRIPT = document.currentScript && document.currentScript.src || '';
    const BASE = SCRIPT ? SCRIPT.replace(/ppc-reversion\.js.*$/, '') : '/';
    const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
    const CARRE = { vert: '🟩', orange: '🟧', rouge: '🟥' };
    const CLES = ['recycle', 'reverse', 'dissipe', 'enfoui'];
    const nb = (x) => String(x).replace('.', ',');
    const tp = (iv) => !iv ? 'non disponible' : iv[0] === iv[1] ? `${nb(iv[0])} %` : `${nb(iv[0])} à ${nb(iv[1])} %`;
    const lien = (u) => /^\//.test(u) ? BASE + u.replace(/^\//, '') : u;
    const DANS = { France: 'en France', Europe: 'en Europe', Monde: 'dans le monde' };
    const petit = (iv) => !iv ? '' : iv[1] < 0.1 ? 'moins de 0,1 %' : tp(iv);
    const LIGNES = ['H................He', 'LiBe..........BCNOFNe', 'NaMg..........AlSiPSClAr', 'KCaScTiVCrMnFeCoNiCuZnGaGeAsSeBrKr',
      'RbSrYZrNbMoTcRuRhPdAgCdInSnSbTeIXe', 'CsBa*HfTaWReOsIrPtAuHgTlPbBiPoAtRn'];
    const LANTHANIDES = ['La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu'];
    const decouper = (l) => l.match(/[A-Z][a-z]?|[.*]/g);
    function categorie(e) {
      const rr = e && e.eol_rr_retenu;
      if (!rr) return 'hors';
      return rr[0] >= 50 ? 'haut' : rr[1] < 10 ? 'bas' : 'moyen';
    }
    const FOND = { haut: '#2E9E5B', moyen: '#E0A526', bas: '#E8735A', hors: '#8a97a6' };
    function tableau(r) {
      const pres = Object.fromEntries(r.elements.map((e) => [e.symbole, e]));
      const t = 40, x0 = 10, y0 = 10, out = [];
      const cases = [];
      LIGNES.forEach((l, p) => decouper(l).forEach((s, col) => { if (s !== '.' && s !== '*') cases.push([s, p, col]); }));
      LANTHANIDES.forEach((s, k) => cases.push([s, 6, 2 + k]));
      for (const [s, p, col] of cases) {
        const x = x0 + col * t, y = y0 + p * t + (p === 6 ? 12 : 0), e = pres[s];
        if (e) {
          const c = FOND[categorie(e)];
          const m = e.masse ? (e.masse[0] === e.masse[1] ? nb(e.masse[0]) : nb(e.masse[1])) : '?';
          out.push(`<rect x="${x + 1.5}" y="${y + 1.5}" width="${t - 3}" height="${t - 3}" rx="4" fill="${c}"><title>${esc(e.nom)} : ${esc(e.masse ? tp(e.masse).replace(' %', r.unite_masse ? ' ' + r.unite_masse : '') : 'teneur non disponible')} ; recyclage en fin de vie ${esc(e.eol_rr_retenu ? tp(e.eol_rr_retenu) : 'hors étude')}</title></rect>`
            + `<text x="${x + t / 2}" y="${y + 18}" font-size="13" font-weight="700" text-anchor="middle" fill="#fff">${s}</text>`
            + `<text x="${x + t / 2}" y="${y + 31}" font-size="8.5" text-anchor="middle" fill="#fff">${esc(m)}</text>`);
        } else {
          out.push(`<rect x="${x + 1.5}" y="${y + 1.5}" width="${t - 3}" height="${t - 3}" rx="4" fill="none" stroke="currentColor" stroke-opacity=".18"/>`
            + `<text x="${x + t / 2}" y="${y + t / 2 + 4}" font-size="11" text-anchor="middle" fill="currentColor" fill-opacity=".35">${s}</text>`);
        }
      }
      const leg = [['haut', 'plus de 50 % recyclé'], ['moyen', 'de 10 à 50 %'], ['bas', 'moins de 10 %'], ['hors', 'non étudié par le PNUE']];
      const ly = y0 + 7 * t + 22;
      leg.forEach(([k, l], i) => out.push(`<rect x="${x0 + i * 180}" y="${ly}" width="14" height="14" rx="3" fill="${FOND[k]}"/><text x="${x0 + i * 180 + 20}" y="${ly + 11}" font-size="11" fill="currentColor">${l}</text>`));
      return `<svg class="rv-mendeleiev" viewBox="0 0 740 ${ly + 24}" role="img" aria-label="Éléments du produit sur le tableau périodique">${out.join('')}</svg>`;
    }

    function rendre(boite, ref, cas, zone) {
      const r = PPC_REVERSION.estimer(cas, ref, zone);
      const P = ref.parts;
      const zt = (DANS[r.zone] || `en ${r.zone}`) + (r.zone === r.zone_demandee ? '' : ` (chiffres ${r.zone_demandee} non disponibles)`);
      const tete = r.synthese
        ? CLES.map((k) => `<div class="rv-part rv-${r.synthese.couleurs[k]}"><span class="rv-carre">${CARRE[r.synthese.couleurs[k]]}</span><strong>${esc(P[k].court)} ${tp(r.synthese.parts[k])}</strong><span>${esc(P[k].definition)}</span></div>`).join('')
          + (r.couverture < 100 ? `<p class="rv-note">Calculé sur ${nb(r.couverture)} % de la masse connue ; le reste n'a pas encore de donnée sourcée.</p>` : '')
        : '<p class="rv-note"><strong>Part réversée non disponible</strong> : aucun constituant n\'a encore de donnée sourcée pour cette zone. La lecture dès le choix des matières, plus bas, reste utile.</p>';
      const ligne2 = (l) => l.parts
        ? `<tr><th scope="row">${esc(l.nom)}</th>${CLES.map((k) => `<td>${CARRE[l.couleurs[k]] || ''} ${(l.au_plus || []).includes(k) ? 'au plus ' : ''}${tp(l.parts[k])}</td>`).join('')}<td>${CARRE[l.couleur_temps] || ''} ${esc((l.temps || {}).texte || 'non disponible')}</td></tr>`
        : `<tr><th scope="row">${esc(l.nom)}</th><td colspan="5" class="rv-nd">non disponible</td></tr>`;
      const fam = (l) => ((ref.familles[l.famille] || {}).nom || '');
      const li = (l) => l.liaison ? `<span class="rv-li rv-li-${esc(l.liaison.reversibilite.toLowerCase().replace(/\s+/g, '-'))}">${esc(l.liaison.motcle)} : ${esc(l.liaison.reversibilite.toLowerCase())}</span>${l.liaison.cause && l.liaison.cause !== 'Aucune' ? `<br><small>${esc(l.liaison.cause.toLowerCase())}</small>` : ''}` : '';
      boite.querySelector('.rv-resultat').innerHTML = `
        <h3 class="rv-titre">Aujourd'hui, ${esc(zt)}</h3>
        <p class="rv-sous"><strong>${esc(r.nom || 'Votre produit')} : la matière de l'objet</strong></p>
        <div class="rv-tete">${tete}</div>
        <p class="rv-t"><strong>Après usage : ce qui revient, et pourquoi le reste ne revient pas</strong></p>
        <div class="rv-defile"><table class="rv-table"><thead><tr><th>Constituant</th>${CLES.map((k) => `<th>${esc(P[k].nom)}</th>`).join('')}<th>Temps de réversion</th></tr></thead>
        <tbody>${r.lignes.map(ligne2).join('')}${r.emissions.length ? `<tr class="rv-sep"><th colspan="6">Prélevé ou émis lors de la fabrication initiale</th></tr>${r.emissions.map(ligne2).join('')}` : ''}</tbody></table></div>
        <p class="rv-t"><strong>Dès le choix des matières : famille, liaison, tableau périodique</strong></p>
        <div class="rv-defile"><table class="rv-table"><thead><tr><th>Constituant</th><th>Part de la masse</th><th>Famille</th><th>Liaison</th><th>Éléments</th></tr></thead>
        <tbody>${r.lignes.map((l) => `<tr><th scope="row">${esc(l.nom)}<br><small>${esc(l.matiere_nom || l.matiere)}</small></th><td>${l.part_masse == null ? 'non disponible' : nb(l.part_masse) + ' %'}</td><td>${esc(fam(l))}</td><td>${li(l)}</td><td>${esc(l.elements.join(', '))}</td></tr>`).join('')}</tbody></table></div>
        ${r.elements.length ? `<p class="rv-t"><strong>Le produit sur le tableau périodique</strong></p>
        <p class="rv-note">Couleur : part de l'élément recyclée en fin de vie dans le monde (PNUE, 2011), un taux de recyclage, pas de réversion. Chiffre : masse de l'élément dans le produit${r.unite_masse ? ` (${esc(r.unite_masse)})` : ''}.</p>
        <div class="rv-defile">${tableau(r)}</div>
        <div class="rv-defile"><table class="rv-table"><thead><tr><th>Élément</th><th>Masse</th><th>Part de la masse</th><th>Recyclage en fin de vie (PNUE, 2011, monde)</th><th>Dans</th></tr></thead>
        <tbody>${r.elements.map((e) => `<tr><th scope="row">${esc(e.symbole)} <small>${esc(e.nom)}</small></th><td>${e.masse ? esc(tp(e.masse).replace(' %', r.unite_masse ? ' ' + r.unite_masse : '')) + (e.complet ? '' : ' et plus') : 'présent, teneur non disponible'}</td><td>${petit(e.part)}</td><td>${e.eol_rr_retenu ? tp(e.eol_rr_retenu) : 'hors étude'}${e.electronique && e.eol_rr_retenu !== e.electronique ? `<br><small>dans l'électronique : ${tp(e.electronique)}</small>` : e.electronique ? `<br><small>taux du secteur électronique ; tous usages : ${tp(e.eol_rr)}</small>` : ''}</td><td><small>${esc(e.dans.join(', '))}</small></td></tr>`).join('')}</tbody></table></div>` : ''}
        <details class="rv-details"><summary>Règles des familles présentes</summary><ul>${[...new Set(r.lignes.map((l) => l.famille).filter((f) => f != null))].map((f) => `<li><strong>${esc(ref.familles[f].nom)}</strong> : ${esc(ref.familles[f].regle)}</li>`).join('')}</ul></details>
        ${r.lignes.some((l) => l.calcul) ? `<details class="rv-details"><summary>Calculs</summary><ul>${r.lignes.filter((l) => l.calcul).map((l) => `<li><strong>${esc(l.nom)}</strong> : ${esc(l.calcul)}</li>`).join('')}</ul></details>` : ''}
        ${r.alertes.length ? `<details class="rv-details" open><summary>À savoir (${r.alertes.length})</summary><ul>${r.alertes.map((a) => `<li>${esc(a)}</li>`).join('')}</ul></details>` : ''}
        <details class="rv-details"><summary>Sources</summary><ul>${r.sources.map((s) => `<li><a href="${esc(lien(s.url))}">${esc(s.titre)}</a></li>`).join('')}</ul></details>`;
    }

    function editeur(boite, ref, etat, relancer) {
      const optM = (v) => ref.matieres.map((m) => `<option value="${esc(m.id)}"${m.id === v ? ' selected' : ''}>${esc(m.nom)}</option>`).join('');
      const optL = (v) => `<option value="">(aucune)</option>` + ref.liaisons.map((l) => `<option${l.motcle === v ? ' selected' : ''}>${esc(l.motcle)}</option>`).join('');
      const corps = boite.querySelector('.rv-lignes');
      corps.innerHTML = etat.cas.constituants.map((c, i) => `<tr data-i="${i}">
        <td><input class="rv-nom" value="${esc(c.nom)}" aria-label="Constituant"></td>
        <td><select class="rv-mat" aria-label="Matière">${optM(c.matiere)}</select></td>
        <td><input class="rv-masse" inputmode="decimal" value="${c.masse == null ? '' : Array.isArray(c.masse) ? c.masse.join(' à ') : nb(c.masse)}" placeholder="non disponible" aria-label="Masse"></td>
        <td><select class="rv-lia" aria-label="Liaison">${optL(c.liaison || '')}</select></td>
        <td><button type="button" class="rv-suppr" aria-label="Retirer la ligne">×</button></td></tr>`).join('');
      const lireMasse = (s) => {
        const v = String(s).replace(/,/g, '.').split(/\s*(?:à|-)\s*/).map(parseFloat).filter((x) => !isNaN(x));
        return v.length === 0 ? null : v.length === 1 ? v[0] : [v[0], v[1]];
      };
      corps.querySelectorAll('tr').forEach((tr) => {
        const c = etat.cas.constituants[+tr.dataset.i];
        tr.querySelector('.rv-nom').addEventListener('input', (e) => { c.nom = e.target.value; relancer(); });
        tr.querySelector('.rv-mat').addEventListener('change', (e) => { c.matiere = e.target.value; relancer(); });
        tr.querySelector('.rv-masse').addEventListener('input', (e) => { c.masse = lireMasse(e.target.value); relancer(); });
        tr.querySelector('.rv-lia').addEventListener('change', (e) => { c.liaison = e.target.value || null; relancer(); });
        tr.querySelector('.rv-suppr').addEventListener('click', () => { etat.cas.constituants.splice(+tr.dataset.i, 1); editeur(boite, ref, etat, relancer); relancer(); });
      });
    }

    async function demarrer(boite) {
      let ref;
      try { ref = await (await fetch(BASE + 'donnees/reversion.json')).json(); } catch (e) { return; }
      const etat = { cas: null, zone: 'France' };
      const choix = boite.querySelector('.rv-cas'), zone = boite.querySelector('.rv-zone');
      choix.innerHTML = ref.cas.map((c, i) => `<option value="${i}">${esc(c.nom)}</option>`).join('') + '<option value="vide">Nouveau produit</option>';
      zone.innerHTML = ref.zones.map((z) => `<option>${esc(z)}</option>`).join('');
      const relancer = () => rendre(boite, ref, etat.cas, etat.zone);
      const charger = () => {
        etat.cas = choix.value === 'vide'
          ? { id: 'nouveau', nom: 'Votre produit', constituants: [{ nom: 'Constituant 1', matiere: ref.matieres[0].id, masse: null }], emissions: [{ id: 'co2-fossile', quantite: null }] }
          : JSON.parse(JSON.stringify(ref.cas[+choix.value]));
        boite.querySelector('.rv-source').textContent = etat.cas.source_composition ? `Composition : ${etat.cas.source_composition}` : '';
        editeur(boite, ref, etat, relancer); relancer();
      };
      choix.addEventListener('change', charger);
      zone.addEventListener('change', () => { etat.zone = zone.value; relancer(); });
      boite.querySelector('.rv-ajout').addEventListener('click', () => {
        etat.cas.constituants.push({ nom: `Constituant ${etat.cas.constituants.length + 1}`, matiere: ref.matieres[0].id, masse: null });
        editeur(boite, ref, etat, relancer); relancer();
      });
      boite.hidden = false;
      document.querySelectorAll('.rv-statique:not(.rv-fil)').forEach((e) => { e.hidden = true; });
      charger();
    }
    const go = () => document.querySelectorAll('.rv-outil').forEach(demarrer);
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
  })();
}
