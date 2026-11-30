# Guide formateur — hand-labs HDD

## Avant la session

### Poste stagiaire

- VM Ubuntu (ou poste Linux) x86_64, **4 CPU / 16 Go de RAM alloués à Docker minimum** pour le profil `full` (8 CPU / 24 Go conseillés), 25 Go de disque libre ; Docker Engine 23+ et Compose v2. Un conteneur tué par manque de mémoire s'arrête avec le code 137 (`docker inspect -f '{{.State.OOMKilled}}' <conteneur>`) : relever son `mem_limit` dans le compose.
- Avec 16 Go de RAM au total (et non pour Docker seul) : utiliser `docker-compose-light.yml`.

### Préparation (la veille)

```bash
git clone https://github.com/crystalloide/HDD && cd HDD
docker compose --profile full up -d --build      # 15 à 30 min la première fois
bash scripts/check_stack.sh --complet             # tout doit être [ OK ]
                                                  # (inclut scripts/check_interpreteurs.sh : un paragraphe par interpréteur Zeppelin)
```

Puis dérouler **une fois chaque notebook corrigé** (*HDD / 2 - Corriges*, *Run all*) sur un poste de référence : c'est le meilleur test de l'environnement. Remettre ensuite les postes à zéro :

```bash
docker compose --profile full --profile llap down -v
docker compose --profile full up -d
```

Les images restent en cache : le redémarrage prend 3 à 5 minutes.

> **Important — première utilisation.** La pile Docker est celle du dépôt BD540, éprouvée. Les ajouts propres à HDD — JobHistory Server, Pig 0.18, client MapReduce de Zeppelin, permissions HDFS actives avec masque `000` — ont été conçus sur cette base et le code des TP a été testé hors cluster (jobs MapReduce en mode local, Spark local, HiveQL, compilation Java), mais l'ensemble n'a pas encore tourné sur un poste complet. Le passage des corrigés la veille est donc indispensable pour la première session.

### Images partagées (salle sans bon débit)

Construire les images une fois, puis les distribuer :

```bash
cd ~/HDD
rm hdd-images.tgz
docker save $(docker images --format '{{.Repository}}:{{.Tag}}' | grep -E '^hdd-lab|apache/impala|postgres|zookeeper') | gzip > /home/user/HDD/hdd-images.tgz
# sur chaque poste :  gunzip -c hdd-images.tgz | docker load
```

## Déroulé proposé sur 3 jours

Ordre des chapitres du support v2.2 et de l'horogramme V2.2. La première durée est celle de l'horogramme (séance de 21 h) ; la seconde, celle d'un TP fait en entier, quand le groupe a plus de temps.

| Jour | Chapitre du support v2.2 | Lab | Durée en séance | TP complet |
|---|---|---|---|---|
| 1 | 1. Présentation globale d'Hadoop | démonstration *00 - Prise en main* (wordcount, consoles) | 15 min | 15 min |
| 1 | 2. Stockage sur HDFS | **TP4** étapes 1 à 4 (zone HDFS partagée) | 45 min | 1 h |
| 2 | 3. MapReduce, Tez et YARN | **TP1** | 2 h 20 (bilan compris) | 2 h 30 |
| 2 | 3. MapReduce, Tez et YARN | **TP2** | 1 h 20 | 1 h 30 |
| 2 – 3 | 4. Stockage avec HBase | **TP3** (étape 1 le jour 2) | 1 h 40 | 2 h |
| 3 | 5. Consoles Hue et Zeppelin | démonstration (mise en pratique : TP4 étape 7) | 15 min | 15 min |
| 3 | 6. Pig, Hive et Impala | **TP4** étapes 5 à 7 | 1 h 10 + bilan 10 min | 1 h 30 |
| 3 | 7. Écosystème Spark | **TP5** (démonstration ou autonomie) | 30 min | 1 h 30 |

