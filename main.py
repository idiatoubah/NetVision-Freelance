from datetime import date, timedelta
from facture import Facture, FactureStatus
from collections import Counter
import sys

def init_factures():
    today = date.today()
    factures = []

    # 1. Facture payée (Statut manuel car payée)
    f1 = Facture("F001", "Client Payeur", "payeur@test.com", 1200.0, today - timedelta(days=10))
    f1.status = FactureStatus.SOLDEE
    factures.append(f1)

    # 2. Facture non échue (Pas de statut forcé, la logique le fera)
    f2 = Facture("F002", "Client Futur", "futur@test.com", 2500.0, today + timedelta(days=15))
    factures.append(f2)

    # 3. Relance 1 (3 jours de retard) -> Devrait devenir RELANCE_1
    f3 = Facture("F003", "Client Oubli", "oubli@test.com", 800.0, today - timedelta(days=3))
    factures.append(f3)

    # 4. Relance 2 (20 jours de retard) -> Devrait devenir RELANCE_2
    f4 = Facture("F004", "Client Retardataire", "retard@test.com", 1500.0, today - timedelta(days=20))
    factures.append(f4)

    # 5. Mise en demeure (45 jours de retard) -> Devrait devenir MISE_EN_DEMEURE
    f5 = Facture("F005", "Client MauvaisPayeur", "mauvais@test.com", 5000.0, today - timedelta(days=45))
    factures.append(f5)

    # Ajout de factures supplementaires pour tester "Alerte Client à Risque"
    # Client MauvaisPayeur a dejà F005 en retard. Ajoutons en 2 autres.
    f6 = Facture("F006", "Client MauvaisPayeur", "mauvais@test.com", 200.0, today - timedelta(days=40))
    factures.append(f6)
    f7 = Facture("F007", "Client MauvaisPayeur", "mauvais@test.com", 300.0, today - timedelta(days=10))
    factures.append(f7)

    # Mise a jour proactive de TOUS les statuts
    print("Initialisation du système... Analyse proactive des factures en cours...")
    for f in factures:
        f.update_status()
    print("Analyse terminée.\n")

    return factures

def afficher_dashboard(factures):
    total_paye = sum(f.amount_ttc for f in factures if f.status == FactureStatus.SOLDEE)
    total_impaye = sum(f.obtenir_total_du() for f in factures if f.status != FactureStatus.SOLDEE)
    nb_actions = sum(1 for f in factures if f.status in [FactureStatus.RELANCE_1, FactureStatus.RELANCE_2, FactureStatus.MISE_EN_DEMEURE])
    
    # Detéction clients à risques (> 2 factures en retard non soldées)
    impayes_par_client = Counter()
    for f in factures:
        if f.status != FactureStatus.SOLDEE and f.calculer_jours_retard() > 0:
            impayes_par_client[f.client_name] += 1
            
    clients_a_risque = [client for client, count in impayes_par_client.items() if count > 2]

    print("\n" + "="*60)
    print(f" TABLEAU DE BORD FINANCIER DÉCISIONNEL")
    print("="*60)
    print(f" [+] Total Déjà Perçu       : {total_paye:,.2f} €")
    print(f" [!] Total Restant à Percevoir (avec pénalités) : {total_impaye:,.2f} €")
    print(f" [!] Actions de Relance Nécessaires : {nb_actions}")
    
    if clients_a_risque:
        print("\n [!!!] ALERTE CLIENTS À RISQUE (Profil à surveiller) [!!!]")
        for client in clients_a_risque:
            print(f"   -> {client} ({impayes_par_client[client]} factures en retard)")
    else:
        print("\n [OK] Aucun client à risque critique identifié.")
        
    print("="*60 + "\n")

def afficher_liste_trie(factures):
    # Tri par priorité : Mise en demeure > Relance 2 > Relance 1 > A échéance > Soldée
    priorite = {
        FactureStatus.MISE_EN_DEMEURE: 0,
        FactureStatus.RELANCE_2: 1,
        FactureStatus.RELANCE_1: 2,
        FactureStatus.A_ECHEANCE: 3,
        FactureStatus.SOLDEE: 4
    }
    
    factures_tries = sorted(factures, key=lambda x: priorite.get(x.status, 99))
    
    print(f"{'ID':<10} | {'Client':<25} | {'Montant':<10} | {'Retard':<8} | {'Statut'}")
    print("-" * 90)
    
    for f in factures_tries:
        retard = f.calculer_jours_retard()
        if retard > 0 and f.status != FactureStatus.SOLDEE:
            jours_str = f"{retard}j"
        else:
            jours_str = "-"
            
        indicateur = "[ ]"
        if f.status == FactureStatus.MISE_EN_DEMEURE:
            indicateur = "[!!!]"
        elif f.status in [FactureStatus.RELANCE_1, FactureStatus.RELANCE_2]:
            indicateur = "[!]"
        elif f.status == FactureStatus.SOLDEE:
            indicateur = "[OK]"
            
        print(f"{f.id_facture:<10} | {f.client_name:<25} | {f.amount_ttc:<10} | {jours_str:<8} | {indicateur} {f.status.value}")

def main():
    factures = init_factures()
    
    while True:
        try:
            afficher_dashboard(factures)
            afficher_liste_trie(factures)
            
            print("\nOptions:")
            print("Entrez l'ID d'une facture pour générer le message de relance")
            print("ou 'q' pour quitter.")
            
            choix = input("\nVotre choix > ").strip()
            
            if choix.lower() == 'q':
                break
            
            facture_trouvee = next((f for f in factures if f.id_facture == choix), None)
            
            if facture_trouvee:
                print("\n" + "-"*40)
                print(" MESSAGE GÉNÉRÉ :")
                print("-"*40)
                print(facture_trouvee.generer_message_relance())
                print("-"*40)
                input("\nAppuyez sur Entrée pour continuer...")
            else:
                print("\n[Erreur] Facture non trouvée.")
                
        except KeyboardInterrupt:
            break

if __name__ == "__main__":
    main()
