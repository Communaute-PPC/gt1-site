/* Contribuer un retour d'expérience : formulaire, appel d'un moteur compatible « chat completions »
   (llama.cpp en local par défaut), contrôles et export rex.yaml. Tout se passe dans le navigateur.
   Mêmes règles que generateur/ppc_rex (modele.valider), qui reste l'arbitre dans la CI.
   Association PPC, GT1. Code sous licence MIT. */
(() => {
  const SCRIPT = document.currentScript && document.currentScript.src || '';
  const BASE = SCRIPT ? SCRIPT.replace(/ppc-contribuer\.js.*$/, '') : '/';
  const EN = (document.documentElement.lang || '').startsWith('en');
  const T = EN ? {
    ok: 'Engine reachable', ko: 'Engine unreachable: is llama-server running, at this address?', att: 'Extraction in progress, this can take several minutes on a laptop...',
    fini: 'Proposal received: check the controls below.', vide: 'Paste the source text first.', copie: 'Prompt copied: paste it into your assistant, then paste its answer below.', pasvide: 'Paste the assistant\'s answer first.',
    json: 'The answer is not valid JSON. Ask the assistant to answer with the JSON object only, or try again.', zero: 'No problem detected by the page checks.',
    erreurs: n => `${n} point(s) to fix: ask the assistant to correct them, or send anyway, the GT1 will finish.`, recu: 'Engine response',
    copieEnv: 'Copied. GitHub opens: paste with Ctrl+V if the box is empty, then click « Commit changes », keep « Create a new branch », then « Propose changes » and « Create pull request ».',
    copieMail: 'Copied. Your mail opens: paste with Ctrl+V in the message, then send.', sigVide: 'Give at least the address or a sentence.', sigOk: 'Thank you! The GT1 will acknowledge within seven days.'
  } : {
    ok: 'Moteur joignable', ko: "Moteur injoignable : llama-server est-il lancé, à cette adresse ?", att: "Extraction en cours, cela peut prendre plusieurs minutes sur un portable...",
    fini: 'Proposition reçue : vérifiez les contrôles ci-dessous.', vide: "Collez d'abord le texte de la source.", copie: "Invite copiée : collez-la dans votre assistant, puis collez sa réponse ci-dessous.", pasvide: "Collez d'abord la réponse de l'assistant.",
    json: "La réponse n'est pas un JSON valide. Demandez à l'assistant de répondre par l'objet JSON seul, ou réessayez.", zero: 'Aucun problème relevé par les contrôles de la page.',
    erreurs: n => `${n} point(s) à reprendre : demandez à l'assistant de les corriger, ou envoyez quand même, le GT1 terminera.`, recu: 'Réponse du moteur',
    copieEnv: "Copié. GitHub s'ouvre : si la zone de texte est vide, collez avec Ctrl+V. Cliquez ensuite sur « Commit changes », gardez « Create a new branch », puis « Propose changes » et « Create pull request ». C'est tout.",
    copieMail: "Copié. Votre messagerie s'ouvre : collez avec Ctrl+V dans le message, puis envoyez.", sigVide: "Indiquez au moins l'adresse ou une phrase.", sigOk: 'Merci ! Le GT1 accuse réception sous sept jours.'
  };
  const MOT = /[a-zà-öø-ÿœæ0-9]+/gi;
  const mots = s => (String(s || '').match(MOT) || []).map(m => m.toLowerCase());
  const $ = id => document.getElementById(id);
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

  /* ---------- YAML : sérialisation simple, chaînes entre guillemets (YAML valide, relu par PyYAML) ---------- */
  function yaml(v, ind = '') {
    const sc = x => x === null || x === undefined ? "''" : typeof x === 'string' ? JSON.stringify(x) : String(x);
    if (Array.isArray(v)) {
      if (!v.length) return ' []';
      return v.map(x => (x && typeof x === 'object') ? `\n${ind}-` + yaml(x, ind + '  ').replace(/^\n\s*/, ' ') : `\n${ind}- ${sc(x)}`).join('');
    }
    if (v && typeof v === 'object') {
      const k = Object.keys(v);
      if (!k.length) return ' {}';
      return k.map(c => `\n${ind}${c}:` + ((v[c] && typeof v[c] === 'object') ? yaml(v[c], ind + '  ') : ' ' + sc(v[c]))).join('');
    }
    return ' ' + sc(v);
  }

  /* ---------- Contrôles (sous-ensemble de ppc_rex.modele.valider) ---------- */
  function repriseMax(source, textes) {
    const s = mots(source); let best = 0, ext = '';
    for (const t of textes) {
      const w = mots(t); let prec = new Array(s.length + 1).fill(0);
      for (let i = 1; i <= w.length; i++) {
        const cour = new Array(s.length + 1).fill(0);
        for (let j = 1; j <= s.length; j++) if (w[i - 1] === s[j - 1]) {
          cour[j] = prec[j - 1] + 1;
          if (cour[j] > best) { best = cour[j]; ext = w.slice(i - best, i).join(' '); }
        }
        prec = cour;
      }
    }
    return [best, ext];
  }
  function textes(o, exclure = ['citation', 'url', 'references', 'liens', 'empreinte']) {
    if (typeof o === 'string') return [o];
    if (Array.isArray(o)) return o.flatMap(x => textes(x, exclure));
    if (o && typeof o === 'object') return Object.entries(o).filter(([k]) => !exclure.includes(k)).flatMap(([, v]) => textes(v, exclure));
    return [];
  }
  const liste = x => x == null ? [] : Array.isArray(x) ? x : String(x).split(/[;,\s]+/).filter(Boolean);
  function controler(r, D, source) {
    const e = [];
    for (const c of D.obligatoires) if (!r[c] || (typeof r[c] === 'object' && !Object.keys(r[c]).length)) e.push(`« ${c} » manquant`);
    if (r.id && !/^[a-z0-9][a-z0-9-]{0,63}$/.test(r.id)) e.push(`identifiant « ${r.id} » invalide (minuscules, chiffres, tirets)`);
    if (r.domaine && !D.domaines.includes(r.domaine)) e.push(`domaine « ${r.domaine} » inconnu`);
    const s = r.source || {};
    if (!D.types_source[s.type]) e.push(`type de source « ${s.type || ''} » inconnu`);
    if (!/^https:\/\//.test(s.url || '')) e.push('adresse https de la source requise');
    if (!/^\d{4}(-\d{2}(-\d{2})?)?$/.test(String(s.date || ''))) e.push('date de la source attendue sous la forme AAAA-MM-JJ');
    if (mots(s.citation).length > D.citation.mots_max) e.push(`citation de plus de ${D.citation.mots_max} mots`);
    for (const a of D.angles) if (!(r.etat || {})[a]) e.push(`état : angle « ${a} » manquant`);
    (r.chaine || []).forEach((m, i) => {
      for (const c of ['cause', 'mecanisme', 'effet_technique', 'consequence']) if (!m[c]) e.push(`chaîne ${i + 1} : « ${c} » manquant`);
      for (const x of liste(m.exposition)) if (!D.expositions.includes(x)) e.push(`chaîne ${i + 1} : exposition « ${x} » inconnue`);
    });
    (r.diagnostic || []).forEach((d, i) => { if (!D.niveaux.includes(d.niveau)) e.push(`diagnostic ${i + 1} : niveau « ${d.niveau} » inconnu`); });
    (r.decision || []).forEach((d, i) => { if (!D.decisions.includes(d.decision)) e.push(`décision ${i + 1} : « ${d.decision} » inconnue`); });
    for (const m of Object.keys(r.moments || {})) if (!D.moments[m]) e.push(`moment « ${m} » inconnu`);
    (r.leviers || []).forEach((l, i) => { if (l.regle_radar && !(l.regle_radar in D.regles)) e.push(`levier ${i + 1} : règle du radar « ${l.regle_radar} » inconnue`); });
    const refs = new Set((r.references || []).map(x => x.id));
    (r.verifications || []).forEach((v, i) => {
      if (!D.verdicts.includes(v.verdict)) e.push(`vérification ${i + 1} : verdict « ${v.verdict} » inconnu`);
      if (v.verdict === 'confirme' && !(v.sources || []).length) e.push(`vérification ${i + 1} : « confirme » exige une référence`);
      for (const x of v.sources || []) if (!refs.has(x)) e.push(`vérification ${i + 1} : référence « ${x} » absente`);
    });
    if (textes(r, []).some(t => /[–—]/.test(t))) e.push('tiret long ou demi-cadratin à remplacer');
    const [n, ext] = repriseMax(source, textes(r));
    if (n > D.citation.recouvrement_max) e.push(`${n} mots consécutifs repris de la source (« ${ext} ») : reformuler`);
    return e;
  }

  /* ---------- Invite et appel du moteur ---------- */
  function meta() {
    return {
      id: $('rex-id').value.trim(), domaine: $('rex-domaine').value,
      source: { type: $('rex-type').value, auteur: $('rex-auteur').value.trim(), role: $('rex-role').value.trim(),
                url: $('rex-url').value.trim(), date: $('rex-date').value, accord: 'aucun' }
    };
  }
  function invite(D, json) {
    return D.consigne + (json ? "\n\n## Format de réponse pour cette page\n\nRéponds uniquement par un objet JSON (pas de YAML, pas de texte autour), avec exactement les clés du format ci-dessus.\n" : '')
      + '\n\n## Règles du radar (champ leviers.regle_radar)\n\nUtilise uniquement un de ces identifiants, ou laisse le champ vide si aucun ne convient :\n'
      + Object.entries(D.regles).map(([k, v]) => `- ${k} : ${v}`).join('\n')
      + '\n\n## Métadonnées déjà connues\n\n' + JSON.stringify(meta(), null, 1) + '\n\n## Source\n\n' + $('rex-source').value.trim() + '\n';
  }
  const api = () => $('rex-api').value.trim().replace(/\/$/, '');
  const entetes = () => Object.assign({ 'content-type': 'application/json' }, $('rex-cle').value ? { authorization: 'Bearer ' + $('rex-cle').value } : {});
  function json(texte) {
    const m = texte.match(/```(?:json)?\s*([\s\S]*?)```/);
    const brut = (m ? m[1] : texte).trim();
    const a = brut.indexOf('{'), b = brut.lastIndexOf('}');
    return JSON.parse(a >= 0 ? brut.slice(a, b + 1) : brut);
  }
  const slug = x => String(x || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 64).replace(/-+$/, '');
  let REGLES = {};
  function fusion(propose) {
    const m = meta(), r = Object.assign({}, propose);
    r.schema = 1; r.statut = 'brouillon'; if (m.domaine && !r.domaine) r.domaine = m.domaine;
    r.id = slug(m.id || r.id || (r.produit && r.produit.nom) || r.titre) || 'retour';
    if ($('rex-id').value.trim() !== r.id) $('rex-id').value = r.id;
    r.leviers = (r.leviers || []).map(l => { const x = Object.assign({}, l); if (x.regle_radar && !(x.regle_radar in REGLES)) delete x.regle_radar; return x; });
    r.source = Object.assign({}, propose.source || {});
    for (const [k, v] of Object.entries(m.source)) if (v) r.source[k] = v;
    delete r.liens;
    const ordre = ['schema', 'id', 'titre', 'statut', 'domaine', 'source', 'resume', 'produit', 'fonction', 'composant', 'etat', 'chaine',
                   'diagnostic', 'decision', 'moments', 'leviers', 'verifications', 'references'];
    const out = {}; for (const k of ordre) if (k in r) out[k] = r[k]; for (const k of Object.keys(r)) if (!(k in out)) out[k] = r[k];
    return out;
  }
  const li = a => a.filter(Boolean).map(x => `<li>${x}</li>`).join('');
  function apercu(r, D) {
    const p = r.produit || {}, e = r.etat || {};
    const dec = D.decisions_libelles || {};
    return `<h3>${esc(r.titre)}</h3><p><strong>${esc(p.nom)}</strong>${p.categorie ? ' · ' + esc(p.categorie) : ''}</p>`
      + `<p>${esc(r.resume)}</p>`
      + (r.composant ? `<p><strong>Composant :</strong> ${esc(r.composant.nom)}${r.composant.technologie ? ', ' + esc(r.composant.technologie) : ''}</p>` : '')
      + `<p><strong>Des causes aux conséquences</strong></p><ol>${li((r.chaine || []).map(c => `${esc(c.cause)} → ${esc(c.effet_technique)} → ${esc(c.consequence)}`))}</ol>`
      + `<p><strong>Diagnostic</strong></p><ul>${li((r.diagnostic || []).map(d => `<strong>${esc(d.niveau)}</strong> ${esc(d.test)}`))}</ul>`
      + `<p><strong>Décisions</strong></p><ul>${li((r.decision || []).map(d => `<strong>${esc(dec[d.decision] || d.decision)}</strong> : ${esc(d.situation)}`))}</ul>`
      + ((r.leviers || []).length ? `<p><strong>Leviers de conception</strong></p><ul>${li(r.leviers.map(l => esc(l.levier) + (l.regle_radar ? ` <em>(radar ${esc(l.regle_radar)})</em>` : '')))}</ul>` : '')
      + `<p class="ppc-note">Source : ${esc((r.source || {}).auteur)}${(r.source || {}).role ? ', ' + esc(r.source.role) : ''} · ${esc((r.source || {}).url)}</p>`;
  }
  let COURANT = null;
  function afficher(r, D) {
    COURANT = r;
    $('rex-resultat').value = yaml(r).replace(/^\n/, '') + '\n';
    $('rex-apercu').innerHTML = apercu(r, D);
    $('rex-github').disabled = false; $('rex-courriel').disabled = false;
    const e = controler(r, D, $('rex-source').value);
    $('rex-controles').innerHTML = e.length
      ? `<div class="ppc-contribuer-erreurs"><strong>${esc(T.erreurs(e.length))}</strong><ul>${e.map(x => `<li>${esc(x)}</li>`).join('')}</ul></div>`
      : `<div class="ppc-contribuer-ok">${esc(T.zero)}</div>`;
    $('rex-telecharger').disabled = false;
  }

  async function demarrer(cadre) {
    const D = await fetch(BASE + cadre.dataset.donnees).then(r => r.json());
    REGLES = D.regles || {};
    const copier = async t => { try { await navigator.clipboard.writeText(t); return true; } catch (e) { return false; } };
    const ouvrir = u => window.open(u, '_blank', 'noopener');
    const sig = () => [$('sig-url').value.trim(), $('sig-phrase').value.trim(), $('sig-nom').value.trim()];
    const sigCorps = ([u, ph, n]) => `Source : ${u || '(non indiquée)'}\n\nCe qui est intéressant : ${ph || '(non indiqué)'}\n\nSignalé par : ${n || '(non indiqué)'}\n`;
    $('sig-github').onclick = () => {
      const v = sig(); if (!v[0] && !v[1]) { $('sig-etat').textContent = T.sigVide; return; }
      ouvrir(`https://github.com/${D.depot}/issues/new?labels=signalement&title=${encodeURIComponent('Signalement : ' + (v[1] || v[0]).slice(0, 80))}&body=${encodeURIComponent(sigCorps(v))}`);
      $('sig-etat').textContent = T.sigOk;
    };
    $('sig-courriel').onclick = () => {
      const v = sig(); if (!v[0] && !v[1]) { $('sig-etat').textContent = T.sigVide; return; }
      location.href = `mailto:${D.courriel}?subject=${encodeURIComponent('Signalement : ' + (v[1] || v[0]).slice(0, 80))}&body=${encodeURIComponent(sigCorps(v))}`;
      $('sig-etat').textContent = T.sigOk;
    };
    $('rex-github').onclick = async () => {
      if (!COURANT) return;
      const texte = $('rex-resultat').value, ok = await copier(texte);
      let u = `https://github.com/${D.depot}/new/main?filename=${encodeURIComponent('retours/' + COURANT.id + '/rex.yaml')}`;
      const avec = u + '&value=' + encodeURIComponent(texte);
      if (avec.length < 7500) u = avec;
      ouvrir(u);
      $('rex-suite').textContent = ok || u === avec ? T.copieEnv : T.copieEnv + ' (copie impossible : ouvrez « Format technique » et copiez le texte)';
    };
    $('rex-courriel').onclick = async () => {
      if (!COURANT) return;
      await copier($('rex-resultat').value);
      location.href = `mailto:${D.courriel}?subject=${encodeURIComponent("Retour d'expérience : " + COURANT.id)}&body=${encodeURIComponent('Bonjour,\n\nVoici un retour d\'expérience préparé sur le site du GT1 (collez-le ci-dessous avec Ctrl+V) :\n\n')}`;
      $('rex-suite').textContent = T.copieMail;
    };
    $('rex-type').innerHTML = Object.entries(D.types_source).map(([k, v]) => `<option value="${esc(k)}">${esc(v)}</option>`).join('');
    $('rex-domaine').innerHTML = D.domaines.map(d => `<option>${esc(d)}</option>`).join('');
    $('rex-date').value = new Date().toISOString().slice(0, 10);
    $('rex-tester').onclick = async () => {
      try {
        const r = await fetch(api() + '/models', { headers: entetes() });
        const j = r.ok ? await r.json() : null;
        const nom = j && j.data && j.data[0] && j.data[0].id;
        if (nom && !$('rex-modele').value) $('rex-modele').value = nom;
        $('rex-etat-moteur').textContent = r.ok ? `${T.ok}${nom ? ' (' + nom + ')' : ''}` : T.ko;
      } catch (e) { $('rex-etat-moteur').textContent = T.ko; }
    };
    $('rex-copier').onclick = async () => {
      if (!$('rex-source').value.trim()) { $('rex-etat-copie').textContent = T.vide; return; }
      try { await navigator.clipboard.writeText(invite(D, true)); } catch (e) { $('rex-reponse').value = invite(D, true); $('rex-reponse').select(); }
      $('rex-etat-copie').textContent = T.copie;
    };
    $('rex-coller').onclick = () => {
      const texte = $('rex-reponse').value.trim();
      if (!texte) { $('rex-etat').textContent = T.pasvide; return; }
      let propose;
      try { propose = json(texte); } catch (e) { $('rex-etat').textContent = T.json; return; }
      afficher(fusion(propose), D);
      $('rex-etat').textContent = T.fini;
    };
    $('rex-extraire').onclick = async () => {
      if (!$('rex-source').value.trim()) { $('rex-etat-moteur').textContent = T.vide; return; }
      $('rex-etat-moteur').textContent = T.att; $('rex-extraire').disabled = true;
      try {
        const r = await fetch(api() + '/chat/completions', {
          method: 'POST', headers: entetes(),
          body: JSON.stringify({ model: $('rex-modele').value || 'local', temperature: 0.2, response_format: { type: 'json_object' },
                                 messages: [{ role: 'user', content: invite(D, true) }] })
        });
        if (!r.ok) throw new Error(r.status + ' ' + (await r.text()).slice(0, 200));
        const j = await r.json();
        const texte = j.choices[0].message.content;
        let propose;
        try { propose = json(texte); } catch (e) { $('rex-resultat').value = texte; $('rex-etat').textContent = T.json; return; }
        afficher(fusion(propose), D);
        $('rex-etat').textContent = T.fini; $('rex-etat-moteur').textContent = '';
      } catch (e) {
        $('rex-etat-moteur').textContent = T.ko + ' (' + e.message + ')';
      } finally { $('rex-extraire').disabled = false; }
    };
    $('rex-telecharger').onclick = () => {
      const b = new Blob([$('rex-resultat').value], { type: 'text/yaml' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(b); a.download = 'rex.yaml'; a.click(); URL.revokeObjectURL(a.href);
    };
  }

  const lancer = () => { const c = document.getElementById('ppc-contribuer'); if (c) demarrer(c); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', lancer); else lancer();
  document.addEventListener('astro:page-load', lancer);
  window.PPCContribuer = { yaml, controler, repriseMax };
})();