Le déroulé détaillé, minute par minute et avec les numéros de diapositives du support v2.2, est dans l'horogramme *Horogramme HDD sur 3 jours - V2.2*.

Les **hand-labs optionnels TP6 à TP11** ne sont pas dans ce déroulé : ils servent aux groupes en avance, aux stagiaires qui terminent un TP avant les autres, ou au travail en autonomie après la session (voir [Hand-labs optionnels](#hand-labs-optionnels-tp6-à-tp11)).

Distribuer les **énoncés** (*1 - Enonces*) ; les **corrigés** (*2 - Corriges*) sont dans la même instance Zeppelin : à masquer ou à supprimer des postes si nécessaire (`docker exec zeppelin rm -rf "/opt/zeppelin/notebook/HDD/2 - Corriges"` puis redémarrer Zeppelin), ou à ouvrir en fin de TP.

## Points d'attention par TP

### TP1 — Collecte et MapReduce

- Le premier essai sur les données **brutes** est volontairement faux (une centaine de « villes ») : c'est l'accroche de l'étape de collecte.
- Les stagiaires qui bloquent sur un fichier Java peuvent exécuter le paragraphe correspondant du corrigé : chaque fichier est écrit par son propre paragraphe.
- Le répertoire de sortie ne doit pas exister : les paragraphes le suppriment avant chaque lancement (`hdfs dfs -rm -r -f`).
- Valeurs attendues : 36 712 lignes lues, 36 025 valides, 3 en-têtes, 684 rejets (FORMAT 246, VILLE_ABSENTE 268, CA_INVALIDE 170), 24 villes.

### TP2 — YARN

- Deux actions se font **depuis l'hôte** (🖥️) : recréer le NodeManager avec `NM_MEMORY_MB`, puis `bash tp/tp2-yarn/ajouter_file_dev.sh`. Prévoir un terminal à côté du navigateur.
- **Remettre la capacité d'origine** après l'étape 4 (`docker compose --profile full up -d --no-deps nodemanager`) : avec 2048 Mo, les sessions Tez de Hive se partagent très peu de place.
- Recréer le NodeManager interrompt les sessions Tez en cours (Hue, `%hive`) : elles se rouvrent à la requête suivante.
- Valeurs attendues (NodeManager à 4096 Mo / 8 vcores, AM 512 Mo) : 7 maps simultanés avec des maps de 512 Mo, 3 avec 1024 Mo, 3 avec un NodeManager à 2048 Mo, 3 dans la file `dev` (plafond 50 %). En version légère (3072 Mo / 4 vcores, les vcores limitent) : 3, 2, 3 et 1.
- Avant les mesures, arrêter les sessions Tez ouvertes par Hue ou `%hive`, qui occupent des conteneurs : `yarn application -list`, puis `yarn application -kill <id>` (ou attendre 5 min d'inactivité).
- La file `dev` est perdue si le ResourceManager est recréé : la rendre permanente avec le bloc commenté en fin de `hadoop/config`.

### TP3 — HBase

- Chaque paragraphe `%hbase` relance un shell HBase : quelques secondes de démarrage.
- Si la table existe déjà (TP relancé) : `disable 'catalogue'`, `drop 'catalogue'`.
- Les horodatages des modifications sont des **dates d'effet** (2026) : un `put` manuel fait aujourd'hui est donc plus récent que toutes les vagues. Après `MajConditionnelle`, P0001 vaut 25.90 et ses 3 versions lisibles sont 25.90, 27.90, 28.90.
- L'exposition à Hive passe par un **export** : le prix lu par Hive est celui du moment de l'export. Discuter la variante `HBaseStorageHandler` (lecture en direct) et ses prérequis.

### TP4 — Référentiel Pig / Hive

- Point clé pédagogique : HDFS en authentification simple croit `HADOOP_USER_NAME`. Les droits protègent des erreurs, pas des malveillants : Kerberos. Et avec `doAs=false`, tout utilisateur SQL lit le référentiel par Hive : Ranger.
- Le quota d'espace de 50 Mo (étape 3.2) fait échouer l'écriture d'un fichier de 1 Ko : HDFS réserve un bloc complet de 128 Mo.
- Pig lance plusieurs jobs MapReduce (2 à 4 min au total) : en profiter pour parcourir le JobHistory.
- Hue *Fichiers* sous le compte `hue` : accès **refusé** au référentiel (pas d'ACL pour ce compte) ; créer l'utilisateur Hue `bob` pour montrer l'accès par le groupe `marketing`.
- Si une étape d'administration a été mal faite : `bash /opt/tp/commun/preparer_referentiel.sh` remet la zone dans l'état attendu (dans un paragraphe `%sh`).
- Valeur attendue : 24 254 clients, 10 225 présents dans plusieurs canaux.

### TP5 — Spark

- Le paragraphe 0.1 prépare la zone si le TP4 n'a pas été fait ; il ajoute les ACL du compte `root` (Spark de Zeppelin).
- Version légère : le worker Spark n'a que 2 cœurs ; arrêter l'interpréteur Spark de Zeppelin avant le `spark-submit` de l'étape 7.
- Les comparaisons TP4 / TP5 (paragraphe 5.3) doivent donner 0 écart : les règles de nettoyage sont identiques dans les deux chaînes.

## Hand-labs optionnels (TP6 à TP11)

| TP | Après | Durée | Profils | État de validation |
|---|---|---|---|---|
| TP6 — API Java HDFS | TP1 (ch. 2) | 45 min | `zeppelin` | code Java et contrôles validés en local ; blocs multiples et ACL à valider sur la pile |
| TP7 — MapReduce avancé | TP1 (ch. 3) | 1 h 15 | `zeppelin` | corrigé exécuté de bout en bout en `LocalJobRunner` : valeurs de `attendus_optionnels.json` retrouvées |
| TP8 — Chaînage et Airflow | TP7 ou TP2 (ch. 3) | 45 min | `zeppelin` | `JobControl` exécuté en local ; DAG chargé sans erreur par Airflow 3.1 (`DagBag`) |
| TP9 — Formats, ACID, Iceberg | TP4 (ch. 6) | 1 h 15 | `zeppelin` | clients JDBC compilés ; **HiveQL à valider sur la pile** (compaction B.8 à B.10 corrigée après un premier essai sur la pile, Iceberg) |
| TP10 — HBase bulk load | TP3 (ch. 4) | 45 min | `zeppelin`, `hbase` | génération des données validée ; **ImportTsv et `completebulkload` à valider sur la pile** |
| TP11 — Spark JDBC | TP5 (ch. 2) | 30 min | `zeppelin`, `spark`, `jdbc` | base source validée sur PostgreSQL 16 ; extraction complète et incrémentale validée avec Spark 4 sur une base Derby, **pas encore avec le pilote PostgreSQL** ; à valider sur la pile |

« À valider sur la pile » : le code a été écrit pour les versions du lab et relu, mais il n'a pas pu être exécuté sur le cluster Docker lors de sa rédaction. Faire un passage complet du corrigé avant la première session.

Les notebooks des TP6 à TP11 n'apparaissent dans Zeppelin qu'après reconstruction de l'image et remise à zéro du volume des notebooks (voir *Réinitialiser* dans le [README](../README.md#réinitialiser)) : les notebooks modifiés par les stagiaires sont alors perdus.

### TP6 — API Java HDFS

- Le fichier concaténé est écrit avec une **taille de bloc de 1 Mio** passée à `FileSystem.create` : 3 blocs pour 2,4 Mo, ce qui rend `getFileBlockLocations` parlant sans gros fichier. Avec un seul DataNode, chaque bloc n'a qu'un emplacement.
- `DroitsHdfs` se lance avec `HADOOP_USER_NAME=hadoop` (il fait `chown`) puis emprunte trois identités par `UserGroupInformation.createRemoteUser(...).doAs(...)`. Attendu : `crm_admin=OK bob=OK eve=REFUSE`. Même rappel qu'au TP4 : en authentification simple, n'importe qui peut se déclarer `hadoop`.
- `FileSystem.newInstance` (et non `FileSystem.get`) dans chaque `doAs` : le cache de `FileSystem` est indexé par utilisateur, mais un `close()` sur l'instance partagée casserait le reste du programme.

### TP7 — MapReduce avancé

- Le combiner « faux » (moyenne de moyennes) donne volontairement un panier moyen différent du bon : comparer les deux sorties et les compteurs `combine_in` / `combine_out`. Le combiner n'est pas garanti : un résultat juste ne doit jamais en dépendre.
- Jointure : 22 092 clients joints, 2 162 clients sans commande, 1 417 commandes orphelines (`attendus_optionnels.json`).
- Tri secondaire : sans le `GroupingComparator`, le reducer reçoit un groupe par clé composite (ville, montant) au lieu d'un groupe par ville, et le « top 3 » laisse passer presque toutes les lignes. Faire l'essai en commentant la ligne `setGroupingComparatorClass`.

### TP8 — Chaînage et Airflow

- Le lab n'embarque pas Airflow : le DAG est vérifié par `verifier_dag.py` (lecture par `ast`). Pour le montrer en vrai, un Airflow 3 de démonstration sur le poste formateur suffit (`pip install apache-airflow`, puis `airflow standalone`) ; les tâches appellent `executer_etape.sh`, qu'il faudra adapter au conteneur qui porte les clients Hadoop.
- Relancer deux fois la chaîne montre l'idempotence : la seconde exécution affiche `DEJA_FAIT` pour chaque étape (présence de `_SUCCESS`).
- `JobControl` est un `Runnable` : le corrigé le lance dans un thread, suit l'état des jobs par une boucle sur `allFinished()`, puis appelle `stop()`. Sans `stop()`, le thread de `JobControl` tourne indéfiniment.

### TP9 — Formats, ACID et Iceberg

- Les tailles mesurées dépendent des versions : l'ordre attendu est TEXTFILE > gzip > Parquet Snappy ≥ ORC ZSTD. Le jeu de mesure fait 722 840 lignes (20 copies de `clients_propres`, qui applique des règles plus simples que le TP1 : 36 142 lignes au lieu de 36 025).
- ACID : `hive.support.concurrency`, `DbTxnManager` et un thread de compaction (`hive.compactor.worker.threads=1`) sont déjà dans `hive-conf/hive-site.xml`.
- Compaction : `ALTER TABLE … COMPACT` **ne fonctionne pas dans le lab** (*Version information not found in metastore*). En Hive 4, HiveServer2 inscrit la demande directement dans la base du Metastore (`TxnStore`, connexion JDBC) ; celle du lab est une Derby embarquée, que seul le conteneur `metastore` peut ouvrir. Le TP passe par l'Initiator du Metastore : seuil `compactorthreshold.hive.compactor.delta.pct.threshold=0` sur la table, puis une écriture ; la compaction est programmée dans les 30 s (`hive.compactor.check.interval=30s`) et exécutée en requête Tez par le worker de HiveServer2 (`hive.compactor.crud.query.based=true`). Compter 1 à 3 minutes jusqu'à `succeeded`.
- Si le lab tournait avant la mise à jour de `hive-conf/hive-site.xml` : `docker compose restart metastore hiveserver2` (le schéma Derby est conservé). Sans redémarrage, la compaction n'est programmée qu'au bout de 5 minutes et le worker tente un job MapReduce.
- Pour que `ALTER TABLE … COMPACT` fonctionne comme en production, il faudrait un Metastore sur une base réseau (PostgreSQL) et la même connexion JDBC dans la configuration de HiveServer2.
- Iceberg : le voyage dans le temps demande un identifiant d'instantané, lu dans la table de métadonnées `.snapshots`. L'énoncé le fait coller à la main (paragraphe C.3 bis) ; le corrigé le fait par `VoyageIceberg`.
- En cas d'échec Iceberg (image Hive sans le module), garder la partie ACID et traiter Iceberg en démonstration commentée.

### TP10 — HBase bulk load

- `ImportTsv` est lancé en mode `local` (`-Dmapreduce.framework.name=local`) : le conteneur Zeppelin porte les jars HBase, pas les conteneurs YARN. Les HFiles sont écrits dans HDFS, puis `completebulkload` les déplace dans les régions.
- Table relancée : `creer_table.hbase` supprime et recrée `catalogue_bulk` avec ses 4 régions.
- L'étape « Pour aller plus loin » (`HBaseStorageHandler`) peut échouer selon l'image Hive (`ClassNotFoundException`, délai ZooKeeper) : c'est annoncé dans l'énoncé ; s'en servir pour discuter les prérequis d'exploitation.

### TP11 — Spark JDBC

- Démarrer la base avant le TP : `docker compose --profile full --profile jdbc up -d crm-db`, puis attendre l'état `healthy` (la base est remplie au premier démarrage).
- `docker compose logs crm-db` montre les 4 requêtes `SELECT ... WHERE id >= ... AND id < ...` envoyées en parallèle : c'est la démonstration de `partitionColumn` / `numPartitions`.
- Pilote PostgreSQL : `/opt/jdbc/postgresql-42.7.7.jar` dans l'image Zeppelin, passé à `spark-submit --jars`. Sur une image construite avant son ajout, le paragraphe 0.1 l'extrait de l'interpréteur JDBC de Zeppelin (`zeppelin-jdbc-0.12.1.jar`, qui l'embarque fondu avec ses autres dépendances) vers `/tmp/hdd/tp11/postgresql-pilote.jar`.
- Version légère : arrêter l'interpréteur Spark de Zeppelin avant le `spark-submit` (worker à 2 cœurs).

## Remettre un TP à zéro (paragraphe `%sh`)

```bash
# TP1 / TP2
hdfs dfs -rm -r -f -skipTrash /data/raw /data/clean /data/out ; rm -rf /tmp/hdd/tp1 /tmp/hdd/tp2
# TP4 / TP5 (superutilisateur : instantanés et quotas d'abord)
export HADOOP_USER_NAME=hadoop
hdfs dfs -deleteSnapshot /data/referentiel/clients avant_maj ; hdfs dfsadmin -disallowSnapshot /data/referentiel/clients
hdfs dfsadmin -clrSpaceQuota /data/referentiel/clients ; hdfs dfsadmin -clrQuota /data/referentiel/clients
hdfs dfs -rm -r -f -skipTrash /data/referentiel
# hand-labs optionnels
hdfs dfs -rm -r -f -skipTrash /data/tp6 /data/tp7 /data/tp8 /data/tp9 /data/tp10 /data/tp11 ; rm -rf /tmp/hdd/tp6 /tmp/hdd/tp7 /tmp/hdd/tp8 /tmp/hdd/tp9 /tmp/hdd/tp10 /tmp/hdd/tp11
```

```sql
-- %hive : les tables sont externes, DROP ne supprime que les définitions
DROP DATABASE IF EXISTS referentiel CASCADE;
DROP DATABASE IF EXISTS catalogue CASCADE;
DROP DATABASE IF EXISTS tp1 CASCADE;
DROP DATABASE IF EXISTS tp9 CASCADE;   -- TP9 : tables gérées (ACID, Iceberg), DROP supprime aussi les données
DROP DATABASE IF EXISTS tp10 CASCADE;
```

```
# %hbase
disable 'catalogue'
drop 'catalogue'
```
