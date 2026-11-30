"""Tests du téléchargement, sans internet (le réseau est remplacé par un faux)."""
import csv
import io
import tempfile
import unittest
from pathlib import Path

from src.ingestion import download


def _docx_bytes():
    import docx

    d = docx.Document()
    d.add_paragraph("Fichier Word natif " * 20)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


ARTICLE = ("<html><head><title>Article test</title></head><body><nav>menu</nav><article><h1>Titre</h1>"
           + "".join(f"<p>Paragraphe numéro {i} sur la transition énergétique et le solaire en France.</p>" for i in range(12))
           + "</article></body></html>").encode("utf-8")

PAGES = {
    "http://x/a.pdf": b"%PDF-1.4 contenu pdf " + b"x" * 300,
    "http://x/page.html": ARTICLE,
    "http://x/natif.docx": _docx_bytes(),
    "http://x/vers-docx": ARTICLE,
    "http://x/vers-txt": ARTICLE,
    "http://x/faux.pdf": b"<html>Acces refuse</html>" + b" " * 300,
}


def fake_fetch(url):
    if url == "http://x/panne":
        raise OSError("connexion refusée")
    return PAGES[url]


class TestDownload(unittest.TestCase):
    def test_telechargement_et_conversions(self):
        rows = [
            ("01", "01_a.pdf", "pdf", "http://x/a.pdf"),
            ("02", "02_page.html", "html", "http://x/page.html"),
            ("03", "03_natif.docx", "docx", "http://x/natif.docx"),
            ("04", "04_conv.docx", "docx", "http://x/vers-docx"),
            ("05", "05_conv.txt", "txt", "http://x/vers-txt"),
            ("06", "06_faux.pdf", "pdf", "http://x/faux.pdf"),
            ("07", "07_panne.pdf", "pdf", "http://x/panne"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            man = tmp / "m.csv"
            with open(man, "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(["id", "fichier", "format_cible", "url"])
                w.writerows(rows)
            out = tmp / "raw"
            rep = {r["id"]: r for r in download.run(man, out, fetch_fn=fake_fetch)}

            self.assertEqual([rep[i]["statut"] for i in ("01", "02", "03", "04", "05")], ["ok"] * 5)
            self.assertEqual(rep["06"]["statut"], "suspect")
            self.assertEqual(rep["07"]["statut"], "erreur")
            self.assertFalse((out / "06_faux.pdf").exists())  # le faux PDF n'est pas enregistré

            import docx

            conv = docx.Document(str(out / "04_conv.docx"))
            self.assertTrue(any("Paragraphe numéro 3" in p.text for p in conv.paragraphs))
            self.assertFalse(any("menu" == p.text for p in conv.paragraphs))
            txt = (out / "05_conv.txt").read_text(encoding="utf-8")
            self.assertIn("Paragraphe numéro 7", txt)
            self.assertTrue(txt.startswith("Titre"))

            # Relance : rien n'est retéléchargé sans --force
            rep2 = {r["id"]: r for r in download.run(man, out, fetch_fn=fake_fetch)}
            self.assertEqual(rep2["01"]["statut"], "existe")
            rep3 = download.run(man, out, only=["01"], force=True, fetch_fn=fake_fetch)
            self.assertEqual(len(rep3), 1)
            self.assertEqual(rep3[0]["statut"], "ok")

    def test_pipeline_lit_les_fichiers_telecharges(self):
        from src.ingestion import pipeline

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            man = tmp / "m.csv"
            with open(man, "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(["id", "fichier", "format_cible", "url"])
                w.writerow(["04", "04_conv.docx", "docx", "http://x/vers-docx"])
                w.writerow(["05", "05_conv.txt", "txt", "http://x/vers-txt"])
                w.writerow(["02", "02_page.html", "html", "http://x/page.html"])
            download.run(man, tmp / "raw", fetch_fn=fake_fetch)
            m = pipeline.run(tmp / "raw", tmp / "out")
            self.assertEqual(m["stats"]["n_documents"], 3)
            self.assertEqual(m["stats"]["n_errors"], 0)


if __name__ == "__main__":
    unittest.main()
