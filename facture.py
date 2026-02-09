from enum import Enum
from datetime import date, datetime, timedelta

class FactureStatus(Enum):
    A_ECHEANCE = "À échéance"
    RELANCE_1 = "Relance 1"
    RELANCE_2 = "Relance 2"
    MISE_EN_DEMEURE = "Mise en demeure"
    SOLDEE = "Soldée"

class Facture:
    INDEMNITE_FORFAITAIRE = 40.0

    def __init__(self, id_facture: str, client_name: str, client_email: str, amount_ttc: float, date_due: date, status: FactureStatus = FactureStatus.A_ECHEANCE):
        self.id_facture = id_facture
        self.client_name = client_name
        self.client_email = client_email
        self.amount_ttc = amount_ttc
        self.date_due = date_due
        self.status = status

    def calculer_jours_retard(self) -> int:
        today = date.today()
        delta = today - self.date_due
        return delta.days

    def calculer_penalites(self, taux_bce: float = 0.10) -> float:
        jours_retard = self.calculer_jours_retard()
        if jours_retard <= 0 or self.status == FactureStatus.SOLDEE:
            return 0.0
        
        # Formule : (Montant TTC * Taux * Jours de retard) / 365
        interets = (self.amount_ttc * taux_bce * jours_retard) / 365
        return round(interets, 2)

    def obtenir_total_du(self) -> float:
        if self.status == FactureStatus.SOLDEE:
            return 0.0
        
        total = self.amount_ttc
        
        # Si en retard, on ajoute les pénalités et l'indemnité forfaitaire (si applicable entre pros)
        # On assume ici que c'est applicable dès qu'il y a retard avéré pour simplifier ou selon status
        # Le prompt dit : l'indemnité est due pour chaque facture en retard.
        # On va l'ajouter si retard > 0 ou status implique retard.
        
        jours_retard = self.calculer_jours_retard()
        if jours_retard > 0:
            total += self.calculer_penalites()
            # L'indemnité forfaitaire est due de plein droit en cas de retard
            total += self.INDEMNITE_FORFAITAIRE
            
        return round(total, 2)

    def update_status(self):
        if self.status == FactureStatus.SOLDEE:
            return

        jours_retard = self.calculer_jours_retard()
        
        # Logique de changement de statut automatique
        if jours_retard > 30:
            self.status = FactureStatus.MISE_EN_DEMEURE
        elif jours_retard > 15:
            self.status = FactureStatus.RELANCE_2
        elif jours_retard > 0:
            self.status = FactureStatus.RELANCE_1
        else:
             self.status = FactureStatus.A_ECHEANCE

    def generer_message_relance(self) -> str:
        total_du = self.obtenir_total_du()
        jours_retard = self.calculer_jours_retard()
        
        if self.status == FactureStatus.RELANCE_1:
            return (
                f"Objet : Rappel facture {self.id_facture}\n\n"
                f"Bonjour {self.client_name},\n\n"
                f"Sauf erreur de notre part, la facture n°{self.id_facture} d'un montant de {self.amount_ttc}€ "
                f"arrivée à échéance le {self.date_due} n'a pas encore été réglée.\n"
                f"Nous vous remercions de bien vouloir procéder à son règlement rapidement.\n\n"
                f"Cordialement."
            )
        elif self.status == FactureStatus.RELANCE_2:
            return (
                f"Objet : Relance facture impayée {self.id_facture}\n\n"
                f"Bonjour {self.client_name},\n\n"
                f"Nous constatons que la facture n°{self.id_facture} est toujours impayée malgré notre précédente relance.\n"
                f"Elle présente aujourd'hui {jours_retard} jours de retard.\n"
                f"Merci de régulariser la situation au plus vite.\n\n"
                f"Cordialement."
            )
        elif self.status == FactureStatus.MISE_EN_DEMEURE:
            penalites = self.calculer_penalites()
            return (
                f"Objet : MISE EN DEMEURE - Facture {self.id_facture}\n\n"
                f"Madame, Monsieur,\n\n"
                f"Malgré nos relances, la facture n°{self.id_facture} reste impayée.\n"
                f"Conformément à la loi, nous appliquons de plein droit les pénalités de retard ({penalites}€) "
                f"ainsi que l'indemnité forfaitaire de recouvrement ({self.INDEMNITE_FORFAITAIRE}€).\n\n"
                f"Détail du solde :\n"
                f" - Principal TTC : {self.amount_ttc}€\n"
                f" - Intérêts de retard : {penalites}€\n"
                f" - Indemnité forfaitaire : {self.INDEMNITE_FORFAITAIRE}€\n"
                f"----------------------------------------\n"
                f"TOTAL À RÉGLER IMMÉDIATEMENT : {total_du}€\n"
                f"----------------------------------------\n\n"
                f"Sans règlement sous 48h, nous transmettrons ce dossier à notre service contentieux."
            )
        elif self.status == FactureStatus.A_ECHEANCE:
            return "La facture n'est pas encore en retard."
        elif self.status == FactureStatus.SOLDEE:
            return "La facture est soldée. Aucun message à envoyer."
        
        return "Statut inconnu."
