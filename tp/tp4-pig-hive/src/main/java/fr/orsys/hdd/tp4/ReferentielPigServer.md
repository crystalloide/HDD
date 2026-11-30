# `ReferentielPigServer.java` — explication ligne à ligne

**Fichier source** : `tp/tp4-pig-hive/src/main/java/fr/orsys/hdd/tp4/ReferentielPigServer.java`  
**En bref** : Pig « embarqué » : un programme Java enchaîne des instructions Pig Latin via `PigServer`, qui les compile en jobs MapReduce sur YARN.

## Rôle du programme

Plutôt que d'écrire un script `.pig`, l'application Java envoie les instructions une à une à un `PigServer`. Rien n'est exécuté tant qu'on ne demande pas de stocker un résultat : Pig construit d'abord un plan, puis le compile en jobs MapReduce au moment du `store`.

Calcul effectué : pour les clients présents dans **plusieurs canaux**, nombre de clients et CA moyen par segment.

Lancement :
```bash
HADOOP_CLASSPATH="$PIG_JAR:$PIG_HOME/lib/*" \
  hadoop jar referentiel-pig.jar fr.orsys.hdd.tp4.ReferentielPigServer \
    /data/referentiel/clients/raffinee/clients /data/referentiel/clients/raffinee/segments
```

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp4;` | Déclare le paquetage `fr.orsys.hdd.tp4`. |
| 3 | `import java.io.IOException;` | Importe `IOException`, levée par les méthodes de `PigServer`. |
| 4 | `import java.util.Iterator;` | Importe `Iterator`, pour parcourir les résultats. |
| 6 | `import org.apache.pig.ExecType;` | Importe `ExecType`, le mode d'exécution de Pig (`LOCAL`, `MAPREDUCE`…). |
| 7 | `import org.apache.pig.PigServer;` | Importe `PigServer`, le point d'entrée de Pig embarqué. |
| 8 | `import org.apache.pig.backend.executionengine.ExecJob;` | Importe `ExecJob`, qui représente l'exécution d'un `store` (statut, résultats). |
| 9 | `import org.apache.pig.data.Tuple;` | Importe `Tuple` (une ligne de résultat Pig). |
| 11–21 | `/**`<br>`* Java pilote Pig (Pig embarqué) : l'application enchaîne des instructions`<br>`* Pig Latin, que PigServer compile en jobs MapReduce soumis à YARN.`<br>`*`<br>`*   HADOOP_CLASSPATH="$PIG_JAR:$PIG_HOME/lib/*" \`<br>`*     hadoop jar referentiel-pig.jar fr.orsys.hdd.tp4.ReferentielPigServer \`<br>`*       /data/referentiel/clients/raffinee/clients /data/referentiel/clients/raffinee/segments`<br>`*`<br>`* Calcul : pour les clients présents dans plusieurs canaux, nombre de clients`<br>`* et CA moyen par segment.`<br>`*/` | Javadoc : principe de Pig embarqué (Java envoie du Pig Latin, compilé en jobs MapReduce sur YARN), ligne de lancement, et calcul réalisé. |
| 22 | `public class ReferentielPigServer {` | Déclare la classe `ReferentielPigServer`. |
| 24 | `public static void main(String[] args) throws IOException {` | Point d'entrée. |
| 25 | `if (args.length != 2) {` | Deux arguments attendus : le référentiel en entrée et le répertoire de sortie… |
| 26 | `System.err.println("Usage : ReferentielPigServer <référentiel> <sortie>");` | … sinon affiche l'usage… |
| 27 | `System.exit(2);` | … et quitte avec le code 2. |
| 28 | `}` | Fin du `if`. |
| 29 | `String entree = args[0];` | Chemin HDFS du référentiel (sortie du script `referentiel_clients.pig`). |
| 30 | `String sortie = args[1];` | Répertoire HDFS de sortie. |
| 31 | `PigServer pig = new PigServer(ExecType.MAPREDUCE);` | Crée un `PigServer` en mode `MAPREDUCE` : les jobs seront soumis au cluster décrit par la configuration Hadoop du classpath. |
| 32 | `try {` | `try` … `finally` : garantit l'arrêt propre de Pig même en cas d'erreur. |
| 33 | `if (pig.existsFile(sortie)) {` | Si le répertoire de sortie existe déjà… |
| 34 | `pig.deleteFile(sortie);` | … on le supprime : le programme peut être relancé (un `STORE` vers un répertoire existant échouerait). |
| 35 | `}` | Fin du `if`. |
| 36 | `pig.registerQuery("ref = LOAD '" + entree + "' USING PigStorage(';') AS ("` | Enregistre l'instruction `LOAD` : alias `ref`, lecture avec `PigStorage(';')`, et déclaration du schéma… |
| 37 | `+ "id:chararray, nom:chararray, ville:chararray, segment:chararray, ca_total:double, "` | … champs et types Pig (`chararray` = chaîne, `double`, `long`)… |
| 38 | `+ "nb_canaux:long, canaux:chararray, date_premiere_inscription:chararray);");` | … fin du schéma. Les sauts de ligne Java ne servent qu'à la lisibilité : la chaîne est concaténée par `+`. |
| 39 | `pig.registerQuery("multi = FILTER ref BY nb_canaux > 1;");` | Filtre : ne garde que les clients présents dans plus d'un canal (alias `multi`). |
| 40 | `pig.registerQuery("par_segment = GROUP multi BY segment;");` | Regroupe ces clients par segment (alias `par_segment` ; chaque groupe contient un sac de tuples). |
| 41 | `pig.registerQuery("stats = FOREACH par_segment GENERATE group AS segment, "` | Pour chaque groupe : le segment (`group`), … |
| 42 | `+ "COUNT(multi) AS nb_clients, ROUND_TO(AVG(multi.ca_total), 2) AS ca_moyen;");` | … le nombre de clients (`COUNT`) et le CA moyen arrondi à 2 décimales (`ROUND_TO(AVG(...), 2)`). |
| 43 | `ExecJob job = pig.store("stats", sortie, "PigStorage(';')");` | Déclenche l'exécution : stocke l'alias `stats` dans le répertoire de sortie, au format `PigStorage(';')`. C'est ici que Pig compile le plan en jobs MapReduce et les soumet. Renvoie un `ExecJob`. |
| 44 | `System.out.println("PIG_STATUT=" + job.getStatus());` | Affiche le statut de l'exécution (par exemple `COMPLETED` ou `FAILED`). |
| 45 | `Iterator<Tuple> resultats = job.getResults();` | Récupère un itérateur sur les tuples produits (relus depuis la sortie). |
| 46 | `while (resultats.hasNext()) {` | Tant qu'il reste des tuples… |
| 47 | `System.out.println("  " + resultats.next());` | … affiche chacun (format Pig `(segment,nb,ca)`). |
| 48 | `}` | Fin de la boucle. |
| 49 | `} finally {` | Bloc `finally`, exécuté dans tous les cas… |
| 50 | `pig.shutdown();` | … arrête le `PigServer` (libère les ressources et fichiers temporaires). |
| 51 | `}` | Fin du `try`/`finally`. |
| 52 | `}` | Fin de `main`. |
| 53 | `}` | Fin de la classe. |

## À retenir

- `registerQuery` ne fait que construire le plan ; l'exécution est déclenchée par `store` (ou `openIterator`).
- Supprimer la sortie avant le `store` rend le programme rejouable.
- `pig.shutdown()` dans un `finally`.
