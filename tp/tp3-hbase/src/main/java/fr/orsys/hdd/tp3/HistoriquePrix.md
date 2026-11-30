# `HistoriquePrix.java` — explication ligne à ligne

**Fichier source** : `tp/tp3-hbase/src/main/java/fr/orsys/hdd/tp3/HistoriquePrix.java`  
**En bref** : Affiche les N dernières versions de la cellule `info:prix` d'un produit, avec leur date.

## Rôle du programme

Lecture d'une seule ligne HBase (`Get`) en demandant plusieurs **versions** de la colonne `info:prix`. Les versions sont renvoyées de la plus récente à la plus ancienne ; leur horodatage, posé par `ChargeCatalogue` et `AppliqueModifications`, est réaffiché sous forme de date.

Lancement : `java -cp "$(hbase classpath):catalogue.jar" fr.orsys.hdd.tp3.HistoriquePrix P0001 [3]`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp3;` | Déclare le paquetage `fr.orsys.hdd.tp3`. |
| 3 | `import java.io.IOException;` | Importe `IOException`. |
| 4 | `import java.time.Instant;` | Importe `Instant`, un instant précis sur la ligne du temps (`java.time`). |
| 5 | `import java.time.ZoneOffset;` | Importe `ZoneOffset` (pour UTC). |
| 7 | `import org.apache.hadoop.conf.Configuration;` | Importe `Configuration`. |
| 8 | `import org.apache.hadoop.hbase.Cell;` | Importe `Cell`, une cellule HBase (ligne, famille, colonne, horodatage, valeur). |
| 9 | `import org.apache.hadoop.hbase.CellUtil;` | Importe `CellUtil`, utilitaires d'extraction du contenu d'une cellule. |
| 10 | `import org.apache.hadoop.hbase.HBaseConfiguration;` | Importe `HBaseConfiguration`. |
| 11 | `import org.apache.hadoop.hbase.client.Connection;` | Importe `Connection`. |
| 12 | `import org.apache.hadoop.hbase.client.ConnectionFactory;` | Importe `ConnectionFactory`. |
| 13 | `import org.apache.hadoop.hbase.client.Get;` | Importe `Get`, la lecture d'une ligne par sa clé. |
| 14 | `import org.apache.hadoop.hbase.client.Result;` | Importe `Result`, le résultat d'un `Get` (ensemble de cellules). |
| 15 | `import org.apache.hadoop.hbase.client.Table;` | Importe `Table`. |
| 16 | `import org.apache.hadoop.hbase.util.Bytes;` | Importe `Bytes`. |
| 18–22 | `/**`<br>`* Historique d'un prix : les N dernières versions de la cellule info:prix.`<br>`*`<br>`*   java -cp "$(hbase classpath):catalogue.jar" fr.orsys.hdd.tp3.HistoriquePrix P0001 [3]`<br>`*/` | Javadoc : objet du programme et ligne de lancement (identifiant du produit, nombre de versions facultatif). |
| 23 | `public class HistoriquePrix {` | Déclare la classe `HistoriquePrix`. |
| 25 | `public static void main(String[] args) throws IOException {` | Point d'entrée. |
| 26 | `if (args.length < 1) {` | Au moins un argument (l'identifiant du produit) est requis… |
| 27 | `System.err.println("Usage : HistoriquePrix <id_produit> [nb_versions]");` | … sinon affiche l'usage… |
| 28 | `System.exit(2);` | … et quitte avec le code 2. |
| 29 | `}` | Fin du `if`. |
| 30 | `int versions = args.length > 1 ? Integer.parseInt(args[1]) : 3;` | Nombre de versions demandées : le second argument ou 3 par défaut. |
| 31 | `Configuration conf = HBaseConfiguration.create();` | Crée la configuration HBase. |
| 32 | `try (Connection cnx = ConnectionFactory.createConnection(conf);` | `try`-avec-ressources : connexion au cluster… |
| 33 | `Table table = cnx.getTable(Catalogue.TABLE)) {` | … et accès à la table `catalogue`. |
| 34 | `Get get = new Get(Bytes.toBytes(args[0]));` | Prépare la lecture de la ligne dont la clé est l'identifiant du produit. |
| 35 | `get.addColumn(Catalogue.INFO, Catalogue.PRIX);` | Restreint la lecture à la seule colonne `info:prix` (moins de données transférées). |
| 36 | `get.readVersions(versions);` | Demande jusqu'à `versions` versions de la cellule (par défaut, un `Get` n'en renvoie qu'une). Le maximum réellement disponible reste limité par le réglage de la famille (3). |
| 37 | `Result r = table.get(get);` | Exécute la lecture. |
| 38 | `if (r.isEmpty()) {` | Si le résultat est vide (ligne ou colonne inexistante)… |
| 39 | `System.out.println("Produit inconnu : " + args[0]);` | … signale un produit inconnu… |
| 40 | `return;` | … et s'arrête. |
| 41 | `}` | Fin du `if`. |
| 42 | `System.out.println("Versions de info:prix pour " + args[0] + " (la plus récente en premier) :");` | Affiche un titre ; rappelle que la version la plus récente vient en premier. |
| 43 | `for (Cell c : r.getColumnCells(Catalogue.INFO, Catalogue.PRIX)) {` | Parcourt toutes les versions de la colonne `info:prix` (`getColumnCells` les renvoie triées par horodatage décroissant). |
| 44 | `System.out.printf("  %s  %s%n",` | Affiche une ligne au format `  date  valeur`… |
| 45 | `Instant.ofEpochMilli(c.getTimestamp()).atZone(ZoneOffset.UTC).toLocalDate(),` | … la date : horodatage de la cellule (ms) → `Instant` → date en UTC (`toLocalDate()`, sans l'heure)… |
| 46 | `Bytes.toString(CellUtil.cloneValue(c)));` | … la valeur : copie des octets de la valeur (`CellUtil.cloneValue`) puis conversion en chaîne. |
| 47 | `}` | Fin de la boucle. |
| 48 | `}` | Fin du `try` : fermeture de la table et de la connexion. |
| 49 | `}` | Fin de `main`. |
| 50 | `}` | Fin de la classe. |

## À retenir

- Par défaut, un `Get` ne renvoie que la dernière version : `readVersions(n)` en demande plusieurs.
- Chaque version est une cellule distincte, identifiée par son horodatage.
- `addColumn` sur un `Get` limite la lecture aux colonnes utiles.
