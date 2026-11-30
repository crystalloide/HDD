# Correspondance programme ORSYS HDD ↔ support de cours ↔ hand-labs

Formation **HDD « Hadoop, développement »** — cours pratique, 3 jours (21 h), 30 % cours / 70 % travaux pratiques.
Numéros de diapositives : support `Support_HDD_Hadoop_developpement_-_ORSYS_-_v2.2.pptx` (250 diapositives), dans l'ordre de l'horogramme `Horogramme_HDD_sur_3_jours_-_V2.2.xlsx`.

## Chapitres du support ↔ modules du programme

Le support suit l'ordre de l'horogramme en 7 chapitres ; le programme ORSYS est découpé en 4 modules.

| Chapitre du support v2.2 | Diapositives | Jour | Module du programme ORSYS |
|---|---|---|---|
| Introduction, environnement des labs | 1 à 12 | J1 | — |
| 1. Présentation globale d'Hadoop | 13 à 62 | J1 | 1. Le big data · 2. Collecte de données (flux, formats, RGPD) |
| 2. Stockage sur HDFS | 63 à 106 | J1 | 4. Le stockage des données sur HDFS · 2. Collecte de données (transferts vers Hadoop) |
| 3. MapReduce, Tez et YARN | 107 à 150 | J2 | 2. Collecte de données et application de MapReduce |
| 4. Stockage avec HBase | 151 à 198 | J2, J3 | 3. Le stockage des données avec HBase |
| 5. Consoles Hue et Zeppelin | 199 à 203 | J3 | 4. Le stockage des données sur HDFS (console de visualisation) |
| 6. Pig, Hive et Impala | 204 à 227 | J3 | 4. Le stockage des données sur HDFS (Pig, Hive) |
| 7. Écosystème Spark | 228 à 245 | J3 | *(prolongement)* |
| Synthèse, évolutions, ressources, évaluation | 246 à 250 | J3 | — |

## Travaux pratiques du programme ↔ hand-labs

| Travaux pratiques du programme | Diapositives | Hand-lab | Notebook Zeppelin |
|---|---|---|---|
| Démonstration : usage d'Hadoop | 46, 47 | démonstration formateur | `0 - Demarrage / 00 - Prise en main et demonstration Hadoop` |
| Gérer la collecte d'informations clientèles par MapReduce · Développement d'une tâche basée sur MapReduce | 125 à 127 | **TP1** | `TP1 - Collecte clients et taches MapReduce` |
| Configuration de l'implémentation YARN | 148, 149 | **TP2** | `TP2 - Configuration de l implementation YARN` |
| Gérer les modifications d'un catalogue de données | 174 à 176, 196, 197 | **TP3** | `TP3 - HBase - Gerer les modifications d un catalogue` |
| Administrer un référentiel client partagé sur Hadoop (partie HDFS) | 95, 96 | **TP4** étapes 1 à 4 | `TP4 - Referentiel client partage - Pig Hive Java et console` |
| Administrer un référentiel client partagé · Utilisation de la console de visualisation | 211, 225, 226 | **TP4** étapes 5 à 7 (Pig, Hive, Java) | *même notebook* |
| *(prolongement)* même référentiel avec Spark et Spark SQL | 243, 244 | **TP5** | `TP5 - Referentiel client partage - Spark Spark SQL et console` |

Le TP5 prolonge le chapitre 6 avec Spark, en cohérence avec la consigne des hand-labs (notebooks Zeppelin, Hue, Hive, Impala, Spark, Spark SQL). Selon le rythme du groupe, il peut être proposé en autonomie ou en démonstration.

## Hand-labs optionnels ↔ points du programme

Hors horogramme de base : pour les groupes en avance ou le travail en autonomie. Ils couvrent des points du programme traités en cours sans TP dédié.

