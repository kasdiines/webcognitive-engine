"""Tests du découpage en segments. Lancement : python -m unittest discover -s tests -t . -v"""
import json
import tempfile
import unittest
from pathlib import Path

from src.chunking.chunker import chunk_document, run, split_text, stats

PARA = ("Le réseau électrique français doit s'adapter à la hausse de la production solaire. "
        "Les gestionnaires de réseau investissent dans le stockage et dans les lignes à haute tension. ")
TEXT = "\n\n".join(PARA * 3 for _ in range(6))  # plusieurs paragraphes de ~270 caractères


class TestSplitText(unittest.TestCase):
    def test_taille_maximale_respectee(self):
        for a, b, piece in split_text(TEXT, size=500, overlap=100):
            self.assertLessEqual(len(piece), 500)

    def test_aucun_mot_coupe(self):
        mots = set(TEXT.split())
        for _, _, piece in split_text(TEXT, size=300, overlap=60):
            for m in piece.split():
                self.assertIn(m, mots, f"mot coupé : {m!r}")

    def test_chevauchement_present(self):
        chunks = split_text(TEXT, size=300, overlap=80)
        self.assertGreater(len(chunks), 3)
        for (a1, b1, t1), (a2, b2, t2) in zip(chunks, chunks[1:]):
            self.assertLess(a2, b1, "le segment suivant doit commencer avant la fin du précédent")
            commun = TEXT[a2:b1]
            self.assertTrue(len(commun) > 0 and commun.strip() in t1 and commun.strip() in t2)

    def test_chevauchement_nul(self):
        chunks = split_text(TEXT, size=300, overlap=0)
        for (a1, b1, _), (a2, b2, _) in zip(chunks, chunks[1:]):
            self.assertGreaterEqual(a2, b1)

    def test_tout_le_texte_est_couvert(self):
        mots_texte = TEXT.split()
        mots_segments = " ".join(t for _, _, t in split_text(TEXT, size=300, overlap=60)).split()
        self.assertTrue(set(mots_texte) <= set(mots_segments))
        # le premier et le dernier mot du texte sont bien présents
        self.assertEqual(mots_segments[0], mots_texte[0])
        self.assertEqual(mots_segments[-1], mots_texte[-1])

    def test_texte_court_un_seul_segment(self):
        chunks = split_text("Un texte court.", size=500, overlap=100)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0][2], "Un texte court.")

    def test_texte_vide(self):
        self.assertEqual(split_text("", 500, 100), [])
        self.assertEqual(split_text("   \n\n  ", 500, 100), [])

    def test_coupure_de_preference_en_fin_de_paragraphe(self):
        p1 = "Premier paragraphe " * 14  # ~266 caractères
        p2 = "Second paragraphe " * 14
        chunks = split_text(p1.strip() + "\n\n" + p2.strip(), size=400, overlap=50)
        self.assertTrue(chunks[0][2].endswith("paragraphe"))
        self.assertNotIn("Second", chunks[0][2])

    def test_suite_de_caracteres_sans_espace(self):
        chunks = split_text("x" * 1200, size=500, overlap=100)
        self.assertGreaterEqual(len(chunks), 3)
        self.assertTrue(all(len(t) <= 500 for _, _, t in chunks))

    def test_progression_garantie(self):
        # ne doit jamais boucler à l'infini, même avec un grand chevauchement
        chunks = split_text("mot " * 400, size=100, overlap=99)
        self.assertGreater(len(chunks), 1)
        self.assertLess(len(chunks), 2000)

    def test_parametres_invalides(self):
        with self.assertRaises(ValueError):
            split_text("abc", size=100, overlap=100)
        with self.assertRaises(ValueError):
            split_text("abc", size=10, overlap=0)
        with self.assertRaises(ValueError):
            split_text("abc", size=100, overlap=-1)


class TestChunkDocument(unittest.TestCase):
    def test_metadonnees_conservees(self):
        doc = {"doc_id": "abc123", "title": "Titre", "source_file": "x.pdf", "format": "pdf", "language": "fr", "text": TEXT}
        cs = chunk_document(doc, 300, 60)
        self.assertEqual(cs[0].chunk_id, "abc123_0000")
        self.assertEqual(cs[1].chunk_index, 1)
        self.assertTrue(all(c.doc_id == "abc123" and c.source_file == "x.pdf" and c.language == "fr" for c in cs))
        self.assertTrue(all(c.n_chars == len(c.text) for c in cs))
        self.assertTrue(all(TEXT[c.char_start:c.char_end].strip() == c.text for c in cs))


class TestRun(unittest.TestCase):
    def test_bout_en_bout(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "in").mkdir()
            for i in (1, 2):
                doc = {"doc_id": f"d{i}", "title": f"Doc {i}", "source_file": f"d{i}.txt", "format": "txt", "language": "fr", "text": TEXT}
                (tmp / "in" / f"d{i}.json").write_text(json.dumps(doc), encoding="utf-8")
            (tmp / "in" / "manifest.json").write_text("{}", encoding="utf-8")  # doit être ignoré
            out, chunks, per_doc = run(tmp / "in", tmp / "out", 300, 60)
            self.assertTrue(out.exists())
            self.assertEqual(out.name, "chunks_300_60.jsonl")
            self.assertEqual(len(per_doc), 2)
            lines = out.read_text(encoding="utf-8").strip().split("\n")
            self.assertEqual(len(lines), len(chunks))
            self.assertEqual(json.loads(lines[0])["doc_id"], "d1")
            s = stats(chunks)
            self.assertLessEqual(s["max"], 300)

    def test_dossier_vide(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                run(Path(tmp), Path(tmp) / "out", 500, 100)


if __name__ == "__main__":
    unittest.main()
