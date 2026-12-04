"""Tests de la préparation de la nomenclature commune (importeurs, enrichissement, questions, classeur)."""

import json
import tempfile
import unittest
from pathlib import Path

from radar_obsolescence.nomenclature import charger_nomenclature
from radar_obsolescence.preparation import ecrire, preparer
from radar_obsolescence.preparation.formats import compacter, lire
from radar_obsolescence.preparation.referentiels import boitier, masse_boitier, masse_en_grammes

EXEMPLES = Path(__file__).resolve().parent.parent / "exemples"
GW1 = EXEMPLES / "preparation_gw1"


def par_id(imp_ou_lignes):
    lignes = imp_ou_lignes.lignes if hasattr(imp_ou_lignes, "lignes") else imp_ou_lignes
    return {str(l.get("id")): l for l in lignes}


class TestOutils(unittest.TestCase):
    def test_compacter(self):
        self.assertEqual(compacter(["C1", "C2", "C3", "C7", "R2"]), "C1-C3, C7, R2")

    def test_boitier_et_masse(self):
        self.assertEqual(boitier("Capacitor_SMD:C_0402_1005Metric"), "0402")
        self.assertEqual(boitier("Package_SO:SOIC-8_3.9x4.9mm"), "SOIC-8")
        self.assertEqual(boitier("Package_TO_SOT_SMD:SOT-23-5"), "SOT-23-5")
        self.assertAlmostEqual(masse_boitier("SOIC-8"), 0.076)
        self.assertIsNone(masse_boitier(""))

    def test_masse_en_grammes(self):
        self.assertEqual(masse_en_grammes("120,00 g")[0], 120.0)
        self.assertEqual(masse_en_grammes("0.12 kg")[0], 120.0)
        self.assertEqual(masse_en_grammes(0.12, "Masse (kg)")[0], 120.0)
        g, note = masse_en_grammes(12)
        self.assertEqual(g, 12.0)
        self.assertIn("supposés", note)


