# Sources des TP

Montées en **lecture seule** dans le conteneur Zeppelin sous `/opt/tp`. Les notebooks recopient le code dans `/tmp/hdd/tpN` (où les stagiaires le modifient), compilent avec `/opt/jdk17/bin/javac` et exécutent sur le cluster. Les fichiers de ce dossier sont les **solutions de référence**.

| Dossier | Contenu | Utilisé par |
|---|---|---|
| `tp1-mapreduce/` | `CollecteClients` + `CollecteMapper` (job map seul, compteurs, `MultipleOutputs`), `ClientsParVille` + `ClientsMapper` + `ClientsReducer` (support de cours), `CaParVille`, `Villes`, `Resultats` | TP1, TP2 |
| `tp2-yarn/` | `capacity-scheduler-dev.xml`, `ajouter_file_dev.sh` (à lancer depuis l'hôte), `mesurer_job.py` (API REST du JobHistory) | TP2 |
| `tp3-hbase/` | `ChargeCatalogue` (Put par lots), `AppliqueModifications` (versions datées), `HistoriquePrix`, `MajConditionnelle` (`checkAndMutate`), `CreerCatalogue` ; `creer_catalogue.hbase`, `export_catalogue.py` (happybase), `catalogue_export.hql` | TP3 |
| `tp4-pig-hive/` | `referentiel_clients.pig`, UDF `NormaliseVille`, `ReferentielPigServer` (Pig embarqué), `ReferentielJdbc` (client JDBC Hive/Impala) ; `referentiel.hql` | TP4 |
| `tp5-spark/` | `referentiel_spark.py` (même chaîne en batch, `spark-submit`) | TP5 |
| `tp6-hdfs-api/` *(optionnel)* | `DepotHdfs` (dépôt, fichier concaténé en blocs de 1 Mio, manifeste), `InspecteurHdfs` (parcours récursif, blocs, `globStatus`), `DroitsHdfs` (droits, ACL, `doAs` pour trois comptes) | TP6 |
| `tp7-mapreduce-avance/` *(optionnel)* | `PanierMoyen` + `SommeNombreWritable` (combiner juste / faux), `JointureClientsCommandes` (`MultipleInputs`), `TopClientsParVille` + `VilleMontantWritable` (tri secondaire), `generer_commandes.py` | TP7 |
| `tp8-chainage/` *(optionnel)* | `ChaineReferentiel` (`JobControl`, réutilise les classes du TP1), `executer_etape.sh` (étape idempotente), `dags/referentiel_clients.py` (DAG Airflow 3), `verifier_dag.py` | TP8 |
| `tp9-formats-acid-iceberg/` *(optionnel)* | `formats.hql`, `acid.hql`, `iceberg.hql` ; `SqlHive`, `MesureFormats`, `VoyageIceberg` (JDBC HiveServer2) | TP9 |
| `tp10-hbase-bulkload/` *(optionnel)* | `creer_table.hbase` (table prédécoupée), `generer_produits.sh`, `importtsv.sh` (HFiles + `completebulkload`), `hive_hbase.hql` | TP10 |
| `tp11-spark-jdbc/` *(optionnel)* | `initdb/01_crm.sql` (base source PostgreSQL), `extraction_jdbc.py` (lecture partitionnée, modes `complet` et `incremental`) | TP11 |
| `commun/` | `preparer_referentiel.sh` : zone `/data/referentiel/clients`, propriétaires, droits et ACL (idempotent) | TP5 (et corrigé TP4) |

## Construire avec Maven (IDE, poste du formateur)

Les `pom.xml` déclarent les dépendances du cluster en `provided` (Hadoop 3.4.2, HBase 2.6.7, Pig 0.18.0), Java 17.
Prérequis sur l'hôte : **JDK 17 ou plus récent** (`java -version`), Maven 3.6.3 ou plus récent (`mvn -v`), accès à Maven Central.
Les versions des plugins Maven sont fixées dans chaque `pom.xml` : le Maven d'Ubuntu (3.6 / 3.8) n'impose donc plus Java 5.

```bash
cd ~/HDD
(cd tp/tp1-mapreduce && mvn -q package)     # target/clients.jar
(cd tp/tp3-hbase     && mvn -q package)     # target/catalogue.jar
(cd tp/tp4-pig-hive  && mvn -q package)     # target/referentiel-pig.jar
# hand-labs optionnels
(cd tp/tp6-hdfs-api             && mvn -q package)   # target/tp6.jar
(cd tp/tp7-mapreduce-avance     && mvn -q package)   # target/tp7.jar
(cd tp/tp8-chainage             && mvn -q package)   # target/chaine.jar (compile aussi les classes du TP1)
(cd tp/tp9-formats-acid-iceberg && mvn -q package)   # target/tp9.jar (client JDBC Hive en provided)
```

Sans JDK 17 ni Maven sur l'hôte : même construction dans l'image `maven:3.9-eclipse-temurin-17`, déjà téléchargée par le build de la pile. Les jars appartiennent à l'utilisateur courant et le cache Maven reste dans `~/.m2` :

```bash
cd ~/HDD && mkdir -p ~/.m2
for d in tp1-mapreduce tp3-hbase tp4-pig-hive tp6-hdfs-api tp7-mapreduce-avance tp8-chainage tp9-formats-acid-iceberg; do
  docker run --rm --user "$(id -u):$(id -g)" \
    -v "$HOME/.m2":/var/maven/.m2 -e MAVEN_CONFIG=/var/maven/.m2 \
    -v "$PWD/tp/$d":/src -w /src \
    maven:3.9-eclipse-temurin-17 mvn -q -Duser.home=/var/maven package
done
```

Pour exécuter un jar construit sur l'hôte : `docker cp target/clients.jar zeppelin:/tmp/` puis, dans Zeppelin (`%sh`) :

```bash
yarn jar /tmp/clients.jar fr.orsys.hdd.tp1.ClientsParVille '/data/clean/clients/part-*' /data/out/villes
```

## Sans Zeppelin

Tout ce que font les notebooks se lance aussi en ligne de commande dans le conteneur : `docker exec -it zeppelin bash` donne les mêmes outils (`hdfs`, `yarn`, `hadoop`, `pig`, `hbase`, `spark-submit`, `/opt/jdk17/bin/javac`).
