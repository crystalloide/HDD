# `PanierMoyen.java` — explication ligne à ligne

**Fichier source** : `tp/tp7-mapreduce-avance/src/main/java/fr/orsys/hdd/tp7/PanierMoyen.java`  
**En bref** : Calcule le panier moyen par mois, avec trois variantes de combiner (juste, faux, aucun) pour montrer pourquoi on ne combine pas une moyenne naïvement.

## Rôle du programme

Entrée : les commandes `id_commande;id_client;date_commande;montant`. Sortie : `mois;panier_moyen;nb_commandes`.

- **Map** : `(position, ligne)` → `(mois, (montant, 1))`
- **Combiner** (option `-D hdd.combiner=…`) :
  - `juste` (défaut) : additionne les couples `(somme, nombre)` partiels ;
  - `faux` : remplace chaque groupe partiel par sa moyenne, comptée pour 1 — **à ne pas faire**, le reducer calcule alors une moyenne de moyennes et un nombre de commandes faux ;
  - `aucun` : pas de combiner.
- **Reduce** : additionne puis divise une seule fois.

Comparer les trois sorties et les compteurs `combine_in`/`combine_out` montre l'effet du combiner sur le volume transféré, et l'erreur introduite par la variante `faux`.

Lancement : `yarn jar tp7.jar fr.orsys.hdd.tp7.PanierMoyen [-D hdd.combiner=juste|faux|aucun] <entrée> <sortie>`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp7;` | Déclare le paquetage `fr.orsys.hdd.tp7`. |
| 3 | `import java.io.IOException;` | Importe `IOException`. |
| 4 | `import java.util.Locale;` | Importe `Locale` (format numérique de la sortie). |
| 6 | `import org.apache.hadoop.conf.Configured;` | Importe `Configured`. |
| 7 | `import org.apache.hadoop.fs.Path;` | Importe `Path`. |
| 8 | `import org.apache.hadoop.io.LongWritable;` | Importe `LongWritable` (clé d'entrée). |
| 9 | `import org.apache.hadoop.io.Text;` | Importe `Text`. |
| 10 | `import org.apache.hadoop.mapreduce.Job;` | Importe `Job`. |
| 11 | `import org.apache.hadoop.mapreduce.Mapper;` | Importe `Mapper`. |
| 12 | `import org.apache.hadoop.mapreduce.Reducer;` | Importe `Reducer` (classe de base du reducer et des combiners). |
| 13 | `import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;` | Importe `FileInputFormat`. |
| 14 | `import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;` | Importe `FileOutputFormat`. |
| 15 | `import org.apache.hadoop.util.Tool;` | Importe `Tool`. |
| 16 | `import org.apache.hadoop.util.ToolRunner;` | Importe `ToolRunner`. |
| 18–27 | `/**`<br>`* Panier moyen par mois, à partir des commandes (id_commande;id_client;date_commande;montant).`<br>`*`<br>`*   yarn jar tp7.jar fr.orsys.hdd.tp7.PanierMoyen [-D hdd.combiner=juste\|faux\|aucun] <entrée> <sortie>`<br>`*`<br>`* Map      : (position, ligne) -> (mois, (montant, 1))`<br>`* Combiner : additionne les (somme, nombre) partiels  [hdd.combiner=juste, défaut]`<br>`*            ou calcule une moyenne partielle          [hdd.combiner=faux : à NE PAS faire]`<br>`* Reduce   : additionne puis divise une seule fois -> mois;panier_moyen;nb_commandes`<br>`*/` | Javadoc : objet du job, ligne de lancement avec l'option `hdd.combiner`, et schéma clé/valeur de chaque phase (map, combiner juste ou faux, reduce). |
| 28 | `public class PanierMoyen extends Configured implements Tool {` | Déclare le driver `PanierMoyen` (`extends Configured implements Tool`). |
| 30 | `public static class CommandeMapper extends Mapper<LongWritable, Text, Text, SommeNombreWritable> {` | Mapper interne statique : entrée `(LongWritable, Text)`, sortie `(Text, SommeNombreWritable)`. |
| 31 | `private final Text mois = new Text();` | Clé réutilisée : le mois. |
| 32 | `private final SommeNombreWritable un = new SommeNombreWritable();` | Valeur réutilisée : le couple `(montant, 1)`. |
| 34 | `@Override` | Redéfinition de `map`. |
| 35 | `protected void map(LongWritable pos, Text valeur, Context ctx)` | Appelée pour chaque ligne de commande. |
| 36 | `throws IOException, InterruptedException {` | Exceptions possibles. |
| 37 | `String[] f = valeur.toString().split(";");` | Découpe la ligne sur `;`. |
| 38 | `if (f.length != 4 \|\| f[0].equals("id_commande")) {      // en-tête ou ligne mal formée` | Ignore les lignes qui n'ont pas 4 champs et la ligne d'en-tête (premier champ `id_commande`)… |
| 39 | `return;` | … en sortant immédiatement. |
| 40 | `}` | Fin du `if`. |
| 41 | `double montant;` | Déclare la variable du montant. |
| 42 | `try {` | Bloc `try` pour la conversion. |
| 43 | `montant = Double.parseDouble(f[3]);` | Convertit le 4e champ en `double`. |
| 44 | `} catch (NumberFormatException e) {` | En cas de montant non numérique… |
| 45 | `ctx.getCounter("PanierMoyen", "MONTANT_ILLISIBLE").increment(1);` | … incrémente le compteur `PanierMoyen / MONTANT_ILLISIBLE`… |
| 46 | `return;` | … et ignore la ligne. |
| 47 | `}` | Fin du `try`/`catch`. |
| 48 | `mois.set(f[2].substring(0, 7));                          // aaaa-mm` | Le mois est formé des 7 premiers caractères de la date (`aaaa-mm`). |
| 49 | `un.set(montant, 1);` | Prépare la valeur `(montant, 1)` : une commande. |
| 50 | `ctx.write(mois, un);` | Émet `(mois, (montant, 1))`. |
| 51 | `}` | Fin de `map`. |
| 52 | `}` | Fin du mapper. |
| 54 | `/** Combiner correct : il additionne, il ne divise pas. */` | Javadoc : le combiner correct additionne, il ne divise pas. |
| 55 | `public static class SommeCombiner` | Déclare `SommeCombiner`… |
| 56 | `extends Reducer<Text, SommeNombreWritable, Text, SommeNombreWritable> {` | … sous-classe de `Reducer` dont les types d'entrée et de sortie sont **identiques** (`Text`, `SommeNombreWritable`), condition indispensable pour un combiner. |
| 57 | `private final SommeNombreWritable total = new SommeNombreWritable();` | Valeur réutilisée pour le total partiel. |
| 59 | `@Override` | Redéfinition de `reduce`. |
| 60 | `protected void reduce(Text cle, Iterable<SommeNombreWritable> vals, Context ctx)` | Appelée pour chaque mois, sur une partie seulement des données (celles d'une tâche map). |
| 61 | `throws IOException, InterruptedException {` | Exceptions possibles. |
| 62 | `total.set(0, 0);` | Remet le total à zéro (l'objet est réutilisé d'un appel à l'autre). |
| 63 | `for (SommeNombreWritable v : vals) {` | Parcourt les valeurs partielles… |
| 64 | `total.ajouter(v);` | … et les additionne. |
| 65 | `}` | Fin de la boucle. |
| 66 | `ctx.write(cle, total);` | Émet `(mois, (somme partielle, nombre partiel))`. Aucune information n'est perdue. |
| 67 | `}` | Fin de `reduce`. |
| 68 | `}` | Fin de `SommeCombiner`. |
| 70–73 | `/**`<br>`* Combiner FAUX, pour la démonstration : il remplace chaque groupe partiel par`<br>`* sa moyenne (comptée pour 1). Le reducer calcule alors une moyenne de moyennes.`<br>`*/` | Javadoc : combiner volontairement **faux**, pour la démonstration : chaque groupe partiel est remplacé par sa moyenne comptée pour 1, et le reducer calcule une moyenne de moyennes. |
| 74 | `public static class MoyenneNaiveCombiner` | Déclare `MoyenneNaiveCombiner`… |
| 75 | `extends Reducer<Text, SommeNombreWritable, Text, SommeNombreWritable> {` | … mêmes types d'entrée et de sortie que le combiner juste. |
| 76 | `private final SommeNombreWritable moyenne = new SommeNombreWritable();` | Valeur réutilisée pour la moyenne partielle. |
| 78 | `@Override` | Redéfinition de `reduce`. |
| 79 | `protected void reduce(Text cle, Iterable<SommeNombreWritable> vals, Context ctx)` | Appelée pour chaque mois, sur des données partielles. |
| 80 | `throws IOException, InterruptedException {` | Exceptions possibles. |
| 81 | `SommeNombreWritable total = new SommeNombreWritable();` | Crée un accumulateur neuf. |
| 82 | `for (SommeNombreWritable v : vals) {` | Parcourt les valeurs partielles… |
| 83 | `total.ajouter(v);` | … et les additionne. |
| 84 | `}` | Fin de la boucle. |
| 85 | `moyenne.set(total.moyenne(), 1);` | **L'erreur** : remplace le groupe par `(moyenne partielle, 1)`. Le reducer pondérera de la même façon un groupe de 3 commandes et un groupe de 3 000, et le nombre de commandes devient le nombre de groupes. |
| 86 | `ctx.write(cle, moyenne);` | Émet cette valeur faussée. |
| 87 | `}` | Fin de `reduce`. |
| 88 | `}` | Fin de `MoyenneNaiveCombiner`. |
| 90 | `public static class MoyenneReducer extends Reducer<Text, SommeNombreWritable, Text, Text> {` | Reducer final : entrée `(Text, SommeNombreWritable)`, sortie `(Text, Text)`. |
| 91 | `private final Text resultat = new Text();` | Valeur de sortie réutilisée (texte). |
| 93 | `@Override` | Redéfinition de `reduce`. |
| 94 | `protected void reduce(Text mois, Iterable<SommeNombreWritable> vals, Context ctx)` | Appelée une fois par mois avec toutes les valeurs (brutes ou pré-agrégées par le combiner). |
| 95 | `throws IOException, InterruptedException {` | Exceptions possibles. |
| 96 | `SommeNombreWritable total = new SommeNombreWritable();` | Accumulateur neuf. |
| 97 | `for (SommeNombreWritable v : vals) {` | Parcourt les valeurs… |
| 98 | `total.ajouter(v);` | … et les additionne. |
| 99 | `}` | Fin de la boucle. |
| 100 | `resultat.set(String.format(Locale.ROOT, "%.2f;%d", total.moyenne(), total.getNombre()));` | Calcule **une seule fois** la moyenne et formate `panier_moyen;nb_commandes` (2 décimales, point décimal grâce à `Locale.ROOT`). |
| 101 | `ctx.write(mois, resultat);` | Émet `(mois, "moyenne;nombre")` ; avec le séparateur `;`, la ligne de sortie devient `mois;moyenne;nombre`. |
| 102 | `}` | Fin de `reduce`. |
| 103 | `}` | Fin de `MoyenneReducer`. |
| 105 | `@Override` | Redéfinition de `run`. |
| 106 | `public int run(String[] args) throws Exception {` | Méthode principale du driver. |
| 107 | `if (args.length != 2) {` | Deux arguments attendus… |
| 108 | `System.err.println("Usage : PanierMoyen [-D hdd.combiner=juste\|faux\|aucun] <entrée> <sortie>");` | … sinon affiche l'usage… |
| 109 | `return 2;` | … et renvoie 2. |
| 110 | `}` | Fin du `if`. |
| 111 | `getConf().setIfUnset("mapreduce.output.textoutputformat.separator", ";");` | Séparateur clé/valeur de sortie fixé à `;`, sauf s'il est défini en ligne de commande. |
| 112 | `String combiner = getConf().get("hdd.combiner", "juste");` | Lit l'option `hdd.combiner` (valeur par défaut : `juste`). |
| 113 | `Job job = Job.getInstance(getConf(), "panier-moyen-" + combiner);` | Crée le job ; son nom inclut la variante (`panier-moyen-juste`, …) pour la retrouver dans l'historique. |
| 114 | `job.setJarByClass(PanierMoyen.class);` | Désigne le jar. |
| 115 | `job.setMapperClass(CommandeMapper.class);` | Déclare le mapper. |
| 116 | `if (combiner.equals("juste")) {` | Variante `juste`… |
| 117 | `job.setCombinerClass(SommeCombiner.class);` | … combiner `SommeCombiner`. |
| 118 | `} else if (combiner.equals("faux")) {` | Variante `faux`… |
| 119 | `job.setCombinerClass(MoyenneNaiveCombiner.class);` | … combiner `MoyenneNaiveCombiner`. |
| 120 | `}` | Fin du `if` : toute autre valeur (par exemple `aucun`) laisse le job sans combiner. |
| 121 | `job.setReducerClass(MoyenneReducer.class);` | Déclare le reducer. |
| 122 | `job.setMapOutputKeyClass(Text.class);` | Type de la clé **intermédiaire** (sortie du map). |
| 123 | `job.setMapOutputValueClass(SommeNombreWritable.class);   // type intermédiaire != type de sortie` | Type de la valeur intermédiaire : `SommeNombreWritable`. Il faut le déclarer explicitement car il diffère du type de sortie finale (`Text`), comme le rappelle le commentaire. |
| 124 | `job.setOutputKeyClass(Text.class);` | Type de la clé de sortie finale. |
| 125 | `job.setOutputValueClass(Text.class);` | Type de la valeur de sortie finale. |
| 126 | `FileInputFormat.addInputPath(job, new Path(args[0]));` | Chemin d'entrée. |
| 127 | `FileOutputFormat.setOutputPath(job, new Path(args[1]));` | Répertoire de sortie. |
| 128 | `boolean ok = job.waitForCompletion(true);` | Soumet le job et attend la fin. |
| 129 | `Resultats.afficher(job);` | Affiche identifiant, état et compteurs (dont `combine_in`/`combine_out`). |
| 130 | `System.out.println("HDD_COMBINER=" + combiner);` | Rappelle la variante utilisée (`HDD_COMBINER=…`). |
| 131 | `return ok ? 0 : 1;` | Code de sortie : 0 si succès, 1 sinon. |
| 132 | `}` | Fin de `run`. |
| 134 | `public static void main(String[] args) throws Exception {` | Point d'entrée Java. |
| 135 | `System.exit(ToolRunner.run(new PanierMoyen(), args));` | Délègue à `ToolRunner` (options `-D`) et transmet le code de sortie. |
| 136 | `}` | Fin de `main`. |
| 137 | `}` | Fin de la classe. |

## À retenir

- Un combiner doit produire un résultat **identique** qu'il soit exécuté 0, 1 ou plusieurs fois : Hadoop ne garantit pas son exécution.
- Moyenne : transporter `(somme, nombre)`, diviser une seule fois dans le reducer.
- Quand le type de valeur intermédiaire diffère du type final, déclarer `setMapOutputKeyClass` / `setMapOutputValueClass`.
