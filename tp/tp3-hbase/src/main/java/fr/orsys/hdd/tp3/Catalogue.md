# `Catalogue.java` — explication ligne à ligne

**Fichier source** : `tp/tp3-hbase/src/main/java/fr/orsys/hdd/tp3/Catalogue.java`  
**En bref** : Constantes partagées par les programmes HBase du TP3 (table, familles, colonne prix) et conversion d'une date en horodatage HBase.

## Rôle du programme

Centraliser ces valeurs évite les fautes de frappe : dans HBase, une famille ou une colonne mal orthographiée n'est pas une erreur de compilation. La table `catalogue` possède deux familles de colonnes : `info` (3 versions conservées, pour l'historique des prix) et `stock` (1 version).

Dans HBase, noms de familles, de colonnes, clés et valeurs sont des **tableaux d'octets** (`byte[]`) : la classe `Bytes` fait les conversions.

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp3;` | Déclare le paquetage `fr.orsys.hdd.tp3`. |
| 3 | `import java.time.LocalDate;` | Importe `LocalDate`, une date sans heure ni fuseau (API `java.time`). |
| 4 | `import java.time.ZoneOffset;` | Importe `ZoneOffset`, utilisé pour fixer le fuseau UTC. |
| 6 | `import org.apache.hadoop.hbase.TableName;` | Importe `TableName`, le nom d'une table HBase (avec son espace de noms éventuel). |
| 7 | `import org.apache.hadoop.hbase.util.Bytes;` | Importe `Bytes`, utilitaire HBase de conversion entre types Java et `byte[]`. |
| 9 | `/** Constantes partagées par les programmes du TP : table, familles, colonnes. */` | Javadoc : constantes partagées par les programmes du TP. |
| 10 | `final class Catalogue {` | Classe `final` de visibilité paquetage : seuls les programmes de `tp3` l'utilisent. |
| 12 | `static final TableName TABLE = TableName.valueOf("catalogue");` | Nom de la table : `catalogue` (espace de noms `default`). |
| 13 | `static final byte[] INFO = Bytes.toBytes("info");` | Nom de la famille `info` (libellé, catégorie, prix), en octets. |
| 14 | `static final byte[] STOCK = Bytes.toBytes("stock");` | Nom de la famille `stock` (quantité, entrepôt), en octets. |
| 15 | `static final byte[] PRIX = Bytes.toBytes("prix");` | Nom de la colonne (qualificatif) `prix`, en octets ; elle appartient à la famille `info`. |
| 17 | `private Catalogue() { }` | Constructeur privé : pas d'instanciation. |
| 19 | `/** Date "aaaa-mm-jj" -> horodatage HBase (millisecondes, minuit UTC). */` | Javadoc : convertit une date `aaaa-mm-jj` en horodatage HBase, en millisecondes, à minuit UTC. |
| 20 | `static long horodatage(String date) {` | Méthode statique `horodatage`. |
| 21 | `return LocalDate.parse(date).atStartOfDay(ZoneOffset.UTC).toInstant().toEpochMilli();` | Analyse la date au format ISO (`LocalDate.parse`), la place à minuit en UTC (`atStartOfDay(ZoneOffset.UTC)`), la convertit en instant puis en millisecondes depuis le 1er janvier 1970 (`toEpochMilli`), unité des horodatages HBase. |
| 22 | `}` | Fin de `horodatage`. |
| 23 | `}` | Fin de la classe. |

## À retenir

- HBase ne manipule que des `byte[]` : `Bytes.toBytes(...)` / `Bytes.toString(...)`.
- L'horodatage d'une cellule est un `long` en millisecondes ; le choisir soi-même permet de « dater » une valeur (versions).
- Fixer UTC évite qu'un même fichier donne des horodatages différents selon le fuseau de la machine.
