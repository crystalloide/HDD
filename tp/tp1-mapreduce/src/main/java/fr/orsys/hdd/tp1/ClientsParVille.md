# `ClientsParVille.java` — explication ligne à ligne

**Fichier source** : `tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/ClientsParVille.java`  
**En bref** : Driver du job « nombre de clients par ville » ; le combiner et le nombre de reducers se règlent par options `-D`.

## Rôle du programme

Code du support de cours et des TP1/TP2. Il assemble `ClientsMapper` et `ClientsReducer`. Toutes les variantes étudiées se pilotent sans recompiler, grâce aux options `-D` lues par `ToolRunner` :

| Option | Effet |
|---|---|
| `hdd.combiner=true` | active le combiner (= `ClientsReducer`) |
| `mapreduce.job.reduces=2` | nombre de reducers (1 par défaut) |
| `mapreduce.job.queuename=dev` | file YARN (TP YARN) |
| `hdd.map.pause.ms=3000` | pause au démarrage de chaque map (TP YARN) |

Lancement : `yarn jar clients.jar fr.orsys.hdd.tp1.ClientsParVille [options -D] <entrée> <sortie>`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp1;` | Déclare le paquetage `fr.orsys.hdd.tp1`. |
| 3 | `import org.apache.hadoop.conf.Configured;` | Importe `Configured` (porte la `Configuration`, méthode `getConf()`). |
| 4 | `import org.apache.hadoop.fs.Path;` | Importe `Path` (chemins HDFS). |
| 5 | `import org.apache.hadoop.io.IntWritable;` | Importe `IntWritable` (type des valeurs de sortie). |
| 6 | `import org.apache.hadoop.io.Text;` | Importe `Text` (type des clés de sortie). |
| 7 | `import org.apache.hadoop.mapreduce.Job;` | Importe `Job`. |
| 8 | `import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;` | Importe `FileInputFormat` (chemins d'entrée). |
| 9 | `import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;` | Importe `FileOutputFormat` (répertoire de sortie). |
| 10 | `import org.apache.hadoop.util.Tool;` | Importe l'interface `Tool`. |
| 11 | `import org.apache.hadoop.util.ToolRunner;` | Importe `ToolRunner`. |
| 13–23 | `/**`<br>`* Driver : nombre de clients par ville.`<br>`*`<br>`*   yarn jar clients.jar fr.orsys.hdd.tp1.ClientsParVille [options -D] <entrée> <sortie>`<br>`*`<br>`* Options (-D, lues grâce à ToolRunner) :`<br>`*   hdd.combiner=true            active le combiner (= ClientsReducer)`<br>`*   mapreduce.job.reduces=2      nombre de reducers (1 par défaut)`<br>`*   mapreduce.job.queuename=dev  file YARN (TP YARN)`<br>`*   hdd.map.pause.ms=3000        pause au démarrage de chaque map (TP YARN)`<br>`*/` | Javadoc : rôle du driver, ligne de commande, et liste des options `-D` reconnues (combiner, nombre de reducers, file YARN, pause des maps). |
| 24 | `public class ClientsParVille extends Configured implements Tool {` | Déclare la classe `ClientsParVille`, driver Hadoop standard (`extends Configured implements Tool`). |
| 26 | `@Override` | Redéfinition de `run`. |
| 27 | `public int run(String[] args) throws Exception {` | Méthode principale du driver ; reçoit les arguments restants après les options génériques. |
| 28 | `if (args.length != 2) {` | Il faut exactement deux arguments : entrée et sortie. |
| 29 | `System.err.println("Usage : ClientsParVille [-D propriété=valeur ...] <entrée> <sortie>");` | Sinon, affiche l'usage (avec la syntaxe des options `-D`)… |
| 30 | `return 2;` | … et renvoie le code 2. |
| 31 | `}` | Fin du `if`. |
| 32 | `getConf().setIfUnset("mapreduce.output.textoutputformat.separator", ";");` | Séparateur clé/valeur de la sortie texte fixé à `;`, sauf s'il a été défini en ligne de commande. |
| 33 | `Job job = Job.getInstance(getConf(), "clients-par-ville");` | Crée le job nommé `clients-par-ville`. |
| 34 | `job.setJarByClass(ClientsParVille.class);` | Désigne le jar à distribuer sur le cluster (celui qui contient cette classe). |
| 35 | `job.setMapperClass(ClientsMapper.class);` | Déclare le mapper `ClientsMapper`. |
| 36 | `if (getConf().getBoolean("hdd.combiner", false)) {` | Lit l'option booléenne `hdd.combiner` (faux par défaut)… |
| 37 | `job.setCombinerClass(ClientsReducer.class);` | … et, si elle est vraie, déclare `ClientsReducer` comme combiner. Permet de comparer les compteurs `combine_in`/`combine_out` avec et sans combiner. |
| 38 | `}` | Fin du `if`. |
| 39 | `job.setReducerClass(ClientsReducer.class);` | Déclare le reducer `ClientsReducer`. |
| 40 | `job.setOutputKeyClass(Text.class);` | Type des clés de sortie (ville). |
| 41 | `job.setOutputValueClass(IntWritable.class);` | Type des valeurs de sortie (nombre de clients). |
| 42–43 | `// Le nombre de reducers vient de mapreduce.job.reduces (-D) : pas de valeur`<br>`// codée en dur ici, pour pouvoir comparer 1 et 2 reducers sans recompiler.` | Commentaire : le nombre de reducers n'est volontairement pas fixé dans le code ; il vient de `-D mapreduce.job.reduces`, pour comparer 1 et 2 reducers sans recompiler. |
| 44 | `FileInputFormat.addInputPath(job, new Path(args[0]));` | Ajoute le chemin d'entrée. |
| 45 | `FileOutputFormat.setOutputPath(job, new Path(args[1]));` | Définit le répertoire de sortie (qui ne doit pas exister). |
| 47 | `boolean ok = job.waitForCompletion(true);` | Soumet le job et attend la fin, avec affichage de la progression. |
| 48 | `Resultats.afficher(job);` | Affiche identifiant, état et compteurs du job (lignes préfixées `HDD_`, exploitées par les notebooks). |
| 49 | `return ok ? 0 : 1;` | Code de sortie : 0 si succès, 1 sinon. |
| 50 | `}` | Fin de `run`. |
| 52 | `public static void main(String[] args) throws Exception {` | Point d'entrée Java. |
| 53 | `System.exit(ToolRunner.run(new ClientsParVille(), args));` | Délègue à `ToolRunner` (analyse des options `-D`, puis appel de `run`) et transmet le code de sortie au shell. |
| 54 | `}` | Fin de `main`. |
| 55 | `}` | Fin de la classe. |

## À retenir

- Rendre un comportement **paramétrable** (`getConf().getBoolean(...)`) évite de recompiler pour chaque variante du TP.
- Ne pas coder en dur `setNumReduceTasks` quand on veut piloter le parallélisme par `-D mapreduce.job.reduces`.
