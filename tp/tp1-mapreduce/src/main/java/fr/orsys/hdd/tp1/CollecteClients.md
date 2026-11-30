# `CollecteClients.java` — explication ligne à ligne

**Fichier source** : `tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/CollecteClients.java`  
**En bref** : Driver du job de collecte « map seul » : nettoie les fichiers clients bruts et sépare les lignes rejetées grâce à `MultipleOutputs`.

## Rôle du programme

Première étape du TP1. Le job lit les fichiers bruts (`/data/raw/clients`, issus du CRM, du web et des magasins), les fait contrôler et normaliser par `CollecteMapper`, et écrit :
- les lignes valides dans `part-m-*` ;
- les lignes écartées dans `rejets-m-*`, au format `motif;fichier;ligne d'origine`.

Il n'y a **pas de reducer** : chaque ligne est traitée indépendamment, sans agrégation. En fin de job, le driver affiche une ligne de synthèse construite à partir des compteurs.

Lancement : `yarn jar clients.jar fr.orsys.hdd.tp1.CollecteClients /data/raw/clients /data/clean/clients`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp1;` | Déclare le paquetage `fr.orsys.hdd.tp1`. |
| 3 | `import org.apache.hadoop.conf.Configured;` | Importe `Configured`. |
| 4 | `import org.apache.hadoop.fs.Path;` | Importe `Path`. |
| 5 | `import org.apache.hadoop.io.NullWritable;` | Importe `NullWritable`, type « vide » utilisé comme clé : `TextOutputFormat` n'écrit alors que la valeur. |
| 6 | `import org.apache.hadoop.io.Text;` | Importe `Text` (lignes en sortie). |
| 7 | `import org.apache.hadoop.mapreduce.Counters;` | Importe `Counters`, l'ensemble des compteurs d'un job terminé. |
| 8 | `import org.apache.hadoop.mapreduce.Job;` | Importe `Job`. |
| 9 | `import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;` | Importe `FileInputFormat`. |
| 10 | `import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;` | Importe `FileOutputFormat`. |
| 11 | `import org.apache.hadoop.mapreduce.lib.output.MultipleOutputs;` | Importe `MultipleOutputs`, qui permet d'écrire dans plusieurs familles de fichiers depuis une même tâche. |
| 12 | `import org.apache.hadoop.mapreduce.lib.output.TextOutputFormat;` | Importe `TextOutputFormat`, format de sortie texte (une ligne par enregistrement). |
| 13 | `import org.apache.hadoop.util.Tool;` | Importe l'interface `Tool`. |
| 14 | `import org.apache.hadoop.util.ToolRunner;` | Importe `ToolRunner`. |
| 16–22 | `/**`<br>`* Driver du job de collecte (map seul).`<br>`*`<br>`*   yarn jar clients.jar fr.orsys.hdd.tp1.CollecteClients /data/raw/clients /data/clean/clients`<br>`*`<br>`* Résultat : part-m-* (lignes valides) et rejets-m-* (lignes écartées, avec leur motif).`<br>`*/` | Javadoc : job de collecte « map seul », ligne de commande, et fichiers produits (`part-m-*` pour les lignes valides, `rejets-m-*` pour les lignes écartées). |
| 23 | `public class CollecteClients extends Configured implements Tool {` | Déclare le driver `CollecteClients` (`extends Configured implements Tool`). |
| 25 | `static final String SORTIE_REJETS = "rejets";` | Constante `SORTIE_REJETS` = `"rejets"` : nom de la sortie nommée, partagé avec `CollecteMapper` (visibilité paquetage). |
| 27 | `@Override` | Redéfinition de `run`. |
| 28 | `public int run(String[] args) throws Exception {` | Méthode principale du driver. |
| 29 | `if (args.length != 2) {` | Contrôle : deux arguments attendus. |
| 30 | `System.err.println("Usage : CollecteClients <entrée> <sortie>");` | Affiche l'usage… |
| 31 | `return 2;` | … et renvoie 2. |
| 32 | `}` | Fin du `if`. |
| 33 | `Job job = Job.getInstance(getConf(), "collecte-clients");` | Crée le job `collecte-clients`. |
| 34 | `job.setJarByClass(CollecteClients.class);` | Désigne le jar à distribuer. |
| 35 | `job.setMapperClass(CollecteMapper.class);` | Déclare le mapper `CollecteMapper`. |
| 36 | `job.setNumReduceTasks(0);                         // job « map seul »` | Fixe le nombre de reducers à 0 : job « map seul ». Pas de tri ni de shuffle ; les mappers écrivent directement dans HDFS des fichiers `part-m-*` (`m` pour map). |
| 37 | `job.setOutputKeyClass(NullWritable.class);` | Type des clés de sortie : `NullWritable` (aucune clé écrite). |
| 38 | `job.setOutputValueClass(Text.class);` | Type des valeurs de sortie : `Text` (la ligne nettoyée). |
| 39 | `MultipleOutputs.addNamedOutput(job, SORTIE_REJETS, TextOutputFormat.class,` | Déclare la sortie nommée `rejets`, écrite au format texte… |
| 40 | `NullWritable.class, Text.class);` | … avec des clés `NullWritable` et des valeurs `Text`. |
| 41 | `FileInputFormat.addInputPath(job, new Path(args[0]));` | Ajoute le chemin d'entrée. |
| 42 | `FileOutputFormat.setOutputPath(job, new Path(args[1]));` | Définit le répertoire de sortie, commun aux lignes valides et aux rejets. |
| 44 | `boolean ok = job.waitForCompletion(true);` | Soumet le job et attend la fin. |
| 45 | `Resultats.afficher(job);` | Affiche identifiant, état et compteurs standard (`Resultats`). |
| 46 | `Counters c = job.getCounters();` | Récupère les compteurs du job. |
| 47 | `if (c == null) {` | Ils peuvent être indisponibles (`null`), par exemple si l'historique du job n'est pas joignable… |
| 48 | `return ok ? 0 : 1;` | … on renvoie alors simplement le code de sortie. |
| 49 | `}` | Fin du `if`. |
| 50 | `System.out.printf("COLLECTE lues=%d valides=%d entetes=%d rejets=%d%n",` | Affiche une ligne de synthèse `COLLECTE lues=… valides=… entetes=… rejets=…` (`%d` = entier, `%n` = fin de ligne)… |
| 51 | `c.findCounter(CollecteMapper.Collecte.LIGNES_LUES).getValue(),` | … valeur du compteur `LIGNES_LUES` (enum déclaré dans `CollecteMapper`)… |
| 52 | `c.findCounter(CollecteMapper.Collecte.LIGNES_VALIDES).getValue(),` | … valeur du compteur `LIGNES_VALIDES`… |
| 53 | `c.findCounter(CollecteMapper.Collecte.ENTETES).getValue(),` | … valeur du compteur `ENTETES`… |
| 54 | `c.findCounter(CollecteMapper.Collecte.REJETS).getValue());` | … valeur du compteur `REJETS`. |
| 55 | `return ok ? 0 : 1;` | Code de sortie : 0 si succès, 1 sinon. |
| 56 | `}` | Fin de `run`. |
| 58 | `public static void main(String[] args) throws Exception {` | Point d'entrée Java. |
| 59 | `System.exit(ToolRunner.run(new CollecteClients(), args));` | Délègue à `ToolRunner` et transmet le code de sortie. |
| 60 | `}` | Fin de `main`. |
| 61 | `}` | Fin de la classe. |

## À retenir

- `setNumReduceTasks(0)` = job « map seul » : fichiers `part-m-*`, aucun shuffle.
- `MultipleOutputs.addNamedOutput` déclare côté driver une sortie supplémentaire ; le mapper y écrit par son nom.
- Une clé `NullWritable` produit un fichier texte qui ne contient que les valeurs.
- Les compteurs se relisent après le job (`job.getCounters()`) pour produire un bilan.
