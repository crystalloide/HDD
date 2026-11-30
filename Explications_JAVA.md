# Explications ligne à ligne des programmes Java du dépôt HDD

33 fichiers `.java`, chacun accompagné d'un `.md` de même nom placé dans le même dossier.

## `impala/patch`

| Fichier | En bref |
|---|---|
| [`AtelierAccessType.java`](impala/patch/AtelierAccessType.md) | Classe d'aide qui recalcule le « type d'accès » d'une table Hive quand le metastore Apache Hive 4 ne le fournit pas (correctif IMPALA-10792). |
| [`AtelierAccessTypeSelfTest.java`](impala/patch/AtelierAccessTypeSelfTest.md) | Auto-test exécuté pendant le build de l'image impalad : vérifie `AtelierAccessType` contre la vraie classe `Table` de l'image, puis (option `--shim`) que `MetastoreShim` patché lui délègue bien. |
| [`PatchMetastoreShim.java`](impala/patch/PatchMetastoreShim.md) | Outil de build qui réécrit, avec Javassist, le corps de deux méthodes de `MetastoreShim` pour qu'elles délèguent à `AtelierAccessType`. |

## `tp1-mapreduce`

| Fichier | En bref |
|---|---|
| [`CaParVille.java`](tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/CaParVille.md) | Job MapReduce complet (mapper + combiner + reducer) qui calcule le chiffre d'affaires cumulé par ville. |
| [`ClientsMapper.java`](tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/ClientsMapper.md) | Mapper du job « nombre de clients par ville » : émet `(ville, 1)` pour chaque ligne client. |
| [`ClientsParVille.java`](tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/ClientsParVille.md) | Driver du job « nombre de clients par ville » ; le combiner et le nombre de reducers se règlent par options `-D`. |
| [`ClientsReducer.java`](tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/ClientsReducer.md) | Reducer (et combiner) qui additionne les 1 émis par `ClientsMapper` pour obtenir le nombre de clients par ville. |
| [`CollecteClients.java`](tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/CollecteClients.md) | Driver du job de collecte « map seul » : nettoie les fichiers clients bruts et sépare les lignes rejetées grâce à `MultipleOutputs`. |
| [`CollecteMapper.java`](tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/CollecteMapper.md) | Mapper de collecte : contrôle chaque ligne client, la normalise, et envoie les lignes invalides vers la sortie nommée `rejets` avec leur motif. |
| [`Resultats.java`](tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/Resultats.md) | Classe utilitaire qui affiche l'identifiant, l'état et les compteurs principaux d'un job, sous forme de lignes faciles à filtrer avec `grep`. |
| [`Villes.java`](tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/Villes.md) | Règle unique de normalisation des noms de ville (sans accents, espaces nettoyés, majuscules), partagée par tout le lab. |

## `tp3-hbase`

| Fichier | En bref |
|---|---|
| [`AppliqueModifications.java`](tp/tp3-hbase/src/main/java/fr/orsys/hdd/tp3/AppliqueModifications.md) | Applique un fichier de modifications datées au catalogue : chaque `Put` porte l'horodatage de sa date d'effet et crée une nouvelle version de la cellule. |
| [`Catalogue.java`](tp/tp3-hbase/src/main/java/fr/orsys/hdd/tp3/Catalogue.md) | Constantes partagées par les programmes HBase du TP3 (table, familles, colonne prix) et conversion d'une date en horodatage HBase. |
| [`ChargeCatalogue.java`](tp/tp3-hbase/src/main/java/fr/orsys/hdd/tp3/ChargeCatalogue.md) | Charge le fichier produits dans la table `catalogue` par lots de `Put`, toutes les cellules étant datées du 2026-01-01. |
| [`CreerCatalogue.java`](tp/tp3-hbase/src/main/java/fr/orsys/hdd/tp3/CreerCatalogue.md) | Crée la table HBase `catalogue` en Java (API à builders), équivalent de la commande du shell HBase. |
| [`HistoriquePrix.java`](tp/tp3-hbase/src/main/java/fr/orsys/hdd/tp3/HistoriquePrix.md) | Affiche les N dernières versions de la cellule `info:prix` d'un produit, avec leur date. |
| [`MajConditionnelle.java`](tp/tp3-hbase/src/main/java/fr/orsys/hdd/tp3/MajConditionnelle.md) | Mise à jour conditionnelle (compare-and-set) d'un prix : le nouveau prix n'est écrit que si le prix courant vaut encore la valeur attendue. |

## `tp4-pig-hive`

| Fichier | En bref |
|---|---|
| [`NormaliseVille.java`](tp/tp4-pig-hive/src/main/java/fr/orsys/hdd/tp4/NormaliseVille.md) | UDF Pig (fonction Java appelée depuis un script Pig Latin) qui normalise un nom de ville. |
| [`ReferentielJdbc.java`](tp/tp4-pig-hive/src/main/java/fr/orsys/hdd/tp4/ReferentielJdbc.md) | Client JDBC qui interroge le référentiel clients via HiveServer2 ou via Impala, avec le même pilote et la même requête, et mesure la durée. |
| [`ReferentielPigServer.java`](tp/tp4-pig-hive/src/main/java/fr/orsys/hdd/tp4/ReferentielPigServer.md) | Pig « embarqué » : un programme Java enchaîne des instructions Pig Latin via `PigServer`, qui les compile en jobs MapReduce sur YARN. |

