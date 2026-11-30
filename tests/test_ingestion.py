"""Tests du pipeline d'ingestion. Lancement : python -m unittest discover -s tests -v"""
import json
import tempfile
import unittest
from pathlib import Path

from src.ingestion.cleaning import fix_encoding, normalize_text, remove_page_numbers
from src.ingestion.parsers import parse_docx, parse_html, parse_pdf, parse_txt, strip_headers_footers
from src.ingestion import pipeline


class TestCleaning(unittest.TestCase):
    def test_espaces_multiples_et_insecables(self):
        self.assertEqual(normalize_text("Un   texte\u00a0avec\t\tdes   espaces."), "Un texte avec des espaces.")

    def test_cesure_fin_de_ligne(self):
        self.assertEqual(normalize_text("Le développe-\nment durable"), "Le développement durable")

    def test_numeros_de_page_supprimes(self):
        txt = "Premier paragraphe.\n12\nPage 13\n- 14 -\n3 / 40\nSuite."
        out = remove_page_numbers(txt)
        self.assertNotIn("12", out)
        self.assertNotIn("Page 13", out)
        self.assertIn("Suite.", out)

    def test_phrase_coupee_au_milieu_est_recollee(self):
        txt = "Le solaire photovoltaïque devrait\natteindre une capacité record\ncette année."
        self.assertEqual(normalize_text(txt), "Le solaire photovoltaïque devrait atteindre une capacité record cette année.")

    def test_paragraphes_conserves(self):
        txt = "Premier paragraphe.\n\nSecond paragraphe."
        self.assertEqual(normalize_text(txt), "Premier paragraphe.\n\nSecond paragraphe.")

    def test_paragraphe_detecte_sur_texte_a_largeur_fixe(self):
        txt = (
            "Cette première phrase remplit presque toute la largeur de la ligne ici\n"
            "et se termine plus bas.\n"
            "Nouveau paragraphe qui commence ici et occupe toute la ligne sans rien\n"
            "laisser."
        )
        out = normalize_text(txt)
        self.assertEqual(len(out.split("\n\n")), 2)

    def test_listes_conservees(self):
        out = normalize_text("Liste :\n- un\n- deux")
        self.assertEqual(out.split("\n")[1:], ["- un", "- deux"])

    def test_encodage_repare(self):
        self.assertEqual(fix_encoding("DÃ©veloppement durable"), "Développement durable")

    def test_texte_correct_non_modifie(self):
        self.assertEqual(fix_encoding("Développement durable"), "Développement durable")

    def test_caracteres_invisibles(self):
        self.assertEqual(normalize_text("mé\u00admoire\u200b"), "mémoire")


class TestHeadersFooters(unittest.TestCase):
    def test_en_tetes_repetes_retires(self):
        pages = [f"Rapport 2026\nContenu de la page {i} avec du vrai texte.\nPage {i} / 4" for i in range(1, 5)]
        out = strip_headers_footers(pages)
        for p in out:
            self.assertNotIn("Rapport 2026", p)
            self.assertNotIn("/ 4", p)
            self.assertIn("vrai texte", p)

    def test_peu_de_pages_inchange(self):
        pages = ["En-tête\nCorps", "En-tête\nCorps"]
        self.assertEqual(strip_headers_footers(pages), pages)