class TestFormats(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def ecrire(self, nom, texte):
        p = self.tmp / nom
        p.write_text(texte, encoding="utf-8")
        return p

    def test_kicad(self):
        imp = lire(GW1 / "GW-1_kicad_nomenclature.csv")
        self.assertTrue(imp.format.startswith("KiCad"))
        l = par_id(imp)
        self.assertIn("C1-C24", l)
        self.assertEqual(int(l["C1-C24"]["quantite"]), 24)
        self.assertEqual(l["C1-C24"]["reference_fabricant"], "GRM155R71C104KA88D")
        self.assertEqual(l["R47"]["monte"], 0)                     # DNP
        self.assertNotIn("TP1-TP3", l)                              # points de test écartés
        self.assertEqual(l["U9"]["designation"], "Coprocesseur Wi-Fi et Bluetooth LE")

    def test_altium(self):
        p = self.ecrire("altium.csv", "Designator,Comment,Footprint,Quantity,Manufacturer 1,Manufacturer Part Number 1\n"
                                      "\"R1, R2\",10k,R0603,2,YAGEO,RC0603FR-0710KL\nU1,STM32F103C8T6,LQFP-48,1,ST,STM32F103C8T6\n")
        imp = lire(p)
        self.assertTrue(imp.format.startswith("Altium"))
        l = par_id(imp)
        self.assertEqual(l["R1-R2"]["fabricant"], "YAGEO")
        self.assertEqual(l["U1"]["reference_fabricant"], "STM32F103C8T6")

    def test_onshape(self):
        p = self.ecrire("onshape.csv", "Item,Quantity,Part number,Name,Description,Material,Mass\n"
                                       "1,1,BX-01,Boîtier,Boîtier injecté,ABS,0.12 kg\n2,4,ISO 7380 M3x8,Vis,,Stainless Steel,0.6 g\n")
        imp = lire(p)
        self.assertEqual(imp.domaine, "M")
        self.assertTrue(imp.format.startswith("Onshape"))
        l = par_id(imp)
        self.assertEqual(l["M01"]["masse_unitaire_g"], 120.0)
        self.assertEqual(l["M02"]["composition"], "Stainless Steel")

    def test_solidworks_et_enrichissement(self):
        prep = preparer([str(GW1 / "GW-1_solidworks_nomenclature.xlsx")])
        self.assertTrue(prep.imports[0].format.startswith("SolidWorks"))
        l = par_id(prep.lignes)
        self.assertEqual(l["M01"]["masse_unitaire_g"], 120.0)
        self.assertEqual(l["M01"]["piece_specifique"], "oui")       # « injecté »
        self.assertEqual(l["M05"]["piece_specifique"], "non")       # vis ISO 7380
        self.assertEqual(l["M05"]["categorie_inventaire"], "Acier inoxydable")
        self.assertEqual(l["M01"]["_trace"]["masse_unitaire_g"][1], "B")

    def test_cyclonedx(self):
        prep = preparer([str(GW1 / "GW-1_sbom.cdx.json")])
        l = {x["paquet"]: x for x in prep.lignes}
        self.assertEqual((l["openssl"]["logiciel_produit"], l["openssl"]["logiciel_version"]), ("openssl", "3.0"))
        self.assertEqual((l["python3.11"]["logiciel_produit"], l["python3.11"]["logiciel_version"]), ("python", "3.11"))
        self.assertEqual(l["requests"]["ecosysteme"], "pypi")
        self.assertEqual(l["esp-idf"]["depot"], "https://github.com/espressif/esp-idf")

    def test_spdx(self):
        doc = {"spdxVersion": "SPDX-2.3", "documentDescribes": ["SPDXRef-app"], "packages": [
            {"SPDXID": "SPDXRef-app", "name": "appli", "versionInfo": "1.0"},
            {"SPDXID": "SPDXRef-1", "name": "lodash", "versionInfo": "4.17.21", "externalRefs": [
                {"referenceCategory": "PACKAGE-MANAGER", "referenceType": "purl",
                 "referenceLocator": "pkg:npm/lodash@4.17.21"}]}]}
        p = self.ecrire("sbom.spdx.json", json.dumps(doc))
        imp = lire(p)
        self.assertEqual(len(imp.lignes), 1)
        self.assertEqual(imp.lignes[0]["ecosysteme"], "npm")

    def test_nomenclature_commune(self):
        imp = lire(EXEMPLES / "nomenclature_exemple.csv")
        self.assertEqual(imp.format, "Nomenclature commune PPC")
        self.assertEqual(len(imp.lignes), 20)

    def test_domaine_impose(self):
        p = self.ecrire("divers.csv", "Article;Libellé;Qté\nA1;Pièce quelconque;2\n")
        imp = lire(f"M={p}")
        self.assertEqual(imp.domaine, "M")


class TestPreparation(unittest.TestCase):
    def test_trois_fichiers_classeur_et_radar(self):
        fichiers = [str(GW1 / n) for n in ("GW-1_kicad_nomenclature.csv", "GW-1_solidworks_nomenclature.xlsx",
                                           "GW-1_sbom.cdx.json")]
        prep = preparer(fichiers, {"nom": "GW-1"})
        self.assertEqual(len(prep.lignes), 85)
        ids = [l["id"] for l in prep.lignes]
        self.assertEqual(len(ids), len(set(ids)))
        champs = {q["champ"] for q in prep.questions if q["priorite"] == 1}
        self.assertIn("date_mise_marche", champs)
        self.assertIn("piece_usure", champs)
        self.assertLess(len(prep.questions), 25)                    # questions regroupées
        sortie = Path(tempfile.mkdtemp()) / "prep.xlsx"
        ecrire(prep, sortie)
        import openpyxl
        wb = openpyxl.load_workbook(sortie)
        for onglet in ("Préparation", "Questions", "Nomenclature", "Sources des valeurs", "Vue radar",
                       "Vue cycle de vie", "Vue cartographie"):
            self.assertIn(onglet, wb.sheetnames)
        lignes = charger_nomenclature(sortie)
        self.assertEqual(len(lignes), 85 - 3)                       # 3 lignes non montées


if __name__ == "__main__":
    unittest.main()


class TestSourcesSuccessives(unittest.TestCase):
    """Une source trouve la pièce sans statut, la suivante donne le statut : le statut est retenu
    dans la nomenclature préparée et le radar n'émet pas d'avertissement pour cette ligne."""

    def test_source_suivante(self):
        from unittest import mock
        from radar_obsolescence import analyse
        from radar_obsolescence.preparation.enrichir import enrichir_en_ligne

        class SansStatut:
            disponible = staticmethod(lambda: True)
            analyser = staticmethod(lambda mpn, cache: {"trouve": True, "fabricant": "F", "statut": "INCONNU"})

        class AvecStatut:
            disponible = staticmethod(lambda: True)
            analyser = staticmethod(lambda mpn, cache: {"trouve": True, "fabricant": "F", "statut": "PRODUCTION"})

        sources = (("A", SansStatut), ("B", AvecStatut))
        with mock.patch.object(analyse, "SOURCES_COMPOSANTS", sources):
            lignes = [{"id": "R1", "domaine": "E", "reference_fabricant": "X1", "_trace": {}}]
            journal = []
            enrichir_en_ligne(lignes, None, journal)
            self.assertEqual(lignes[0]["statut_cycle_vie"], "PRODUCTION")
            self.assertIn("dont 1 avec un statut", journal[-1])

            res = analyse.Resultat(produit=None, lignes=[])
            ligne = mock.Mock(libelle="R1", data={})
            ligne.get = lambda k, d=None: {"reference_fabricant": "X1"}.get(k, d)
            res._cache = None
            statut, preuve, auto = analyse._cycle_vie_composant(ligne, res, "", "")
            self.assertEqual((statut, preuve, auto), ("PRODUCTION", "B", True))
            self.assertEqual(res.avertissements, [])
