# `MajConditionnelle.java` — explication ligne à ligne

**Fichier source** : `tp/tp3-hbase/src/main/java/fr/orsys/hdd/tp3/MajConditionnelle.java`  
**En bref** : Mise à jour conditionnelle (compare-and-set) d'un prix : le nouveau prix n'est écrit que si le prix courant vaut encore la valeur attendue.

## Rôle du programme

Illustre `checkAndMutate` : le test (« le prix vaut-il toujours X ? ») et l'écriture (« alors écrire Y ») sont exécutés **atomiquement** par le RegionServer qui héberge la ligne. Deux clients concurrents ne peuvent donc pas écraser mutuellement leurs modifications sans s'en apercevoir (verrouillage optimiste).

Lancement : `java -cp "$(hbase classpath):catalogue.jar" fr.orsys.hdd.tp3.MajConditionnelle P0001 27.90 25.90`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp3;` | Déclare le paquetage `fr.orsys.hdd.tp3`. |
| 3 | `import java.io.IOException;` | Importe `IOException`. |
| 5 | `import org.apache.hadoop.conf.Configuration;` | Importe `Configuration`. |
| 6 | `import org.apache.hadoop.hbase.HBaseConfiguration;` | Importe `HBaseConfiguration`. |
| 7 | `import org.apache.hadoop.hbase.client.CheckAndMutate;` | Importe `CheckAndMutate`, la description d'une opération « tester puis modifier » (API HBase 2.4+). |
| 8 | `import org.apache.hadoop.hbase.client.CheckAndMutateResult;` | Importe `CheckAndMutateResult`, son résultat. |
| 9 | `import org.apache.hadoop.hbase.client.Connection;` | Importe `Connection`. |
| 10 | `import org.apache.hadoop.hbase.client.ConnectionFactory;` | Importe `ConnectionFactory`. |
| 11 | `import org.apache.hadoop.hbase.client.Put;` | Importe `Put`. |
| 12 | `import org.apache.hadoop.hbase.client.Table;` | Importe `Table`. |
| 13 | `import org.apache.hadoop.hbase.util.Bytes;` | Importe `Bytes`. |
| 15–21 | `/**`<br>`* Mise à jour conditionnelle (« compare-and-set ») : le nouveau prix n'est`<br>`* écrit que si le prix courant vaut toujours la valeur attendue. Test et`<br>`* écriture sont atomiques sur le RegionServer.`<br>`*`<br>`*   java -cp "$(hbase classpath):catalogue.jar" fr.orsys.hdd.tp3.MajConditionnelle P0001 27.90 25.90`<br>`*/` | Javadoc : principe du compare-and-set, atomicité sur le RegionServer, et exemple de lancement (produit, prix attendu, nouveau prix). |
| 22 | `public class MajConditionnelle {` | Déclare la classe `MajConditionnelle`. |
| 24 | `public static void main(String[] args) throws IOException {` | Point d'entrée. |
| 25 | `if (args.length != 3) {` | Trois arguments sont attendus… |
| 26 | `System.err.println("Usage : MajConditionnelle <id_produit> <prix_attendu> <nouveau_prix>");` | … sinon affiche l'usage… |
| 27 | `System.exit(2);` | … et quitte avec le code 2. |
| 28 | `}` | Fin du `if`. |
| 29 | `byte[] ligne = Bytes.toBytes(args[0]);` | Convertit l'identifiant du produit en clé de ligne (octets). |
| 30 | `Configuration conf = HBaseConfiguration.create();` | Crée la configuration HBase. |
| 31 | `try (Connection cnx = ConnectionFactory.createConnection(conf);` | `try`-avec-ressources : connexion… |
| 32 | `Table table = cnx.getTable(Catalogue.TABLE)) {` | … et table `catalogue`. |
| 33 | `Put put = new Put(ligne).addColumn(Catalogue.INFO, Catalogue.PRIX, Bytes.toBytes(args[2]));` | Prépare l'écriture du nouveau prix dans `info:prix` (`addColumn` renvoie le `Put` lui-même, d'où l'enchaînement). Sans horodatage explicite, la cellule recevra l'heure du serveur. |
| 34 | `CheckAndMutate cam = CheckAndMutate.newBuilder(ligne)` | Construit l'opération conditionnelle sur la même ligne… |
| 35 | `.ifEquals(Catalogue.INFO, Catalogue.PRIX, Bytes.toBytes(args[1]))` | … condition : la valeur actuelle de `info:prix` est égale, **octet pour octet**, au prix attendu (`"27.9"` et `"27.90"` sont donc différents, puisque les prix sont stockés en texte)… |
| 36 | `.build(put);` | … action à exécuter si la condition est vraie : le `Put` préparé. |
| 37 | `CheckAndMutateResult res = table.checkAndMutate(cam);` | Envoie l'opération ; le RegionServer teste et écrit de manière atomique. |
| 38 | `if (res.isSuccess()) {` | Si la condition était vérifiée et l'écriture faite… |
| 39 | `System.out.printf("MAJ_OK %s : %s -> %s%n", args[0], args[1], args[2]);` | … affiche `MAJ_OK` avec l'ancien et le nouveau prix. |
| 40 | `} else {` | Sinon… |
| 41 | `System.out.printf("MAJ_REFUSEE %s : le prix courant n'est plus %s%n", args[0], args[1]);` | … affiche `MAJ_REFUSEE` : quelqu'un a modifié le prix entre-temps (ou la valeur attendue était fausse). |
| 42 | `}` | Fin du `if`/`else`. |
| 43 | `}` | Fin du `try` : fermeture de la table et de la connexion. |
| 44 | `}` | Fin de `main`. |
| 45 | `}` | Fin de la classe. |

## À retenir

- `checkAndMutate` = verrouillage optimiste au niveau d'une ligne : test + écriture atomiques.
- La comparaison porte sur les **octets** stockés : le format de la valeur (texte, nombre binaire) compte.
- Le résultat (`isSuccess()`) doit toujours être testé : un refus n'est pas une exception.
