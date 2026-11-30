# `CaParVille.java` — explication ligne à ligne

**Fichier source** : `tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/CaParVille.java`  
**En bref** : Job MapReduce complet (mapper + combiner + reducer) qui calcule le chiffre d'affaires cumulé par ville.

## Rôle du programme

Exercice « développer une tâche MapReduce » du TP1. Le programme lit les fichiers clients nettoyés par la collecte (`/data/clean/clients/part-*`, format `id;nom;ville;ca;…`) et produit, pour chaque ville, la somme des chiffres d'affaires.

- **Map** : `(position, ligne)` → `(ville, ca)`
- **Combine / Reduce** : `(ville, [ca1, ca2, …])` → `(ville, somme)` — la même classe sert de combiner et de reducer car l'addition est associative et commutative.

Lancement : `yarn jar clients.jar fr.orsys.hdd.tp1.CaParVille /data/clean/clients/part-* /data/out/ca_villes`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp1;` | Déclare le paquetage `fr.orsys.hdd.tp1` : la classe sera désignée sur la ligne de commande par son nom complet `fr.orsys.hdd.tp1.CaParVille`. |
| 3 | `import java.io.IOException;` | Importe `IOException`, exception déclarée par les méthodes `map` et `reduce` (écritures dans le contexte). |
| 5 | `import org.apache.hadoop.conf.Configured;` | Importe `Configured`, classe de base qui stocke une `Configuration` Hadoop et fournit `getConf()`. |
| 6 | `import org.apache.hadoop.fs.Path;` | Importe `Path`, qui représente un chemin HDFS (ou d'un autre système de fichiers Hadoop). |
| 7 | `import org.apache.hadoop.io.DoubleWritable;` | Importe `DoubleWritable`, version « sérialisable Hadoop » d'un `double` (utilisée pour le CA). |
| 8 | `import org.apache.hadoop.io.LongWritable;` | Importe `LongWritable` : la clé d'entrée fournie par `TextInputFormat` (position de la ligne en octets dans le fichier). |
| 9 | `import org.apache.hadoop.io.Text;` | Importe `Text`, chaîne de caractères UTF-8 sérialisable Hadoop. |
| 10 | `import org.apache.hadoop.mapreduce.Job;` | Importe `Job`, qui décrit et soumet un job MapReduce. |
| 11 | `import org.apache.hadoop.mapreduce.Mapper;` | Importe `Mapper`, classe de base des mappers (nouvelle API `org.apache.hadoop.mapreduce`). |
| 12 | `import org.apache.hadoop.mapreduce.Reducer;` | Importe `Reducer`, classe de base des reducers. |
| 13 | `import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;` | Importe `FileInputFormat`, qui permet de déclarer les chemins d'entrée du job. |
| 14 | `import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;` | Importe `FileOutputFormat`, qui permet de déclarer le répertoire de sortie. |
| 15 | `import org.apache.hadoop.util.Tool;` | Importe l'interface `Tool` : un programme Hadoop qui expose une méthode `run(String[])`. |
| 16 | `import org.apache.hadoop.util.ToolRunner;` | Importe `ToolRunner`, qui analyse les options génériques (`-D`, `-files`, `-libjars`…) avant d'appeler `run`. |
| 18–25 | `/**`<br>`* Exercice « développer une tâche MapReduce » : chiffre d'affaires par ville.`<br>`*`<br>`*   yarn jar clients.jar fr.orsys.hdd.tp1.CaParVille /data/clean/clients/part-* /data/out/ca_villes`<br>`*`<br>`* Map    : (position, "id;nom;ville;ca;...") -> (ville, ca)`<br>`* Reduce : (ville, [ca1, ca2, ...]) -> (ville, somme), également utilisé comme combiner.`<br>`*/` | Javadoc de la classe : objectif (CA par ville), ligne de commande de lancement, et schéma clé/valeur des phases map et reduce (le reducer sert aussi de combiner). |
| 26 | `public class CaParVille extends Configured implements Tool {` | Déclare la classe `CaParVille`, qui hérite de `Configured` (porte la configuration) et implémente `Tool` (méthode `run`). C'est le « driver » du job. |
| 28 | `public static class CaMapper extends Mapper<LongWritable, Text, Text, DoubleWritable> {` | Classe interne statique `CaMapper`. Les quatre paramètres de type de `Mapper` sont : clé d'entrée `LongWritable`, valeur d'entrée `Text`, clé de sortie `Text` (ville), valeur de sortie `DoubleWritable` (CA). `static` est indispensable : Hadoop instancie le mapper par réflexion, sans instance de la classe englobante. |
| 29 | `private final Text ville = new Text();` | Objet `Text` réutilisé pour la clé de sortie : on évite de créer un objet par ligne (bonne pratique MapReduce, le framework sérialise la valeur au moment du `write`). |
| 30 | `private final DoubleWritable ca = new DoubleWritable();` | Objet `DoubleWritable` réutilisé pour la valeur de sortie. |
| 32 | `@Override` | `@Override` : le compilateur vérifie qu'on redéfinit bien la méthode `map` de `Mapper`. |
| 33 | `protected void map(LongWritable off, Text ligne, Context ctx)` | Signature de `map`, appelée une fois par ligne : `off` est la position de la ligne, `ligne` son contenu, `ctx` le contexte qui permet d'écrire et d'accéder aux compteurs. |
| 34 | `throws IOException, InterruptedException {` | Exceptions possibles lors de l'écriture dans le contexte. |
| 35 | `String[] f = ligne.toString().split(";");` | Convertit la ligne en `String` et la découpe sur le séparateur `;` en un tableau de champs. |
| 36 | `if (f.length < 4) {` | Si la ligne a moins de 4 champs (le CA est le 4e, indice 3)… |
| 37 | `return;` | … on l'ignore : `return` passe à la ligne suivante. |
| 38 | `}` | Fin du `if`. |
| 39 | `try {` | Bloc `try` : la conversion du CA peut échouer. |
| 40 | `ca.set(Double.parseDouble(f[3]));` | Convertit le 4e champ en `double` et le place dans l'objet réutilisé `ca`. |
| 41 | `} catch (NumberFormatException e) {` | Si le texte n'est pas un nombre, `parseDouble` lève `NumberFormatException`… |
| 42 | `ctx.getCounter("CaParVille", "CA_ILLISIBLE").increment(1);` | … on incrémente un compteur personnalisé (groupe `CaParVille`, nom `CA_ILLISIBLE`), visible dans la console et l'historique du job… |
| 43 | `return;` | … et on ignore la ligne. |
| 44 | `}` | Fin du `try`/`catch`. |
| 45 | `ville.set(f[2]);` | Place la ville (3e champ, indice 2) dans la clé réutilisée. |
| 46 | `ctx.write(ville, ca);` | Émet le couple `(ville, ca)`. Il sera trié et regroupé par ville pendant le shuffle. |
| 47 | `}` | Fin de `map`. |
| 48 | `}` | Fin de la classe `CaMapper`. |
| 50 | `public static class SommeReducer extends Reducer<Text, DoubleWritable, Text, DoubleWritable> {` | Classe interne statique `SommeReducer` : entrée `(Text, DoubleWritable)`, sortie `(Text, DoubleWritable)`. Entrée et sortie ont les mêmes types, ce qui permet de l'utiliser aussi comme combiner. |
| 51 | `private final DoubleWritable somme = new DoubleWritable();` | Objet réutilisé pour la valeur de sortie. |
| 53 | `@Override` | Redéfinition de la méthode `reduce`. |
| 54 | `protected void reduce(Text ville, Iterable<DoubleWritable> vals, Context ctx)` | `reduce` est appelée une fois par ville, avec un itérable sur tous les CA de cette ville. |
| 55 | `throws IOException, InterruptedException {` | Exceptions possibles lors de l'écriture. |
| 56 | `double total = 0;` | Initialise l'accumulateur. |
| 57 | `for (DoubleWritable v : vals) {` | Parcourt les valeurs (attention : Hadoop réutilise le même objet `v` à chaque itération, on ne doit pas le conserver). |
| 58 | `total += v.get();` | Ajoute la valeur courante au total (`get()` renvoie le `double`). |
| 59 | `}` | Fin de la boucle. |
| 60 | `somme.set(Math.round(total * 100.0) / 100.0);` | Arrondit le total à 2 décimales (`Math.round(x * 100) / 100.0`). Comme cette classe sert aussi de combiner, les sommes partielles sont arrondies elles aussi ; c'est sans effet notable ici car les CA ont déjà 2 décimales. |
| 61 | `ctx.write(ville, somme);` | Émet `(ville, somme)`. |
| 62 | `}` | Fin de `reduce`. |
| 63 | `}` | Fin de la classe `SommeReducer`. |
| 65 | `@Override` | Redéfinition de `run` (méthode de l'interface `Tool`). |
| 66 | `public int run(String[] args) throws Exception {` | `run` reçoit les arguments restants après analyse des options génériques par `ToolRunner` ; elle renvoie le code de sortie. |
| 67 | `if (args.length != 2) {` | Contrôle du nombre d'arguments : il en faut exactement deux (entrée, sortie). |
| 68 | `System.err.println("Usage : CaParVille <entrée> <sortie>");` | Sinon, affiche l'usage sur la sortie d'erreur… |
| 69 | `return 2;` | … et renvoie le code 2 (erreur d'utilisation). |
| 70 | `}` | Fin du `if`. |
| 71 | `getConf().setIfUnset("mapreduce.output.textoutputformat.separator", ";");` | Fixe le séparateur clé/valeur du fichier de sortie à `;` (au lieu de la tabulation par défaut), **sauf** si l'utilisateur l'a déjà défini avec `-D` (`setIfUnset`). |
| 72 | `Job job = Job.getInstance(getConf(), "ca-par-ville");` | Crée le job avec la configuration courante et un nom (`ca-par-ville`) affiché dans YARN et le JobHistory. |
| 73 | `job.setJarByClass(CaParVille.class);` | Indique la classe qui permet de retrouver le jar à envoyer sur le cluster. |
| 74 | `job.setMapperClass(CaMapper.class);` | Déclare la classe du mapper. |
| 75 | `job.setCombinerClass(SommeReducer.class);` | Déclare le combiner : un « mini-reduce » exécuté côté map pour réduire le volume transféré pendant le shuffle. |
| 76 | `job.setReducerClass(SommeReducer.class);` | Déclare le reducer. |
| 77 | `job.setOutputKeyClass(Text.class);` | Type des clés de sortie (`Text`). Sans `setMapOutputKeyClass`, il vaut aussi pour la sortie du map. |
| 78 | `job.setOutputValueClass(DoubleWritable.class);` | Type des valeurs de sortie (`DoubleWritable`), valable aussi pour la sortie du map. |
| 79 | `FileInputFormat.addInputPath(job, new Path(args[0]));` | Ajoute le chemin d'entrée (premier argument). Les motifs comme `part-*` sont acceptés. |
| 80 | `FileOutputFormat.setOutputPath(job, new Path(args[1]));` | Définit le répertoire de sortie (second argument). Il ne doit pas exister : sinon le job échoue avant de démarrer. |
| 81 | `boolean ok = job.waitForCompletion(true);` | Soumet le job à YARN et attend la fin ; `true` affiche la progression et les compteurs dans la console. Renvoie `true` si le job a réussi. |
| 82 | `Resultats.afficher(job);` | Affiche l'identifiant, l'état et les principaux compteurs du job (classe utilitaire `Resultats` du TP). |
| 83 | `return ok ? 0 : 1;` | Renvoie 0 en cas de succès, 1 sinon. |
| 84 | `}` | Fin de `run`. |
| 86 | `public static void main(String[] args) throws Exception {` | Point d'entrée Java. |
| 87 | `System.exit(ToolRunner.run(new CaParVille(), args));` | `ToolRunner.run` analyse les options génériques, injecte la configuration dans une nouvelle instance de `CaParVille`, appelle `run`, et `System.exit` renvoie son code au shell. |
| 88 | `}` | Fin de `main`. |
| 89 | `}` | Fin de la classe `CaParVille`. |

## À retenir

- Patron classique d'un driver Hadoop : `extends Configured implements Tool` + `ToolRunner.run`, qui rend les options `-D` utilisables sans code supplémentaire.
- Mapper et reducer en classes internes **statiques**.
- Objets `Writable` réutilisés pour limiter la création d'objets.
- Un reducer peut servir de combiner si l'opération est associative et commutative et si ses types d'entrée et de sortie sont identiques.
- Compteur personnalisé `CA_ILLISIBLE` pour suivre les lignes ignorées.
