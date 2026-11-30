# `JointureClientsCommandes.java` — explication ligne à ligne

**Fichier source** : `tp/tp7-mapreduce-avance/src/main/java/fr/orsys/hdd/tp7/JointureClientsCommandes.java`  
**En bref** : Jointure côté reduce entre les clients (sortie de la collecte du TP1) et les commandes, avec `MultipleInputs` et des valeurs étiquetées.

## Rôle du programme

Principe de la **jointure côté reduce** :
- `MultipleInputs` associe un mapper différent à chaque source ; chaque mapper émet l'identifiant client comme clé et **étiquette** sa valeur :
  - clients (`id;nom;ville;ca;segment;canal;date`) → `(id, "C|ville")` ;
  - commandes (`id_commande;id_client;date;montant`) → `(id_client, "V|montant")` ;
- le shuffle regroupe par identifiant client toutes les valeurs des deux sources ;
- le reducer sépare les deux côtés grâce à l'étiquette et émet `id;ville;nb_commandes;montant_total` (**jointure interne**).

Des compteurs mesurent les cas non joints : commandes dont le client est inconnu (« orphelines ») et clients sans commande.

Lancement : `yarn jar tp7.jar fr.orsys.hdd.tp7.JointureClientsCommandes <clients> <commandes> <sortie>`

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
| 9 | `import org.apache.hadoop.io.NullWritable;` | Importe `NullWritable` (clé de sortie vide). |
| 10 | `import org.apache.hadoop.io.Text;` | Importe `Text`. |
| 11 | `import org.apache.hadoop.mapreduce.Counters;` | Importe `Counters`. |
| 12 | `import org.apache.hadoop.mapreduce.Job;` | Importe `Job`. |
| 13 | `import org.apache.hadoop.mapreduce.Mapper;` | Importe `Mapper`. |
| 14 | `import org.apache.hadoop.mapreduce.Reducer;` | Importe `Reducer`. |
| 15 | `import org.apache.hadoop.mapreduce.lib.input.MultipleInputs;` | Importe `MultipleInputs`, qui associe à chaque chemin d'entrée son propre format et son propre mapper. |
| 16 | `import org.apache.hadoop.mapreduce.lib.input.TextInputFormat;` | Importe `TextInputFormat`, le format d'entrée texte ligne par ligne. |
| 17 | `import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;` | Importe `FileOutputFormat`. |
| 18 | `import org.apache.hadoop.util.Tool;` | Importe `Tool`. |
| 19 | `import org.apache.hadoop.util.ToolRunner;` | Importe `ToolRunner`. |
| 21–32 | `/**`<br>`* Jointure côté reduce entre les clients collectés au TP1 et les commandes.`<br>`*`<br>`*   yarn jar tp7.jar fr.orsys.hdd.tp7.JointureClientsCommandes <clients> <commandes> <sortie>`<br>`*`<br>`* MultipleInputs : un mapper par source, chacun ÉTIQUETTE ses enregistrements.`<br>`*   clients   (id;nom;ville;ca;segment;canal;date)     -> (id, "C\|ville")`<br>`*   commandes (id_commande;id_client;date;montant)     -> (id_client, "V\|montant")`<br>`* Reduce (par identifiant client) : sépare les deux côtés et émet`<br>`*   id;ville;nb_commandes;montant_total   (jointure interne)`<br>`* Compteurs : commandes sans client connu (orphelines), clients sans commande.`<br>`*/` | Javadoc : principe de la jointure côté reduce, ligne de lancement, étiquetage des deux sources (`C\|ville`, `V\|montant`), format de sortie (jointure interne) et compteurs d'anomalies. |
| 33 | `public class JointureClientsCommandes extends Configured implements Tool {` | Déclare le driver `JointureClientsCommandes`. |
| 35 | `public enum Jointure { CLIENTS_LUS, COMMANDES_LUES, CLIENTS_JOINTS, CLIENTS_SANS_COMMANDE, COMMANDES_ORPHELINES }` | Énumération des compteurs du job : clients lus, commandes lues, clients joints, clients sans commande, commandes orphelines. |
| 37 | `public static class ClientsJoinMapper extends Mapper<LongWritable, Text, Text, Text> {` | Mapper de la source **clients** : sortie `(Text, Text)`. |
| 38 | `private final Text id = new Text();` | Clé réutilisée : identifiant client. |
| 39 | `private final Text etiquette = new Text();` | Valeur réutilisée : valeur étiquetée. |
| 41 | `@Override` | Redéfinition de `map`. |
| 42 | `protected void map(LongWritable pos, Text valeur, Context ctx)` | Appelée pour chaque ligne du fichier clients. |
| 43 | `throws IOException, InterruptedException {` | Exceptions possibles. |
| 44 | `String[] f = valeur.toString().split(";", -1);` | Découpe sur `;` en conservant les champs vides. |
| 45 | `if (f.length != 7) {` | Les lignes clients nettoyées ont 7 champs ; les autres sont ignorées… |
| 46 | `return;` | … sortie immédiate. |
| 47 | `}` | Fin du `if`. |
| 48 | `id.set(f[0]);` | La clé est l'identifiant client (1er champ). |
| 49 | `etiquette.set("C\|" + f[2]);` | La valeur est la ville préfixée par l'étiquette `C\|` (« côté client »). |
| 50 | `ctx.write(id, etiquette);` | Émet `(id, "C\|ville")`. |
| 51 | `ctx.getCounter(Jointure.CLIENTS_LUS).increment(1);` | Compte un client lu. |
| 52 | `}` | Fin de `map`. |
| 53 | `}` | Fin du mapper clients. |
| 55 | `public static class CommandesJoinMapper extends Mapper<LongWritable, Text, Text, Text> {` | Mapper de la source **commandes** : sortie `(Text, Text)`, mêmes types que l'autre mapper (obligatoire : ils alimentent le même reducer). |
| 56 | `private final Text id = new Text();` | Clé réutilisée. |
| 57 | `private final Text etiquette = new Text();` | Valeur réutilisée. |
| 59 | `@Override` | Redéfinition de `map`. |
| 60 | `protected void map(LongWritable pos, Text valeur, Context ctx)` | Appelée pour chaque ligne du fichier commandes. |
| 61 | `throws IOException, InterruptedException {` | Exceptions possibles. |
| 62 | `String[] f = valeur.toString().split(";", -1);` | Découpe sur `;` en conservant les champs vides. |
| 63 | `if (f.length != 4 \|\| f[0].equals("id_commande")) {` | Ignore les lignes qui n'ont pas 4 champs et l'en-tête… |
| 64 | `return;` | … sortie immédiate. |
| 65 | `}` | Fin du `if`. |
| 66 | `id.set(f[1]);` | La clé est l'identifiant **client** de la commande (2e champ) : c'est la clé de jointure. |
| 67 | `etiquette.set("V\|" + f[3]);` | La valeur est le montant préfixé par l'étiquette `V\|` (« vente »). |
| 68 | `ctx.write(id, etiquette);` | Émet `(id_client, "V\|montant")`. |
| 69 | `ctx.getCounter(Jointure.COMMANDES_LUES).increment(1);` | Compte une commande lue. |
| 70 | `}` | Fin de `map`. |
| 71 | `}` | Fin du mapper commandes. |
| 73 | `public static class JointureReducer extends Reducer<Text, Text, NullWritable, Text> {` | Reducer de jointure : entrée `(Text, Text)`, sortie `(NullWritable, Text)`. |
| 74 | `private final Text sortie = new Text();` | Valeur de sortie réutilisée. |
| 76 | `@Override` | Redéfinition de `reduce`. |
| 77 | `protected void reduce(Text id, Iterable<Text> valeurs, Context ctx)` | Appelée une fois par identifiant client, avec toutes les valeurs étiquetées des deux sources. |
| 78 | `throws IOException, InterruptedException {` | Exceptions possibles. |
| 79 | `String ville = null;` | Ville du client ; reste `null` si aucune valeur `C\|` n'arrive (client inconnu). |
| 80 | `long nb = 0;` | Nombre de commandes du client. |
| 81 | `double total = 0;` | Montant total des commandes. |
| 82 | `for (Text v : valeurs) {                        // l'ordre des valeurs n'est PAS garanti` | Parcourt les valeurs. Le commentaire rappelle que l'ordre d'arrivée n'est **pas** garanti : la ville peut arriver après des commandes. |
| 83 | `String s = v.toString();` | Convertit la valeur en chaîne. |
| 84 | `if (s.startsWith("C\|")) {` | Si c'est une valeur côté client… |
| 85 | `if (ville == null) {` | … et que la ville n'est pas encore connue… |
| 86 | `ville = s.substring(2);                   // un client peut figurer dans plusieurs canaux` | … on retient la ville (sans l'étiquette, à partir du 3e caractère). Un client présent dans plusieurs canaux apparaît plusieurs fois : on garde la première occurrence. |
| 87 | `}` | Fin du `if` interne. |
| 88 | `} else {` | Sinon, c'est une commande… |
| 89 | `nb++;` | … on la compte… |
| 90 | `total += Double.parseDouble(s.substring(2));` | … et on ajoute son montant (texte après l'étiquette, converti en `double`). |
| 91 | `}` | Fin du `if`/`else`. |
| 92 | `}` | Fin de la boucle. |
| 93 | `if (ville == null) {` | Aucune ville : les commandes de cet identifiant n'ont pas de client connu… |
| 94 | `ctx.getCounter(Jointure.COMMANDES_ORPHELINES).increment(nb);` | … on ajoute leur nombre au compteur des commandes orphelines… |
| 95 | `return;` | … et rien n'est émis (jointure interne). |
| 96 | `}` | Fin du `if`. |
| 97 | `if (nb == 0) {` | Aucune commande : client sans commande… |
| 98 | `ctx.getCounter(Jointure.CLIENTS_SANS_COMMANDE).increment(1);` | … compté… |
| 99 | `return;` | … et non émis. |
| 100 | `}` | Fin du `if`. |
| 101 | `ctx.getCounter(Jointure.CLIENTS_JOINTS).increment(1);` | Les deux côtés sont présents : compte un client joint. |
| 102 | `sortie.set(String.format(Locale.ROOT, "%s;%s;%d;%.2f", id, ville, nb, total));` | Formate `id;ville;nb_commandes;montant_total` (montant à 2 décimales, point décimal grâce à `Locale.ROOT`). |
| 103 | `ctx.write(NullWritable.get(), sortie);` | Émet la ligne avec une clé vide : le fichier ne contient que la valeur. |
| 104 | `}` | Fin de `reduce`. |
| 105 | `}` | Fin du reducer. |
| 107 | `@Override` | Redéfinition de `run`. |
| 108 | `public int run(String[] args) throws Exception {` | Méthode principale du driver. |
| 109 | `if (args.length != 3) {` | Trois arguments attendus : clients, commandes, sortie… |
| 110 | `System.err.println("Usage : JointureClientsCommandes <clients> <commandes> <sortie>");` | … sinon affiche l'usage… |
| 111 | `return 2;` | … et renvoie 2. |
| 112 | `}` | Fin du `if`. |
| 113 | `Job job = Job.getInstance(getConf(), "jointure-clients-commandes");` | Crée le job `jointure-clients-commandes`. |
| 114 | `job.setJarByClass(JointureClientsCommandes.class);` | Désigne le jar. |
| 115 | `MultipleInputs.addInputPath(job, new Path(args[0]), TextInputFormat.class, ClientsJoinMapper.class);` | Associe au 1er chemin (clients) le format texte et le mapper `ClientsJoinMapper`. |
| 116 | `MultipleInputs.addInputPath(job, new Path(args[1]), TextInputFormat.class, CommandesJoinMapper.class);` | Associe au 2e chemin (commandes) le format texte et le mapper `CommandesJoinMapper`. Avec `MultipleInputs`, on n'appelle ni `setMapperClass` ni `FileInputFormat.addInputPath`. |
| 117 | `job.setReducerClass(JointureReducer.class);` | Déclare le reducer de jointure. |
| 118 | `job.setMapOutputKeyClass(Text.class);` | Type de la clé intermédiaire (identifiant client). |
| 119 | `job.setMapOutputValueClass(Text.class);` | Type de la valeur intermédiaire (valeur étiquetée). |
| 120 | `job.setOutputKeyClass(NullWritable.class);` | Type de la clé finale (`NullWritable`). |
| 121 | `job.setOutputValueClass(Text.class);` | Type de la valeur finale (`Text`). |
| 122 | `FileOutputFormat.setOutputPath(job, new Path(args[2]));` | Répertoire de sortie (3e argument). |
| 123 | `boolean ok = job.waitForCompletion(true);` | Soumet le job et attend la fin. |
| 124 | `Resultats.afficher(job);` | Affiche identifiant, état et compteurs standard. |
| 125 | `Counters c = job.getCounters();` | Récupère les compteurs du job. |
| 126 | `if (c != null) {` | S'ils sont disponibles… |
| 127 | `System.out.printf("JOINTURE clients_lus=%d commandes_lues=%d joints=%d sans_commande=%d orphelines=%d%n",` | … affiche la ligne de synthèse `JOINTURE …`… |
| 128 | `c.findCounter(Jointure.CLIENTS_LUS).getValue(),` | … clients lus… |
| 129 | `c.findCounter(Jointure.COMMANDES_LUES).getValue(),` | … commandes lues… |
| 130 | `c.findCounter(Jointure.CLIENTS_JOINTS).getValue(),` | … clients joints… |
| 131 | `c.findCounter(Jointure.CLIENTS_SANS_COMMANDE).getValue(),` | … clients sans commande… |
| 132 | `c.findCounter(Jointure.COMMANDES_ORPHELINES).getValue());` | … commandes orphelines. |
| 133 | `}` | Fin du `if`. |
| 134 | `return ok ? 0 : 1;` | Code de sortie. |
| 135 | `}` | Fin de `run`. |
| 137 | `public static void main(String[] args) throws Exception {` | Point d'entrée Java. |
| 138 | `System.exit(ToolRunner.run(new JointureClientsCommandes(), args));` | Délègue à `ToolRunner` et transmet le code de sortie. |
| 139 | `}` | Fin de `main`. |
| 140 | `}` | Fin de la classe. |

## À retenir

- Jointure côté reduce = **même clé** (la clé de jointure) émise par chaque source + **étiquette** dans la valeur pour savoir d'où elle vient.
- `MultipleInputs.addInputPath(job, chemin, format, mapper)` : un mapper par source.
- L'ordre des valeurs dans `reduce` n'est pas garanti : on accumule d'abord, on décide ensuite.
- Les compteurs rendent visibles les enregistrements non joints, sans fichier supplémentaire.
