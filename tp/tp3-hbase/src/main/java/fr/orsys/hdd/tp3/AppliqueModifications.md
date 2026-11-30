# `AppliqueModifications.java` — explication ligne à ligne

**Fichier source** : `tp/tp3-hbase/src/main/java/fr/orsys/hdd/tp3/AppliqueModifications.java`  
**En bref** : Applique un fichier de modifications datées au catalogue : chaque `Put` porte l'horodatage de sa date d'effet et crée une nouvelle version de la cellule.

## Rôle du programme

Chaque ligne du fichier `id;famille;colonne;valeur;date_effet` décrit une modification d'une cellule. Le `Put` reçoit comme horodatage la **date d'effet** : HBase conserve alors la nouvelle valeur comme une version supplémentaire (jusqu'à 3 dans la famille `info`). C'est ce qui permet ensuite d'afficher l'historique des prix avec `HistoriquePrix`.

Lancement : `java -cp "$(hbase classpath):catalogue.jar" fr.orsys.hdd.tp3.AppliqueModifications modifications.csv`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp3;` | Déclare le paquetage `fr.orsys.hdd.tp3`. |
| 3 | `import java.io.BufferedReader;` | Importe `BufferedReader` (lecture ligne par ligne). |
| 4 | `import java.io.IOException;` | Importe `IOException`. |
| 5 | `import java.nio.charset.StandardCharsets;` | Importe `StandardCharsets`. |
| 6 | `import java.nio.file.Files;` | Importe `Files`. |
| 7 | `import java.nio.file.Paths;` | Importe `Paths`. |
| 8 | `import java.util.ArrayList;` | Importe `ArrayList`. |
| 9 | `import java.util.List;` | Importe `List`. |
| 11 | `import org.apache.hadoop.conf.Configuration;` | Importe `Configuration`. |
| 12 | `import org.apache.hadoop.hbase.HBaseConfiguration;` | Importe `HBaseConfiguration`. |
| 13 | `import org.apache.hadoop.hbase.client.Connection;` | Importe `Connection`. |
| 14 | `import org.apache.hadoop.hbase.client.ConnectionFactory;` | Importe `ConnectionFactory`. |
| 15 | `import org.apache.hadoop.hbase.client.Put;` | Importe `Put`. |
| 16 | `import org.apache.hadoop.hbase.client.Table;` | Importe `Table`. |
| 17 | `import org.apache.hadoop.hbase.util.Bytes;` | Importe `Bytes`. |
| 19–27 | `/**`<br>`* Application des modifications datées du catalogue.`<br>`*`<br>`*   java -cp "$(hbase classpath):catalogue.jar" fr.orsys.hdd.tp3.AppliqueModifications modifications.csv`<br>`*`<br>`* Fichier : id;famille;colonne;valeur;date_effet (avec en-tête).`<br>`* Chaque Put porte l'horodatage de sa date d'effet : HBase conserve alors une`<br>`* nouvelle version de la cellule (3 au maximum dans la famille info).`<br>`*/` | Javadoc : objet du programme, ligne de commande, format du fichier, et principe des versions datées (au plus 3 dans `info`). |
| 28 | `public class AppliqueModifications {` | Déclare la classe `AppliqueModifications`. |
| 30 | `public static void main(String[] args) throws IOException {` | Point d'entrée. |
| 31 | `if (args.length != 1) {` | Exactement un argument est attendu (le fichier de modifications)… |
| 32 | `System.err.println("Usage : AppliqueModifications <modifications.csv>");` | … sinon affiche l'usage… |
| 33 | `System.exit(2);` | … et quitte avec le code 2. |
| 34 | `}` | Fin du `if`. |
| 35 | `Configuration conf = HBaseConfiguration.create();` | Crée la configuration HBase. |
| 36 | `List<Put> puts = new ArrayList<>();` | Liste de tous les `Put` à envoyer. |
| 37 | `try (BufferedReader in = Files.newBufferedReader(Paths.get(args[0]), StandardCharsets.UTF_8)) {` | `try`-avec-ressources : ouvre le fichier local en UTF-8 (fermé automatiquement). |
| 38 | `String ligne = in.readLine();                       // en-tête` | Lit (et ignore) la ligne d'en-tête. |
| 39 | `while ((ligne = in.readLine()) != null) {` | Boucle sur les lignes suivantes jusqu'à la fin du fichier. |
| 40 | `String[] f = ligne.split(";", -1);` | Découpe sur `;` en gardant les champs vides de fin. |
| 41 | `if (f.length != 5) {` | Une ligne valide a 5 champs… |
| 42 | `continue;` | … sinon elle est ignorée silencieusement. |
| 43 | `}` | Fin du `if`. |
| 44 | `Put p = new Put(Bytes.toBytes(f[0]));` | Crée un `Put` sur la ligne du produit (1er champ). |
| 45 | `p.addColumn(Bytes.toBytes(f[1]), Bytes.toBytes(f[2]), Catalogue.horodatage(f[4]),` | Ajoute la cellule : famille (2e champ), colonne (3e champ), horodatage = date d'effet convertie en millisecondes (5e champ, via `Catalogue.horodatage`)… |
| 46 | `Bytes.toBytes(f[3]));` | … et valeur (4e champ). La famille et la colonne viennent du fichier : une famille inexistante provoquera une erreur à l'écriture. |
| 47 | `puts.add(p);` | Ajoute le `Put` à la liste. |
| 48 | `}` | Fin de la boucle. |
| 49 | `}` | Fin du `try` : le fichier est fermé. |
| 50 | `try (Connection cnx = ConnectionFactory.createConnection(conf);` | Second `try`-avec-ressources : ouvre la connexion… |
| 51 | `Table table = cnx.getTable(Catalogue.TABLE)) {` | … et la table `catalogue`. |
| 52 | `table.put(puts);` | Envoie tous les `Put` en un seul appel (le client les regroupe par RegionServer). |
| 53 | `}` | Fin du `try` : fermeture de la table puis de la connexion. |
| 54 | `System.out.printf("MODIFICATIONS appliquees=%d%n", puts.size());` | Affiche le nombre de modifications appliquées (le message est volontairement sans accent). |
| 55 | `}` | Fin de `main`. |
| 56 | `}` | Fin de la classe. |

## À retenir

- Un `Put` avec un horodatage explicite ajoute une **version** à la cellule au lieu de « l'écraser » au sens SQL.
- Le nombre de versions **lisibles** est limité par le réglage `VERSIONS` de la famille (3 pour `info`).
- Lecture du fichier et écriture HBase sont séparées en deux blocs : la connexion n'est ouverte qu'une fois le fichier entièrement lu.
