# `ClientsMapper.java` — explication ligne à ligne

**Fichier source** : `tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/ClientsMapper.java`  
**En bref** : Mapper du job « nombre de clients par ville » : émet `(ville, 1)` pour chaque ligne client.

## Rôle du programme

Code du support de cours, utilisé avec `ClientsParVille` (driver) et `ClientsReducer`. Pour chaque ligne `id;nom;ville;…`, il émet la ville avec la valeur 1 ; le reducer fera la somme.

Une option `hdd.map.pause.ms` ajoute une pause au démarrage de chaque tâche map : au TP YARN, elle laisse le temps d'observer les conteneurs dans l'interface du ResourceManager.

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp1;` | Déclare le paquetage `fr.orsys.hdd.tp1`. |
| 3 | `import java.io.IOException;` | Importe `IOException`, déclarée par `map`. |
| 5 | `import org.apache.hadoop.io.IntWritable;` | Importe `IntWritable`, entier sérialisable Hadoop (la valeur 1). |
| 6 | `import org.apache.hadoop.io.LongWritable;` | Importe `LongWritable`, type de la clé d'entrée (position de la ligne). |
| 7 | `import org.apache.hadoop.io.Text;` | Importe `Text` (ligne lue et ville émise). |
| 8 | `import org.apache.hadoop.mapreduce.Mapper;` | Importe la classe de base `Mapper`. |
| 10–14 | `/**`<br>`* Map : (position, "id;nom;ville;...") -> (ville, 1)`<br>`* Code du support de cours, plus une pause optionnelle (hdd.map.pause.ms)`<br>`* utilisée au TP YARN pour observer les conteneurs pendant l'exécution.`<br>`*/` | Javadoc : schéma `(position, ligne) → (ville, 1)` et rôle de la pause optionnelle `hdd.map.pause.ms` au TP YARN. |
| 15 | `public class ClientsMapper extends Mapper<LongWritable, Text, Text, IntWritable> {` | Déclare `ClientsMapper`, sous-classe de `Mapper<LongWritable, Text, Text, IntWritable>` : entrée (position, ligne), sortie (ville, entier). |
| 17 | `private static final IntWritable UN = new IntWritable(1);` | Constante partagée `UN` = `IntWritable(1)`, émise pour chaque client. `static final` : un seul objet, jamais modifié. |
| 18 | `private final Text ville = new Text();` | Objet `Text` réutilisé pour la ville. |
| 20 | `@Override` | Redéfinition de `setup`. |
| 21 | `protected void setup(Context ctx) throws InterruptedException {` | `setup` est appelée une seule fois par tâche map, avant la première ligne. Elle peut lever `InterruptedException` à cause de `Thread.sleep`. |
| 22 | `long pause = ctx.getConfiguration().getLong("hdd.map.pause.ms", 0L);` | Lit la propriété `hdd.map.pause.ms` dans la configuration du job (positionnée avec `-D`) ; 0 par défaut (`0L` : littéral `long`). |
| 23 | `if (pause > 0) {` | Si une pause est demandée… |
| 24 | `Thread.sleep(pause);` | … le thread de la tâche dort pendant ce nombre de millisecondes. |
| 25 | `}` | Fin du `if`. |
| 26 | `}` | Fin de `setup`. |
| 28 | `@Override` | Redéfinition de `map`. |
| 29 | `protected void map(LongWritable off, Text ligne, Context ctx)` | Appelée pour chaque ligne : `off` = position, `ligne` = contenu, `ctx` = contexte d'écriture. |
| 30 | `throws IOException, InterruptedException {` | Exceptions possibles à l'écriture. |
| 31 | `String[] f = ligne.toString().split(";");   // id;nom;ville;...` | Découpe la ligne sur `;`. Le commentaire rappelle l'ordre des champs. |
| 32 | `if (f.length >= 3) {` | Ne traite que les lignes qui ont au moins 3 champs (la ville est le 3e). |
| 33 | `ville.set(f[2]);` | Place la ville (indice 2) dans la clé réutilisée. |
| 34 | `ctx.write(ville, UN);` | Émet `(ville, 1)`. |
| 35 | `}` | Fin du `if`. |
| 36 | `}` | Fin de `map`. |
| 37 | `}` | Fin de la classe. |

## À retenir

- Le mapper « compteur » émet une valeur 1 par enregistrement ; l'agrégation est laissée au reducer (et éventuellement au combiner).
- `setup` s'exécute une fois par tâche : c'est l'endroit pour lire la configuration ou initialiser des ressources.
- Une propriété personnalisée (`hdd.*`) se lit par `ctx.getConfiguration()`.