## `tp6-hdfs-api`

| Fichier | En bref |
|---|---|
| [`DepotHdfs.java`](tp/tp6-hdfs-api/src/main/java/fr/orsys/hdd/tp6/DepotHdfs.md) | TP6 étape 1 — écrire dans HDFS avec l'API `FileSystem` : copie de fichiers, création d'un fichier découpé en blocs de 1 Mio, écriture puis relecture d'un manifeste. |
| [`DroitsHdfs.java`](tp/tp6-hdfs-api/src/main/java/fr/orsys/hdd/tp6/DroitsHdfs.md) | TP6 étape 3 — droits POSIX et ACL HDFS par programme, puis test d'accès sous trois identités avec `UserGroupInformation.doAs`. |
| [`InspecteurHdfs.java`](tp/tp6-hdfs-api/src/main/java/fr/orsys/hdd/tp6/InspecteurHdfs.md) | TP6 étape 2 — lire les métadonnées HDFS : parcours récursif, emplacement des blocs, résumé d'arborescence et filtrage par motif glob. |

## `tp7-mapreduce-avance`

| Fichier | En bref |
|---|---|
| [`JointureClientsCommandes.java`](tp/tp7-mapreduce-avance/src/main/java/fr/orsys/hdd/tp7/JointureClientsCommandes.md) | Jointure côté reduce entre les clients (sortie de la collecte du TP1) et les commandes, avec `MultipleInputs` et des valeurs étiquetées. |
| [`PanierMoyen.java`](tp/tp7-mapreduce-avance/src/main/java/fr/orsys/hdd/tp7/PanierMoyen.md) | Calcule le panier moyen par mois, avec trois variantes de combiner (juste, faux, aucun) pour montrer pourquoi on ne combine pas une moyenne naïvement. |
| [`Resultats.java`](tp/tp7-mapreduce-avance/src/main/java/fr/orsys/hdd/tp7/Resultats.md) | Copie, dans le paquetage `tp7`, de la classe utilitaire du TP1 : affiche l'identifiant, l'état et les compteurs principaux d'un job sous forme de lignes `HDD_…` faciles à filtrer. |
| [`SommeNombreWritable.java`](tp/tp7-mapreduce-avance/src/main/java/fr/orsys/hdd/tp7/SommeNombreWritable.md) | Type de valeur Hadoop composite `(somme, nombre)` : il rend le calcul d'une moyenne compatible avec un combiner. |
| [`TopClientsParVille.java`](tp/tp7-mapreduce-avance/src/main/java/fr/orsys/hdd/tp7/TopClientsParVille.md) | Tri secondaire : les N clients au plus gros montant de commandes dans chaque ville, grâce à une clé composite, un partitionneur et un comparateur de regroupement. |
| [`VilleMontantWritable.java`](tp/tp7-mapreduce-avance/src/main/java/fr/orsys/hdd/tp7/VilleMontantWritable.md) | Clé composite `(ville, montant)` du tri secondaire : ordre naturel par ville croissante puis montant décroissant. |

## `tp8-chainage`

| Fichier | En bref |
|---|---|
| [`ChaineReferentiel.java`](tp/tp8-chainage/src/main/java/fr/orsys/hdd/tp8/ChaineReferentiel.md) | Enchaîne les trois jobs du TP1 sous forme de graphe (DAG) piloté par `JobControl`, avec des étapes idempotentes (sortie `_SUCCESS` = étape déjà faite). |

## `tp9-formats-acid-iceberg`

| Fichier | En bref |
|---|---|
| [`MesureFormats.java`](tp/tp9-formats-acid-iceberg/src/main/java/fr/orsys/hdd/tp9/MesureFormats.md) | Mesure par JDBC la durée de deux requêtes sur quatre tables Hive de même contenu (texte, texte gzip, ORC Zstandard, Parquet Snappy) et vérifie que les résultats sont identiques. |
| [`SqlHive.java`](tp/tp9-formats-acid-iceberg/src/main/java/fr/orsys/hdd/tp9/SqlHive.md) | Petit client JDBC générique (HiveServer2 ou Impala) qui exécute une suite de requêtes sur la même connexion et affiche les résultats séparés par des tabulations. |
| [`VoyageIceberg.java`](tp/tp9-formats-acid-iceberg/src/main/java/fr/orsys/hdd/tp9/VoyageIceberg.md) | Parcourt l'historique d'une table Iceberg et compte ses lignes à chaque instantané (voyage dans le temps), en vérifiant si un client supprimé y figure encore. |
