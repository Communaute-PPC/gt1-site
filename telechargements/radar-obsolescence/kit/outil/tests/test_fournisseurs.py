"""Tests du repère de solidité des fournisseurs (sans réseau : fiches et annonces simulées)."""

import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from radar_obsolescence.fournisseurs import (NON_EVALUE, Fournisseur, classer_jugement, ecrire, evaluer, lire_csv)

AUJ = date(2026, 11, 14)


def fiche(**k):
    base = {"siren": "123456789", "nom_complet": "EXEMPLE", "etat_administratif": "A", "date_creation": "2010-01-01",
            "categorie_entreprise": "PME", "finances": {"2024": {"ca": 1000, "resultat_net": 10}, "2025": {"ca": 1100, "resultat_net": 20}}}
    base.update(k)
    return base


def depot(d):
    return {"familleavis": "dpc", "dateparution": d}


def jugement(nature, d="2026-10-01"):
    return {"familleavis": "collective", "dateparution": d, "jugement": json.dumps({"nature": nature, "date": d})}


class TestRegles(unittest.TestCase):
    def evaluer(self, fiche_, annonces, source_unique=False):
        return evaluer(Fournisseur("X", siren="123456789", source_unique=source_unique), fiche_, annonces, AUJ)

    def test_sain(self):
        f = self.evaluer(fiche(), [depot("2026-06-01")])
        self.assertEqual(f.etat, "rien à signaler")

    def test_liquidation(self):
        f = self.evaluer(fiche(), [jugement("Jugement d'ouverture de liquidation judiciaire"), depot("2026-06-01")])
        self.assertEqual(f.etat, "alerte")
        self.assertEqual(f.constats[0].regle, "R2")

    def test_plan_recent_et_ancien(self):
        self.assertEqual(self.evaluer(fiche(), [jugement("Jugement de plan de redressement", "2024-01-10"), depot("2026-06-01")]).etat,
                         "à surveiller")
        self.assertEqual(self.evaluer(fiche(), [jugement("Jugement de plan de redressement", "2012-01-10"), depot("2026-06-01")]).etat,
                         "rien à signaler")

    def test_dernier_jugement_compte(self):
        # la clôture pour extinction du passif, plus récente, l'emporte sur l'ouverture
        annonces = [jugement("Jugement de clôture pour extinction du passif", "2026-01-01"),
                    jugement("Jugement d'ouverture d'une procédure de redressement judiciaire", "2024-01-01"), depot("2026-06-01")]
        self.assertEqual(self.evaluer(fiche(), annonces).etat, "rien à signaler")

    def test_cessee(self):
        self.assertEqual(self.evaluer(fiche(etat_administratif="C"), []).etat, "alerte")

    def test_comptes_absents(self):
        f = self.evaluer(fiche(), [depot("2023-01-01")])
        self.assertEqual([c.regle for c in f.constats], ["R4"])

    def test_pertes(self):
        f = self.evaluer(fiche(finances={"2024": {"resultat_net": -5}, "2025": {"resultat_net": -8}}), [depot("2026-06-01")])
        self.assertIn("R5", [c.regle for c in f.constats])

    def test_jeune_source_unique(self):
        jeune = fiche(date_creation="2024-03-01", finances={})
        self.assertNotIn("R6", [c.regle for c in self.evaluer(jeune, []).constats])
        self.assertIn("R6", [c.regle for c in self.evaluer(jeune, [], source_unique=True).constats])

    def test_non_evalue(self):
        self.assertEqual(Fournisseur("Étranger").etat, NON_EVALUE)
        self.assertEqual(evaluer(Fournisseur("X", siren="123456789"), None, [], AUJ).etat, NON_EVALUE)

    def test_classer(self):
        self.assertIsNone(classer_jugement("Dépôt de l'état des créances"))
        self.assertEqual(classer_jugement("Jugement de clôture pour insuffisance d'actif")[0], "alerte")
        self.assertEqual(classer_jugement("Jugement arrêtant un plan de cession")[0], "alerte")


class TestEntreesSorties(unittest.TestCase):
    def test_csv_et_sorties(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "f.csv"
            p.write_text("nom;siren;pays;role;fournit;source_unique\nA;123 456 789;FR;fabricant;moteur;oui\nB;;US;;;\n", encoding="utf-8")
            fs = lire_csv(p)
            self.assertEqual((fs[0].siren, fs[0].source_unique, fs[1].siren), ("123456789", True, ""))
            evaluer(fs[0], fiche(), [depot("2026-06-01")], AUJ)
            ecrire(fs, Path(d) / "out", AUJ)
            data = json.loads((Path(d) / "out" / "repere_fournisseurs.json").read_text(encoding="utf-8"))
            self.assertEqual([x["etat"] for x in data["fournisseurs"]], ["rien à signaler", NON_EVALUE])
            self.assertIn("méthode du GT1", (Path(d) / "out" / "repere_fournisseurs.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
