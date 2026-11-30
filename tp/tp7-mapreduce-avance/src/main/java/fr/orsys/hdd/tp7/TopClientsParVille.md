# `TopClientsParVille.java` — explication ligne à ligne

**Fichier source** : `tp/tp7-mapreduce-avance/src/main/java/fr/orsys/hdd/tp7/TopClientsParVille.java`  
**En bref** : Tri secondaire : les N clients au plus gros montant de commandes dans chaque ville, grâce à une clé composite, un partitionneur et un comparateur de regroupement.

## Rôle du programme

Entrée : la sortie de `JointureClientsCommandes` (`id;ville;nb_commandes;montant_total`). Sortie : `ville;rang;id;montant_total`.

Les trois réglages du **tri secondaire** :
1. **partitionneur** sur la ville seule → toutes les clés d'une ville vont au même reducer ;
2. **comparateur de tri** = ordre naturel de `VilleMontantWritable` (ville, puis montant décroissant) ;
3. **comparateur de regroupement** sur la ville seule → **un** appel de `reduce()` par ville, qui reçoit les clients déjà triés : il suffit de garder les N premiers.

Lancement : `yarn jar tp7.jar fr.orsys.hdd.tp7.TopClientsParVille [-D hdd.top=3] <jointure> <sortie>`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp7;` | Déclare le paquetage `fr.orsys.hdd.tp7`. |
| 3 | `import java.io.IOException;` | Importe `IOException`. |
| 4 | `import java.util.Locale;` | Importe `Locale`. |
| 6 | `import org.apache.hadoop.conf.Configured;` | Importe `Configured`. |
| 7 | `import org.apache.hadoop.fs.Path;` | Importe `Path`. |
| 8 | `import org.apache.hadoop.io.LongWritable;` | Importe `LongWritable`. |
| 9 | `import org.apache.hadoop.io.NullWritable;` | Importe `NullWritable`. |
| 10 | `import org.apache.hadoop.io.Text;` | Importe `Text`. |
| 11 | `import org.apache.hadoop.io.WritableComparable;` | Importe `WritableComparable` (type des clés comparées). |
| 12 | `import org.apache.hadoop.io.WritableComparator;` | Importe `WritableComparator`, classe de base des comparateurs de clés Hadoop. |
| 13 | `import org.apache.hadoop.mapreduce.Job;` | Importe `Job`. |
| 14 | `import org.apache.hadoop.mapreduce.Mapper;` | Importe `Mapper`. |
| 15 | `import org.apache.hadoop.mapreduce.Partitioner;` | Importe `Partitioner`, qui décide vers quel reducer part chaque clé. |
| 16 | `import org.apache.hadoop.mapreduce.Reducer;` | Importe `Reducer`. |
| 17 | `import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;` | Importe `FileInputFormat`. |
| 18 | `import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;` | Importe `FileOutputFormat`. |
| 19 | `import org.apache.hadoop.util.Tool;` | Importe `Tool`. |
| 20 | `import org.apache.hadoop.util.ToolRunner;` | Importe `ToolRunner`. |
| 22–34 | `/**`<br>`* Tri secondaire : les N plus gros clients (montant des commandes) de chaque ville.`<br>`*`<br>`*   yarn jar tp7.jar fr.orsys.hdd.tp7.TopClientsParVille [-D hdd.top=3] <jointure> <sortie>`<br>`*`<br>`* Entrée : sortie de JointureClientsCommandes (id;ville;nb_commandes;montant_total).`<br>`* Les trois réglages du tri secondaire :`<br>`*   1. partitionneur       : sur la ville seule  -> toute une ville va au même reducer ;`<br>`*   2. comparateur de tri  : (ville, montant décroissant) = ordre naturel de la clé ;`<br>`*   3. comparateur de regroupement : sur la ville seule -> UN appel de reduce() par ville,`<br>`*      qui reçoit les montants déjà triés : il suffit de garder les N premiers.`<br>`* Sortie : ville;rang;id;montant_total`<br>`*/` | Javadoc : objectif (top N par ville), ligne de lancement avec `hdd.top`, format d'entrée, rôle des trois réglages du tri secondaire, et format de sortie. |
| 35 | `public class TopClientsParVille extends Configured implements Tool {` | Déclare le driver `TopClientsParVille`. |
| 37 | `public static class TopMapper extends Mapper<LongWritable, Text, VilleMontantWritable, Text> {` | Mapper : sortie `(VilleMontantWritable, Text)` — la clé composite et l'identifiant client. |
| 38 | `private final VilleMontantWritable cle = new VilleMontantWritable();` | Clé composite réutilisée. |
| 39 | `private final Text client = new Text();` | Valeur réutilisée : identifiant client. |
| 41 | `@Override` | Redéfinition de `map`. |
| 42 | `protected void map(LongWritable pos, Text valeur, Context ctx)` | Appelée pour chaque ligne de la jointure. |
| 43 | `throws IOException, InterruptedException {` | Exceptions possibles. |
| 44 | `String[] f = valeur.toString().split(";");` | Découpe sur `;`. |
| 45 | `if (f.length != 4) {` | Ignore les lignes qui n'ont pas 4 champs… |
| 46 | `return;` | … sortie immédiate. |
| 47 | `}` | Fin du `if`. |
| 48 | `cle.set(f[1], Double.parseDouble(f[3]));` | Clé = (ville = 2e champ, montant total = 4e champ converti en `double`). Le montant est placé **dans la clé** pour que le framework trie dessus. |
| 49 | `client.set(f[0]);` | Valeur = identifiant client (1er champ). |
| 50 | `ctx.write(cle, client);` | Émet `((ville, montant), id)`. |
| 51 | `}` | Fin de `map`. |
| 52 | `}` | Fin du mapper. |
| 54 | `/** 1. Partitionneur : la ville seule décide du reducer. */` | Javadoc : réglage 1, le partitionneur ne regarde que la ville. |
| 55 | `public static class VillePartitioner extends Partitioner<VilleMontantWritable, Text> {` | Déclare `VillePartitioner`, sous-classe de `Partitioner<clé, valeur>`. |
| 56 | `@Override` | Redéfinition de `getPartition`. |
| 57 | `public int getPartition(VilleMontantWritable cle, Text valeur, int nbReducers) {` | Reçoit la clé, la valeur et le nombre de reducers ; renvoie un numéro de reducer entre 0 et `nbReducers - 1`. |
| 58 | `return (cle.getVille().hashCode() & Integer.MAX_VALUE) % nbReducers;` | Hachage de la **ville seule** ; `& Integer.MAX_VALUE` annule le bit de signe (un `hashCode` peut être négatif) avant le modulo. |
| 59 | `}` | Fin de `getPartition`. |
| 60 | `}` | Fin du partitionneur. |
| 62 | `/** 3. Regroupement : deux clés de la même ville appartiennent au même groupe. */` | Javadoc : réglage 3, deux clés de la même ville appartiennent au même groupe. |
| 63 | `public static class VilleGroupingComparator extends WritableComparator {` | Déclare `VilleGroupingComparator`, sous-classe de `WritableComparator`. |
| 64 | `public VilleGroupingComparator() {` | Constructeur public sans argument (Hadoop l'instancie par réflexion)… |
| 65 | `super(VilleMontantWritable.class, true);` | … qui indique la classe des clés et `true` : le comparateur créera des instances pour désérialiser les clés avant de les comparer. |
| 66 | `}` | Fin du constructeur. |
| 68 | `@Override` | Redéfinition de `compare`. |
| 69 | `@SuppressWarnings("rawtypes")` | Supprime l'avertissement du compilateur dû au type brut `WritableComparable` (sans paramètre de type) de la signature héritée. |
| 70 | `public int compare(WritableComparable a, WritableComparable b) {` | Compare deux clés désérialisées. |
| 71 | `return ((VilleMontantWritable) a).getVille().compareTo(((VilleMontantWritable) b).getVille());` | Les convertit en `VilleMontantWritable` et ne compare **que** les villes : deux clés de même ville sont « égales » pour le regroupement. |
| 72 | `}` | Fin de `compare`. |
| 73 | `}` | Fin du comparateur. |
| 75 | `public static class TopReducer extends Reducer<VilleMontantWritable, Text, NullWritable, Text> {` | Reducer : entrée `(VilleMontantWritable, Text)`, sortie `(NullWritable, Text)`. |
| 76 | `private final Text sortie = new Text();` | Valeur de sortie réutilisée. |
| 77 | `private int top;` | Nombre de clients à garder par ville. |
| 79 | `@Override` | Redéfinition de `setup`. |
| 80 | `protected void setup(Context ctx) {` | Appelée une fois au début de la tâche reduce. |
| 81 | `top = ctx.getConfiguration().getInt("hdd.top", 3);` | Lit `hdd.top` dans la configuration (3 par défaut). |
| 82 | `}` | Fin de `setup`. |
| 84 | `@Override` | Redéfinition de `reduce`. |
| 85 | `protected void reduce(VilleMontantWritable cle, Iterable<Text> clients, Context ctx)` | Appelée **une fois par ville** grâce au comparateur de regroupement ; les clients arrivent triés par montant décroissant. |
| 86 | `throws IOException, InterruptedException {` | Exceptions possibles. |
| 87 | `int rang = 0;` | Rang courant. |
| 88 | `for (Text client : clients) {` | Parcourt les clients de la ville. |
| 89 | `rang++;` | Incrémente le rang. |
| 90 | `// la clé est mise à jour à chaque valeur : cle.getMontant() est celui de ce client` | Commentaire : Hadoop met à jour l'objet clé à chaque valeur ; `cle.getMontant()` est donc le montant **du client courant**, pas celui de la première clé du groupe. |
| 91 | `sortie.set(String.format(Locale.ROOT, "%s;%d;%s;%.2f", cle.getVille(), rang, client, cle.getMontant()));` | Formate `ville;rang;id;montant` (2 décimales, `Locale.ROOT`). |
| 92 | `ctx.write(NullWritable.get(), sortie);` | Émet la ligne avec une clé vide. |
| 93 | `if (rang == top) {` | Quand on a atteint N… |
| 94 | `break;` | … on sort de la boucle : les clients suivants sont ignorés. |
| 95 | `}` | Fin du `if`. |
| 96 | `}` | Fin de la boucle. |
| 97 | `}` | Fin de `reduce`. |
| 98 | `}` | Fin du reducer. |
| 100 | `@Override` | Redéfinition de `run`. |
| 101 | `public int run(String[] args) throws Exception {` | Méthode principale du driver. |
| 102 | `if (args.length != 2) {` | Deux arguments attendus… |
| 103 | `System.err.println("Usage : TopClientsParVille [-D hdd.top=3] <jointure> <sortie>");` | … sinon affiche l'usage… |
| 104 | `return 2;` | … et renvoie 2. |
| 105 | `}` | Fin du `if`. |
| 106 | `Job job = Job.getInstance(getConf(), "top-clients-par-ville");` | Crée le job `top-clients-par-ville`. |
| 107 | `job.setJarByClass(TopClientsParVille.class);` | Désigne le jar. |
| 108 | `job.setMapperClass(TopMapper.class);` | Déclare le mapper. |
| 109 | `job.setPartitionerClass(VillePartitioner.class);             // 1` | Réglage 1 : déclare le partitionneur par ville. |
| 110 | `// 2 : tri = ordre naturel de VilleMontantWritable (compareTo)` | Commentaire, réglage 2 : aucun comparateur de tri à déclarer, l'ordre naturel de la clé (`compareTo`) est utilisé. |
| 111 | `job.setGroupingComparatorClass(VilleGroupingComparator.class); // 3` | Réglage 3 : déclare le comparateur de regroupement par ville. |
| 112 | `job.setReducerClass(TopReducer.class);` | Déclare le reducer. |
| 113 | `job.setMapOutputKeyClass(VilleMontantWritable.class);` | Type de la clé intermédiaire : la clé composite. |
| 114 | `job.setMapOutputValueClass(Text.class);` | Type de la valeur intermédiaire. |
| 115 | `job.setOutputKeyClass(NullWritable.class);` | Type de la clé finale. |
| 116 | `job.setOutputValueClass(Text.class);` | Type de la valeur finale. |
| 117 | `FileInputFormat.addInputPath(job, new Path(args[0]));` | Chemin d'entrée (sortie de la jointure). |
| 118 | `FileOutputFormat.setOutputPath(job, new Path(args[1]));` | Répertoire de sortie. |
| 119 | `boolean ok = job.waitForCompletion(true);` | Soumet le job et attend la fin. |
| 120 | `Resultats.afficher(job);` | Affiche identifiant, état et compteurs. |
| 121 | `return ok ? 0 : 1;` | Code de sortie. |
| 122 | `}` | Fin de `run`. |
| 124 | `public static void main(String[] args) throws Exception {` | Point d'entrée Java. |
| 125 | `System.exit(ToolRunner.run(new TopClientsParVille(), args));` | Délègue à `ToolRunner` et transmet le code de sortie. |
| 126 | `}` | Fin de `main`. |
| 127 | `}` | Fin de la classe. |

## À retenir

- Tri secondaire = **clé composite** + **partitionneur** sur la partie « naturelle » + **comparateur de regroupement** sur cette même partie ; le tri sur la clé complète ordonne les valeurs.
- Le framework trie les valeurs à votre place : pas besoin de tout charger en mémoire dans le reducer.
- L'objet clé change pendant le parcours des valeurs d'un groupe.
