# `ClientsReducer.java` — explication ligne à ligne

**Fichier source** : `tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/ClientsReducer.java`  
**En bref** : Reducer (et combiner) qui additionne les 1 émis par `ClientsMapper` pour obtenir le nombre de clients par ville.

## Rôle du programme

Reçoit, pour chaque ville, la liste des valeurs émises par les mappers (ou déjà pré-agrégées par le combiner) et émet leur somme. La somme étant associative et commutative, et les types d'entrée et de sortie identiques (`Text`, `IntWritable`), la même classe peut servir de **combiner**.

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp1;` | Déclare le paquetage `fr.orsys.hdd.tp1`. |
| 3 | `import java.io.IOException;` | Importe `IOException`, déclarée par `reduce`. |
| 5 | `import org.apache.hadoop.io.IntWritable;` | Importe `IntWritable` (valeurs en entrée et en sortie). |
| 6 | `import org.apache.hadoop.io.Text;` | Importe `Text` (la ville). |
| 7 | `import org.apache.hadoop.mapreduce.Reducer;` | Importe la classe de base `Reducer`. |
| 9–12 | `/**`<br>`* Reduce : (ville, [1, 1, ...]) -> (ville, total)`<br>`* Sert aussi de combiner : la somme est associative et commutative.`<br>`*/` | Javadoc : schéma `(ville, [1, 1, …]) → (ville, total)` et justification de son emploi comme combiner. |
| 13 | `public class ClientsReducer extends Reducer<Text, IntWritable, Text, IntWritable> {` | Déclare `ClientsReducer`, sous-classe de `Reducer<Text, IntWritable, Text, IntWritable>`. |
| 15 | `private final IntWritable resultat = new IntWritable();` | Objet réutilisé pour la valeur de sortie. |
| 17 | `@Override` | Redéfinition de `reduce`. |
| 18 | `protected void reduce(Text ville, Iterable<IntWritable> vals, Context ctx)` | Appelée une fois par ville (clé), avec un itérable sur toutes ses valeurs. |
| 19 | `throws IOException, InterruptedException {` | Exceptions possibles lors de l'écriture. |
| 20 | `int total = 0;` | Initialise le total. |
| 21 | `for (IntWritable v : vals) {` | Parcourt les valeurs. Elles valent 1 en sortie de map, mais peuvent être supérieures si un combiner a déjà sommé une partie : c'est pourquoi on additionne `v.get()` et non 1. |
| 22 | `total += v.get();` | Ajoute la valeur courante. |
| 23 | `}` | Fin de la boucle. |
| 24 | `resultat.set(total);` | Place le total dans l'objet de sortie. |
| 25 | `ctx.write(ville, resultat);` | Émet `(ville, total)`. |
| 26 | `}` | Fin de `reduce`. |
| 27 | `}` | Fin de la classe. |

## À retenir

- Additionner `v.get()` (et non compter les éléments) rend le reducer **correct aussi comme combiner**.
- Hadoop réutilise l'objet `v` à chaque itération : ne pas conserver de référence vers lui.
