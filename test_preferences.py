import unittest

from preferences import suggestion


class PreferenceTests(unittest.TestCase):
    def test_mixed_requests(self):
        for text in ("Soy vegetariana y hoy quiero una cena japonesa en menos de 20 minutos",
                     "Soy vegetariano. ¿Qué puedo cenar hoy?", "Prefiero la comida vegetariana"):
            self.assertEqual(suggestion(text, "es"), "preset:es:0:0:0:vegetarian")
        self.assertEqual(suggestion("I’m vegetarian and I love Thai food", "en"),
                         "preset:en:0:0:0:thai vegetarian")
        self.assertEqual(suggestion("Sigo una dieta baja en carbohidratos y me gusta la comida italiana", "es"),
                         "preset:es:1:1:0:")
        self.assertEqual(suggestion("Mi cocina favorita es la mexicana", "es"), "preset:es:0:0:0:mexican")

    def test_ingredient(self):
        self.assertEqual(suggestion("Me encanta el salmón", "es"), "preset:es:0:0:0:salmon")
        self.assertIsNone(suggestion("Soy vegetariana y me encanta el pollo", "es"))
        self.assertIsNone(suggestion("I love chicken tonight", "en"))

    def test_no_inference(self):
        for text in ("Hoy quiero algo vegetariano", "Soy vegetariano por hoy", "I am Italian",
                     "Soy mexicana", "Mi amiga es vegetariana", "No soy vegetariana",
                     "I prefer vegetarian meals tonight", "I like Thai food but I love Mexican food",
                     "Tengo alergia al maní", "Soy vegetariano, no lo guardes", "I want Italian food",
                     "If I am vegetarian", "I don't like Mexican food", "I am vegetarian?",
                     "I like pancakes", "I'm vegan", "Soy vegetariana solo por esta semana"):
            with self.subTest(text=text):
                self.assertIsNone(suggestion(text, "es"))