| Point du programme | Diapositives | Hand-lab | Notebook Zeppelin | Durée |
|---|---|---|---|---|
| L'API HDFS Java | 84 à 86 (et 90, 91 pour les droits) | **TP6** | `TP6 - Optionnel - API HDFS Java` | 45 min |
| Développer des algorithmes parallèles efficaces avec MapReduce | 128 à 131 | **TP7** | `TP7 - Optionnel - Algorithmes MapReduce avances` | 1 h 15 |
| Graphe des tâches à base de MapReduce | 135 à 137 | **TP8** | `TP8 - Optionnel - Chainage de jobs et DAG Airflow` | 45 min |
| Formats de fichiers · requêtage avec Hive | 54 à 59, 215, 220 | **TP9** | `TP9 - Optionnel - Formats compression ACID et Iceberg` | 1 h 15 |
| Application de Hadoop database au sein d'un workflow · Hive/Pig et HCatalog avec HBase | 168, 188, 190, 191 | **TP10** | `TP10 - Optionnel - HBase chargement massif et SQL` | 45 min |
| Transfert de données depuis un système de persistance dans Hadoop | 100, 101 | **TP11** | `TP11 - Optionnel - Alimenter HDFS depuis une base avec Spark JDBC` | 30 min |

## Étapes des TP ↔ diapositives

| TP | Étape | Notions du support | Diapositives |
|---|---|---|---|
| TP1 | Collecter | commandes HDFS, blocs | 80, 81 |
| TP1 | Développer | Mapper, Reducer, driver, `Tool` / `ToolRunner` | 116, 117, 118 |
| TP1 | Contrôler la collecte | types `Writable`, formats d'entrée, compteurs, job map seul | 113, 114, 119, 120 |
| TP1 | Optimiser | Combiner, Partitioner | 122 |
| TP1 | Bonus SQL | tables externes Hive | 214 |
| TP2 | Observer, mesurer, ajuster | architecture et configuration YARN, calcul des conteneurs | 141, 143, 144 |
| TP2 | Partager, vérifier | Capacity Scheduler, files, commandes YARN | 145, 146 |
| TP3 | Créer, écrire, lire | modèle de données, shell HBase | 159, 172, 173 |
| TP3 | Charger, historiser, sécuriser | API Java HBase, versions datées, `checkAndMutate` | 179, 180, 181, 185 |
| TP3 | Exposer | HBase et Hive, SQL sur HBase, HCatalog | 190, 191, 192 |
| TP4 | Organiser, partager, protéger, contrôler | réplication, partage, droits, ACL, quotas, instantanés | 76, 90, 91, 92 |
| TP4 | Transformer | Pig Latin, UDF (Pig appelle Java), PigServer (Java pilote Pig) | 205 à 211 |
| TP4 | Interroger | Hive : tables, partitions, formats, metastore ; JDBC ; Impala | 212 à 218, 221, 222 |
| TP4 | Visualiser | consoles Hue et Zeppelin | 200 à 202 |
| TP5 | Construire, partager | DataFrames, Spark SQL, Parquet partitionné, catalogue partagé, `spark-submit` | 229 à 238, 240, 241 |
| TP6 | Déposer, inspecter, protéger | `FileSystem`, blocs et emplacements, `globStatus`, droits et ACL par l'API | 84, 85, 86, 91 |
| TP7 | Moyenne, jointure, top N | `Writable` personnalisé, combiner, jointure côté reduce, tri secondaire, shuffle | 128, 129, 130, 131, 132 |
| TP8 | Chaîner, ordonnancer | graphe de jobs, `JobControl`, idempotence, DAG Airflow | 135, 136, 137 |
| TP9 | Comparer, modifier, remonter le temps | formats et compression, tables transactionnelles, compaction, Iceberg | 54, 57, 58, 59, 215, 220 |
| TP10 | Pré-découper, charger, interroger | pré-découpage, `ImportTsv` et bulk load, `HBaseStorageHandler` | 168, 188, 190, 191 |
| TP11 | Extraire, rafraîchir | transfert depuis une base relationnelle, lecture JDBC partitionnée, capture des changements | 100, 101 |