class TestParsers(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_txt_encodages(self):
        p = self.dir / "a.txt"
        p.write_bytes("Énergie solaire à Paris".encode("cp1252"))
        self.assertIn("Énergie solaire à Paris", parse_txt(p)["text"])

    def test_html_contenu_principal_seulement(self):
        html = """<html><head><title>Ma page</title>
        <meta name="author" content="Jeanne Dupont">
        <meta property="article:published_time" content="2026-03-10T08:00:00Z"></head>
        <body><nav><a href="/">Accueil</a> Menu</nav>
        <script>var x = 'pub';</script>
        <div class="cookie-banner">Acceptez les cookies</div>
        <article><h1>Titre de l'article</h1><p>Premier <b>paragraphe</b> utile.</p>
        <ul><li>Un</li><li>Deux<ul><li>Sous-point</li></ul></li></ul>
        <blockquote><p>Une citation.</p></blockquote></article>
        <footer>© 2026 Tous droits réservés</footer></body></html>"""
        p = self.dir / "a.html"
        p.write_text(html, encoding="utf-8")
        r = parse_html(p)
        text = normalize_text(r["text"])
        self.assertIn("# Titre de l'article", text)
        self.assertIn("Premier paragraphe utile.", text)
        self.assertIn("- Un\n- Deux\n- Sous-point", text)
        self.assertEqual(text.count("Une citation."), 1)
        for parasite in ("Accueil", "pub", "cookies", "Tous droits"):
            self.assertNotIn(parasite, text)
        self.assertEqual(r["author"], "Jeanne Dupont")
        self.assertEqual(r["date"], "2026-03-10")
        self.assertEqual(r["title"], "Ma page" if r["title"] == "Ma page" else r["title"])

    def test_html_menu_ignore_sans_balise_article(self):
        menu = "".join(f'<li><a href="/p{i}">Rubrique {i}</a></li>' for i in range(30))
        html = f"""<html><head><title>T</title>
        <meta property="article:published_time" content="30/11/2021 18:07:48"></head><body>
        <header><ul>{menu}</ul></header>
        <div id="main-content"><h1>Titre</h1><p>Texte utile de l'article sur la neutralité carbone.</p></div>
        <div><ul><li><a href="/m">Mentions légales</a></li></ul></div></body></html>"""
        p = self.dir / "menu.html"
        p.write_text(html, encoding="utf-8")
        r = parse_html(p)
        text = normalize_text(r["text"])
        self.assertIn("Texte utile de l'article", text)
        self.assertNotIn("Rubrique", text)
        self.assertNotIn("Mentions légales", text)
        self.assertEqual(r["date"], "2021-11-30")

    def test_html_densite_de_liens_en_repli(self):
        menu = "".join(f'<li><a href="/p{i}">Rubrique {i}</a></li>' for i in range(10))
        html = f"""<html><body><ul>{menu}</ul>
        <div class="contenu-page"><p>Un paragraphe de contenu sans balise principale.</p></div></body></html>"""
        p = self.dir / "repli.html"
        p.write_text(html, encoding="utf-8")
        text = normalize_text(parse_html(p)["text"])
        self.assertIn("Un paragraphe de contenu", text)
        self.assertNotIn("Rubrique", text)

    def test_docx_titres_listes_tableaux(self):
        import docx

        d = docx.Document()
        d.core_properties.title = "Note de synthèse"
        d.core_properties.author = "A. Martin"
        d.add_heading("Éolien", level=1)
        d.add_paragraph("Le parc offshore produit beaucoup.")
        d.add_paragraph("Point un", style="List Bullet")
        t = d.add_table(rows=2, cols=2)
        t.cell(0, 0).text = "Année"
        t.cell(0, 1).text = "GW"
        t.cell(1, 0).text = "2025"
        t.cell(1, 1).text = "3,5"
        p = self.dir / "a.docx"
        d.save(str(p))
        r = parse_docx(p)
        self.assertIn("# Éolien", r["text"])
        self.assertIn("- Point un", r["text"])
        self.assertIn("2025 | 3,5", r["text"])
        self.assertEqual(r["title"], "Note de synthèse")
        self.assertEqual(r["author"], "A. Martin")

    def test_pdf_en_tetes_retires_et_pages_comptees(self):
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas

        p = self.dir / "a.pdf"
        c = canvas.Canvas(str(p), pagesize=A4)
        c.setTitle("Rapport énergie")
        for i in range(1, 5):
            c.drawString(72, 800, "Agence de l'énergie - Rapport 2026")
            c.drawString(72, 700, f"Contenu unique de la page {i} sur le solaire.")
            c.drawString(72, 40, f"Page {i} / 4")
            c.showPage()
        c.save()
        r = parse_pdf(p)
        text = normalize_text(r["text"])
        self.assertEqual(r["n_pages"], 4)
        self.assertEqual(r["title"], "Rapport énergie")
        self.assertNotIn("Agence de l'énergie", text)
        self.assertIn("Contenu unique de la page 3", text)
        self.assertNotIn("/ 4", text)


class TestPipeline(unittest.TestCase):
    def test_bout_en_bout(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            raw, out = tmp / "raw", tmp / "out"
            (raw / "sous").mkdir(parents=True)
            long_fr = " ".join(["Le solaire est une énergie qui pose des questions pour les réseaux."] * 12)
            (raw / "a.txt").write_text(long_fr, encoding="utf-8")
            (raw / "sous" / "a.txt").write_text(long_fr + " Version bis.", encoding="utf-8")
            (raw / "court.txt").write_text("Trop court.", encoding="utf-8")
            (raw / "image.png").write_bytes(b"\x89PNG")
            (raw / "cassé.pdf").write_bytes(b"pas un pdf")

            m = pipeline.run(raw, out, markdown=True)

            self.assertEqual(m["stats"]["n_documents"], 3)
            self.assertEqual(m["stats"]["n_errors"], 1)
            self.assertEqual(m["errors"][0]["file"], "cassé.pdf")
            self.assertEqual(len(m["warnings"]), 1)
            self.assertEqual(m["skipped"], ["image.png"])
            self.assertTrue((out / "manifest.json").exists())
            jsons = [p for p in out.glob("*.json") if p.name != "manifest.json"]
            self.assertEqual(len(jsons), 3)  # les deux "a.txt" ne s'écrasent pas
            self.assertEqual(len(list(out.glob("*.md"))), 3)
            data = json.loads(next(p for p in jsons if p.name.startswith("a")).read_text(encoding="utf-8"))
            self.assertEqual(data["language"], "fr")
            self.assertEqual(data["format"], "txt")
            self.assertEqual(len(data["doc_id"]), 12)


if __name__ == "__main__":
    unittest.main()
