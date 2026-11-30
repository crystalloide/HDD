# `ChargeCatalogue.java` — explication ligne à ligne

**Fichier source** : `tp/tp3-hbase/src/main/java/fr/orsys/hdd/tp3/ChargeCatalogue.java`  
**En bref** : Charge le fichier produits dans la table `catalogue` par lots de `Put`, toutes les cellules étant datées du 2026-01-01.

## Rôle du programme

Chargement initial du catalogue. Chaque ligne `id;libelle;categorie;prix;quantite;entrepot` devient une ligne HBase (clé = identifiant du produit) avec 3 colonnes dans `info` et 2 dans `stock`.

Les `Put` sont envoyés **par lots** (50 par défaut) : un seul aller-retour réseau par lot au lieu d'un par produit. Toutes les cellules reçoivent l'horodatage du 2026-01-01 : les changements de prix datés appliqués ensuite (`AppliqueModifications`) deviennent ainsi des versions plus récentes de la même cellule.

Lancement : `java -cp "$(hbase classpath):catalogue.jar" fr.orsys.hdd.tp3.ChargeCatalogue produits.csv [taille_lot]`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp3;` | Déclare le paquetage `fr.orsys.hdd.tp3`. |
| 3 | `import java.io.BufferedReader;` | Importe `BufferedReader`, lecteur de texte ligne par ligne. |
| 4 | `import java.io.IOException;` | Importe `IOException`. |
| 5 | `import java.nio.charset.StandardCharsets;` | Importe `StandardCharsets` (encodage UTF-8). |
| 6 | `import java.nio.file.Files;` | Importe `Files`, utilitaires de fichiers NIO. |
| 7 | `import java.nio.file.Paths;` | Importe `Paths`, qui construit un chemin local à partir d'une chaîne. |
| 8 | `import java.util.ArrayList;` | Importe `ArrayList`. |
| 9 | `import java.util.List;` | Importe `List`. |
| 11 | `import org.apache.hadoop.conf.Configuration;` | Importe `Configuration`. |
| 12 | `import org.apache.hadoop.hbase.HBaseConfiguration;` | Importe `HBaseConfiguration`. |
| 13 | `import org.apache.hadoop.hbase.client.Connection;` | Importe `Connection`. |
| 14 | `import org.apache.hadoop.hbase.client.ConnectionFactory;` | Importe `ConnectionFactory`. |
| 15 | `import org.apache.hadoop.hbase.client.Put;` | Importe `Put`, une écriture sur une ligne HBase (une ou plusieurs cellules). |
| 16 | `import org.apache.hadoop.hbase.client.Table;` | Importe `Table`, l'interface d'accès aux données d'une table. |
| 17 | `import org.apache.hadoop.hbase.util.Bytes;` | Importe `Bytes`. |
| 19–28 | `/**`<br>`* Chargement initial du catalogue par lots de Put.`<br>`*`<br>`*   java -cp "$(hbase classpath):catalogue.jar" fr.orsys.hdd.tp3.ChargeCatalogue produits.csv [taille_lot]`<br>`*`<br>`* Fichier : id;libelle;categorie;prix;quantite;entrepot (avec en-tête).`<br>`* Toutes les cellules reçoivent l'horodatage du 2026-01-01 (création du catalogue) :`<br>`* les changements de prix datés, appliqués ensuite, deviennent ainsi des versions`<br>`* plus récentes de la même cellule.`<br>`*/` | Javadoc : chargement par lots, ligne de commande, format du fichier, et choix de l'horodatage du 2026-01-01 pour que les modifications datées ultérieures deviennent des versions plus récentes. |
| 29 | `public class ChargeCatalogue {` | Déclare la classe `ChargeCatalogue`. |
| 31 | `static final String DATE_CREATION = "2026-01-01";` | Date de création du catalogue, utilisée comme horodatage de toutes les cellules. |
| 33 | `public static void main(String[] args) throws IOException {` | Point d'entrée. |
| 34 | `if (args.length < 1) {` | Au moins un argument (le fichier) est requis… |
| 35 | `System.err.println("Usage : ChargeCatalogue <produits.csv> [taille_lot]");` | … sinon affiche l'usage… |
| 36 | `System.exit(2);` | … et quitte avec le code 2. |
| 37 | `}` | Fin du `if`. |
| 38 | `int tailleLot = args.length > 1 ? Integer.parseInt(args[1]) : 50;` | Taille de lot : le second argument s'il est fourni, sinon 50 (opérateur ternaire). |
| 39 | `long ts = Catalogue.horodatage(DATE_CREATION);` | Calcule une seule fois l'horodatage du 2026-01-01 (minuit UTC, en millisecondes). |
| 40 | `Configuration conf = HBaseConfiguration.create();` | Crée la configuration HBase. |
| 41 | `int total = 0;` | Compteur de produits écrits. |
| 42 | `int lots = 0;` | Compteur de lots envoyés. |
| 43 | `try (Connection cnx = ConnectionFactory.createConnection(conf);` | `try`-avec-ressources : ouvre la connexion au cluster… |
| 44 | `Table table = cnx.getTable(Catalogue.TABLE);` | … obtient la table `catalogue`… |
| 45 | `BufferedReader in = Files.newBufferedReader(Paths.get(args[0]), StandardCharsets.UTF_8)) {` | … et ouvre le fichier local en UTF-8. Les trois ressources seront fermées automatiquement, dans l'ordre inverse. |
| 46 | `List<Put> lot = new ArrayList<>();` | Liste qui accumule les `Put` du lot courant. |
| 47 | `String ligne = in.readLine();                       // en-tête` | Lit et ignore la ligne d'en-tête (le commentaire le rappelle). |
| 48 | `while ((ligne = in.readLine()) != null) {` | Lit les lignes suivantes jusqu'à la fin du fichier (`readLine()` renvoie `null`). L'affectation dans la condition est un idiome Java classique. |
| 49 | `String[] f = ligne.split(";", -1);` | Découpe sur `;` en conservant les champs vides de fin (`-1`). |
| 50 | `if (f.length != 6) {` | Une ligne valide a 6 champs… |
| 51 | `System.err.println("ligne ignorée : " + ligne);` | … sinon elle est signalée sur la sortie d'erreur… |
| 52 | `continue;` | … et ignorée (`continue` passe à l'itération suivante). |
| 53 | `}` | Fin du `if`. |
| 54 | `Put p = new Put(Bytes.toBytes(f[0]));` | Crée un `Put` dont la clé de ligne est l'identifiant du produit (converti en octets). |
| 55 | `p.addColumn(Catalogue.INFO, Bytes.toBytes("libelle"), ts, Bytes.toBytes(f[1]));` | Ajoute la cellule `info:libelle` avec l'horodatage `ts` et la valeur du libellé. |
| 56 | `p.addColumn(Catalogue.INFO, Bytes.toBytes("categorie"), ts, Bytes.toBytes(f[2]));` | Ajoute la cellule `info:categorie`. |
| 57 | `p.addColumn(Catalogue.INFO, Catalogue.PRIX, ts, Bytes.toBytes(f[3]));` | Ajoute la cellule `info:prix`. Le prix est stocké sous forme de **texte** (`"27.90"`), pas de nombre binaire. |
| 58 | `p.addColumn(Catalogue.STOCK, Bytes.toBytes("quantite"), ts, Bytes.toBytes(f[4]));` | Ajoute la cellule `stock:quantite`. |
| 59 | `p.addColumn(Catalogue.STOCK, Bytes.toBytes("entrepot"), ts, Bytes.toBytes(f[5]));` | Ajoute la cellule `stock:entrepot`. |
| 60 | `lot.add(p);` | Ajoute le `Put` au lot courant. |
| 61 | `if (lot.size() == tailleLot) {` | Quand le lot atteint la taille voulue… |
| 62 | `table.put(lot);                                 // un seul aller-retour par lot` | … l'envoie en une seule fois (`table.put(List)`) : un aller-retour réseau par lot (par RegionServer concerné). |
| 63 | `total += lot.size();` | Met à jour le nombre de produits écrits. |
| 64 | `lots++;` | Incrémente le nombre de lots. |
| 65 | `lot.clear();` | Vide la liste pour le lot suivant. |
| 66 | `}` | Fin du `if`. |
| 67 | `}` | Fin de la boucle de lecture. |
| 68 | `if (!lot.isEmpty()) {` | Après la boucle, s'il reste un lot incomplet… |
| 69 | `table.put(lot);` | … on l'envoie aussi… |
| 70 | `total += lot.size();` | … on le compte dans le total… |
| 71 | `lots++;` | … et dans le nombre de lots. |
| 72 | `}` | Fin du `if`. |
| 73 | `}` | Fin du `try` : fermeture du fichier, de la table et de la connexion. |
| 74 | `System.out.printf("CHARGEMENT produits=%d lots=%d%n", total, lots);` | Affiche le bilan `CHARGEMENT produits=… lots=…`. |
| 75 | `}` | Fin de `main`. |
| 76 | `}` | Fin de la classe. |

## À retenir

- Regrouper les `Put` par lots réduit fortement le nombre d'allers-retours réseau.
- Ne pas oublier d'envoyer le **dernier lot incomplet** après la boucle.
- Fixer soi-même l'horodatage des cellules permet de modéliser des valeurs datées (versions).
- `try`-avec-ressources ferme proprement connexion, table et fichier.
