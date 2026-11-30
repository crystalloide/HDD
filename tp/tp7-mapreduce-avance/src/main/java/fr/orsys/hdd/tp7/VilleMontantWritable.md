# `VilleMontantWritable.java` — explication ligne à ligne

**Fichier source** : `tp/tp7-mapreduce-avance/src/main/java/fr/orsys/hdd/tp7/VilleMontantWritable.java`  
**En bref** : Clé composite `(ville, montant)` du tri secondaire : ordre naturel par ville croissante puis montant décroissant.

## Rôle du programme

Une **clé** MapReduce doit être sérialisable **et** comparable : elle implémente `WritableComparable`. Ici, l'ordre naturel (`compareTo`) trie d'abord par ville, puis par montant **décroissant** ; c'est ce tri qui fournira à chaque reducer les clients d'une ville du plus gros au plus petit.

Le partitionneur et le comparateur de regroupement de `TopClientsParVille` ne regardent, eux, que la ville.

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp7;` | Déclare le paquetage `fr.orsys.hdd.tp7`. |
| 3 | `import java.io.DataInput;` | Importe `DataInput` (désérialisation). |
| 4 | `import java.io.DataOutput;` | Importe `DataOutput` (sérialisation). |
| 5 | `import java.io.IOException;` | Importe `IOException`. |
| 7 | `import org.apache.hadoop.io.WritableComparable;` | Importe `WritableComparable` : `Writable` + `Comparable`, interface exigée pour les clés. |
| 9–13 | `/**`<br>`* Clé composite du tri secondaire : (ville, montant).`<br>`* Ordre naturel : ville croissante, PUIS montant DÉcroissant.`<br>`* Le partitionneur et le comparateur de regroupement ne regardent que la ville.`<br>`*/` | Javadoc : clé composite du tri secondaire, ordre naturel (ville croissante puis montant décroissant), et rappel que partitionneur et regroupement n'utilisent que la ville. |
| 14 | `public class VilleMontantWritable implements WritableComparable<VilleMontantWritable> {` | Déclare la classe, qui implémente `WritableComparable<VilleMontantWritable>` (comparable à elle-même). |
| 16 | `private String ville = "";` | Champ ville, initialisé à la chaîne vide (évite un `null` lors d'une sérialisation prématurée). |
| 17 | `private double montant;` | Champ montant. |
| 19 | `public VilleMontantWritable() { }` | Constructeur sans argument, obligatoire pour l'instanciation par Hadoop. |
| 21 | `public void set(String v, double m) {` | Méthode `set` : met à jour les deux champs (objet réutilisé par le mapper). |
| 22 | `ville = v;` | Affecte la ville. |
| 23 | `montant = m;` | Affecte le montant. |
| 24 | `}` | Fin de `set`. |
| 26 | `public String getVille() {` | Accesseur de la ville… |
| 27 | `return ville;` | … renvoie `ville`. |
| 28 | `}` | Fin de l'accesseur. |
| 30 | `public double getMontant() {` | Accesseur du montant… |
| 31 | `return montant;` | … renvoie `montant`. |
| 32 | `}` | Fin de l'accesseur. |
| 34 | `@Override` | Redéfinition de `write`. |
| 35 | `public void write(DataOutput out) throws IOException {` | Sérialisation de la clé. |
| 36 | `out.writeUTF(ville);` | Écrit la ville avec `writeUTF` (longueur sur 2 octets suivie des caractères en UTF-8 modifié). |
| 37 | `out.writeDouble(montant);` | Écrit le montant (8 octets). |
| 38 | `}` | Fin de `write`. |
| 40 | `@Override` | Redéfinition de `readFields`. |
| 41 | `public void readFields(DataInput in) throws IOException {` | Désérialisation. |
| 42 | `ville = in.readUTF();` | Relit la ville (même ordre qu'à l'écriture). |
| 43 | `montant = in.readDouble();` | Relit le montant. |
| 44 | `}` | Fin de `readFields`. |
| 46 | `@Override` | Redéfinition de `compareTo` : l'**ordre de tri** des clés pendant le shuffle. |
| 47 | `public int compareTo(VilleMontantWritable o) {` | Signature : compare cette clé à la clé `o`. |
| 48 | `int c = ville.compareTo(o.ville);` | Compare d'abord les villes (ordre alphabétique). |
| 49 | `if (c != 0) {` | Si les villes diffèrent… |
| 50 | `return c;` | … ce résultat décide. |
| 51 | `}` | Fin du `if`. |
| 52 | `return Double.compare(o.montant, montant);          // décroissant` | Même ville : compare les montants en **inversant** les opérandes (`o.montant` avant `montant`), ce qui donne un ordre décroissant. |
| 53 | `}` | Fin de `compareTo`. |
| 55 | `@Override` | Redéfinition de `hashCode`. |
| 56 | `public int hashCode() {` | Signature. |
| 57 | `return ville.hashCode();` | Le code de hachage ne dépend que de la ville : cohérent avec le partitionnement par ville, et avec `equals` (deux clés égales ont la même ville, donc le même code). |
| 58 | `}` | Fin de `hashCode`. |
| 60 | `@Override` | Redéfinition de `equals`. |
| 61 | `public boolean equals(Object o) {` | Signature. |
| 62 | `return o instanceof VilleMontantWritable && compareTo((VilleMontantWritable) o) == 0;` | Deux clés sont égales si `o` est du même type et si `compareTo` renvoie 0 (même ville et même montant). |
| 63 | `}` | Fin de `equals`. |
| 65 | `@Override` | Redéfinition de `toString`. |
| 66 | `public String toString() {` | Signature. |
| 67 | `return ville + ";" + montant;` | Représentation texte `ville;montant`. |
| 68 | `}` | Fin de `toString`. |
| 69 | `}` | Fin de la classe. |

## À retenir

- Une clé implémente `WritableComparable` : `write`, `readFields` **et** `compareTo`.
- Inverser les opérandes de `Double.compare` donne un tri décroissant.
- `hashCode` et `equals` doivent rester cohérents entre eux (et avec le partitionnement).
