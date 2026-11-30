# Données des hand-labs HDD

Données **fictives**, générées par `scripts/generer_donnees_hdd.py` (graine fixe : le script régénère exactement les mêmes fichiers). Montées dans Zeppelin sous `/opt/data/hdd` (lecture seule).

## Clients — `clients/` (TP1, TP4, TP5)

Trois extractions du même jour, une par canal. Séparateur `;`, première ligne = en-tête :

```
id;nom;ville;ca;segment;canal;date_inscription
C000001;Céline Faure;Bordeaux;228.67;particulier;crm;2019-02-25
```

| Champ | Contenu |
|---|---|
| `id` | identifiant client `C` + 6 chiffres ; un même client peut figurer dans plusieurs canaux |
| `nom` | prénom et nom |
| `ville` | ville de résidence (24 villes), saisie libre |
| `ca` | chiffre d'affaires annuel du client **dans ce canal** (euros, point décimal) |
| `segment` | `particulier`, `professionnel`, `entreprise` |
| `canal` | `crm`, `web`, `magasin` |
| `date_inscription` | `aaaa-mm-jj` |

| Fichier | Lignes (en-tête comprise) |
|---|---|
| `crm_2026-11.csv` | 18 887 |
| `web_2026-11.csv` | 9 931 |
| `magasins_2026-11.csv` | 7 894 |

### Anomalies volontaires

| Anomalie | Volume | Traitement attendu |
|---|---|---|
| ligne d'en-tête dans chaque fichier | 3 | ignorée |
| villes saisies en majuscules, minuscules, avec espaces, sans accents | ~6 % des lignes | normalisation : sans accents, espaces réduits, majuscules (`  saint-étienne ` → `SAINT-ETIENNE`) |
| mauvais séparateur (`,`) ou champ manquant | 246 | rejet `FORMAT` |
| ville vide | 268 | rejet `VILLE_ABSENTE` |
| CA illisible (`N/A`, `12,50`, vide) ou négatif | 170 | rejet `CA_INVALIDE` |
| doublons exacts dans l'export CRM | 63 | supprimés avant consolidation |

## Valeurs de référence (`attendus.json`)

| Indicateur | Valeur |
|---|---|
| lignes valides après collecte (TP1, doublons exacts compris) | 36 025 |
| villes après normalisation | 24 |
| clients uniques du référentiel (TP4, TP5) | 24 254 |
| dont présents dans plusieurs canaux | 10 225 |
| CA total du référentiel | 57 982 586,91 € |

## Catalogue — `catalogue/` (TP3)

| Fichier | Format | Contenu |
|---|---|---|
| `produits.csv` | `id;libelle;categorie;prix;quantite;entrepot` | 120 produits (`P0001` = Clavier, 29.90, catégorie `saisie`) |
| `modifications.csv` | `id;famille;colonne;valeur;date_effet` | 65 modifications en 3 vagues (2026-04-01, 2026-07-01, 2026-10-01) ; la date d'effet devient l'horodatage HBase |
| `promos.csv` | `id;promo` | 15 produits en promotion (colonne `info:promo`) |

Cas d'école : `P0001` passe de 29.90 à 28.90 puis 27.90 (exactement 3 versions) ; `P0007` change aux 3 vagues (4 valeurs, seules les 3 plus récentes restent lisibles avec `VERSIONS => 3`).

## Commandes — `commandes/` (TP7 optionnel)

`commandes_2026-11.csv` : 60 000 commandes passées du 1er janvier au 27 novembre 2026, générées par `tp/tp7-mapreduce-avance/generer_commandes.py` (graine fixe, identifiants clients tirés des fichiers `clients/`). Séparateur `;`, première ligne = en-tête :

```
id_commande;id_client;date_commande;montant
K0000001;C026971;2026-06-01;44.06
```

| Champ | Contenu |
|---|---|
| `id_commande` | `K` + 7 chiffres |
| `id_client` | identifiant du référentiel client ; **1,5 %** des commandes visent un client inconnu (commandes orphelines de la jointure) |
| `date_commande` | `aaaa-mm-jj` |
| `montant` | euros, point décimal (distribution log-normale, plafonnée à 2 500) |

## Valeurs de référence des hand-labs optionnels (`attendus_optionnels.json`)

Fichier écrit à la main à partir des corrigés (il n'est pas régénéré par `scripts/generer_donnees_hdd.py`) : à mettre à jour si les données ou les règles changent.

| TP | Indicateur | Valeur |
|---|---|---|
| TP6 | fichiers déposés / octets / blocs du fichier concaténé (blocs de 1 Mio) | 3 / 2 411 317 / 3 |
| TP7 | commandes / mois couverts | 60 000 / 11 |
| TP7 | clients joints / sans commande / commandes orphelines | 22 092 / 2 162 / 1 417 |
| TP9 | lignes de `clients_propres` / clients uniques (règles Hive simplifiées) | 36 142 / 24 296 |
| TP9 | lignes du jeu de mesure des formats (× 20) | 722 840 |
| TP9 | clients de la table ACID après `DELETE`, `UPDATE` et `MERGE` | 24 295 |
| TP10 | produits chargés / régions | 100 000 / 4 |
| TP11 | clients au premier chargement / incrémentaux / total, partitions JDBC | 200 000 / 1 500 / 201 500, 4 |

Les produits du TP10 sont générés dans le notebook (`tp/tp10-hbase-bulkload/generer_produits.sh`) ; la base source du TP11 est créée au premier démarrage du service `crm-db` par `tp/tp11-spark-jdbc/initdb/01_crm.sql`.
