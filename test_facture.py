import unittest
from datetime import date, timedelta
from facture import Facture, FactureStatus

class TestFacture(unittest.TestCase):
    def test_creation_facture(self):
        f = Facture("F001", "Client A", "a@test.com", 1000.0, date.today())
        self.assertEqual(f.status, FactureStatus.A_ECHEANCE)
        self.assertEqual(f.amount_ttc, 1000.0)

    def test_jours_retard(self):
        today = date.today()
        # Facture due yesterday
        f = Facture("F002", "Client B", "b@test.com", 500.0, today - timedelta(days=1))
        self.assertEqual(f.calculer_jours_retard(), 1)
        
        # Facture due tomorrow
        f2 = Facture("F003", "Client C", "c@test.com", 500.0, today + timedelta(days=1))
        self.assertEqual(f2.calculer_jours_retard(), -1)

    def test_penalites_et_total_du(self):
        today = date.today()
        # Retard de 10 jours, montant 1000, taux 10%
        # Penalites = (1000 * 0.10 * 10) / 365 = 2.739... -> 2.74
        f = Facture("F004", "Client D", "d@test.com", 1000.0, today - timedelta(days=10))
        penalites = f.calculer_penalites()
        self.assertAlmostEqual(penalites, 2.74, places=2)
        
        # Total = 1000 + 2.74 + 40 = 1042.74
        self.assertAlmostEqual(f.obtenir_total_du(), 1042.74, places=2)

    def test_update_status_automatique(self):
        today = date.today()
        
        # 40 jours de retard -> MISE_EN_DEMEURE
        f = Facture("F005", "Client E", "e@test.com", 1000.0, today - timedelta(days=40))
        f.update_status()
        self.assertEqual(f.status, FactureStatus.MISE_EN_DEMEURE)

        # 20 jours de retard -> RELANCE_2
        f2 = Facture("F006", "Client F", "f@test.com", 1000.0, today - timedelta(days=20))
        f2.update_status()
        self.assertEqual(f2.status, FactureStatus.RELANCE_2)

    def test_message_relance(self):
        today = date.today()
        f = Facture("F007", "Client G", "g@test.com", 1000.0, today - timedelta(days=45))
        f.update_status() # Should be MISE_EN_DEMEURE
        msg = f.generer_message_relance()
        self.assertIn("MISE EN DEMEURE", msg)
        self.assertIn("40.0€", msg) # Check indemnité mention

if __name__ == '__main__':
    unittest.main()
