# -*- coding: utf-8 -*-
"""
Génère data/hdd/commandes/commandes_2026-11.csv (TP7 et TP8, hand-labs optionnels).

Données fictives, graine fixe : le script régénère exactement le même fichier.
Format : id_commande;id_client;date_commande;montant  (une ligne d'en-tête)
  - les identifiants clients sont tirés parmi ceux des fichiers clients du lab ;
  - environ 1,5 % des commandes portent un identifiant inconnu (C9xxxxx) :
    ce sont les « commandes orphelines » que la jointure doit compter et écarter.

    python3 tp/tp7-mapreduce-avance/generer_commandes.py
"""
import glob
import os
import random

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SORTIE = os.path.join(REPO, "data", "hdd", "commandes", "commandes_2026-11.csv")
NB_COMMANDES = 60000
TAUX_ORPHELINES = 0.015


def identifiants_clients():
    ids = set()
    for chemin in glob.glob(os.path.join(REPO, "data", "hdd", "clients", "*.csv")):
        with open(chemin, encoding="utf-8") as f:
            for ligne in f:
                champ = ligne.split(";", 1)[0].strip()
                if len(champ) == 7 and champ.startswith("C") and champ[1:].isdigit():
                    ids.add(champ)
    return sorted(ids)


def main():
    rnd = random.Random(20261129)
    ids = identifiants_clients()
    os.makedirs(os.path.dirname(SORTIE), exist_ok=True)
    with open(SORTIE, "w", encoding="utf-8", newline="\n") as f:
        f.write("id_commande;id_client;date_commande;montant\n")
        for i in range(1, NB_COMMANDES + 1):
            if rnd.random() < TAUX_ORPHELINES:
                client = "C9%05d" % rnd.randint(0, 99999)
            else:
                client = rnd.choice(ids)
            jour = rnd.randint(0, 330)                       # du 1er janvier au 27 novembre 2026
            mois, j = 1, jour
            for m, n in enumerate([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30], start=1):
                if j < n:
                    mois = m
                    break
                j -= n
            montant = round(min(2500.0, rnd.lognormvariate(4.3, 0.8)), 2)
            f.write("K%07d;%s;2026-%02d-%02d;%.2f\n" % (i, client, mois, j + 1, montant))
    print("écrit :", SORTIE, NB_COMMANDES, "commandes")


if __name__ == "__main__":
    main()
