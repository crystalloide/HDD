# `MesureFormats.java` — explication ligne à ligne

**Fichier source** : `tp/tp9-formats-acid-iceberg/src/main/java/fr/orsys/hdd/tp9/MesureFormats.java`  
**En bref** : Mesure par JDBC la durée de deux requêtes sur quatre tables Hive de même contenu (texte, texte gzip, ORC Zstandard, Parquet Snappy) et vérifie que les résultats sont identiques.

## Rôle du programme

Les quatre tables `tp9.ventes_csv`, `ventes_csv_gz`, `ventes_orc` et `ventes_parquet` contiennent exactement les mêmes lignes (créées par `formats.hql`). Deux requêtes sont chronométrées sur chacune :
- un **agrégat complet** : nombre de lignes et CA par ville (2 colonnes lues sur 8) ;
- une **requête sélective** : CA des clients du segment « entreprise » (filtre + 1 colonne).

Pour des mesures comparables : le cache de résultats de Hive est désactivé, une requête de « chauffe » ouvre la session Tez avant les mesures, et chaque requête est jouée deux fois (on garde la meilleure durée). Une « signature » numérique des résultats vérifie que les quatre formats renvoient bien les mêmes valeurs.

Lancement : `java -cp "$HIVE_JDBC:tp9.jar" fr.orsys.hdd.tp9.MesureFormats jdbc:hive2://hiveserver2:10000/default hive`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp9;` | Déclare le paquetage `fr.orsys.hdd.tp9`. |
| 3 | `import java.sql.Connection;` | Importe `Connection`. |
| 4 | `import java.sql.DriverManager;` | Importe `DriverManager`. |
| 5 | `import java.sql.ResultSet;` | Importe `ResultSet`. |
| 6 | `import java.sql.Statement;` | Importe `Statement`. |
| 7 | `import java.util.Locale;` | Importe `Locale`. |
| 9–19 | `/**`<br>`* Mesure, par JDBC, la durée de deux requêtes sur les quatre tables du TP9`<br>`* (texte, texte gzip, ORC Zstandard, Parquet Snappy) qui ont exactement le même contenu.`<br>`*`<br>`*   java -cp "$HIVE_JDBC:tp9.jar" fr.orsys.hdd.tp9.MesureFormats jdbc:hive2://hiveserver2:10000/default hive`<br>`*`<br>`*  - agrégat complet : nombre de lignes et CA par ville (lit 2 colonnes sur 8) ;`<br>`*  - requête sélective : CA des clients « entreprise » (filtre + 1 colonne).`<br>`* Le cache de résultats de Hive est désactivé, une requête de chauffe ouvre la session`<br>`* Tez, et chaque requête est jouée deux fois (on garde la meilleure durée).`<br>`*/` | Javadoc : objectif (comparer les formats), ligne de lancement, les deux requêtes mesurées, et les précautions de mesure (cache désactivé, chauffe de la session Tez, meilleure de deux exécutions). |
| 20 | `public class MesureFormats {` | Déclare la classe `MesureFormats`. |
| 22 | `static final String[] TABLES = {"ventes_csv", "ventes_csv_gz", "ventes_orc", "ventes_parquet"};` | Tableau constant des quatre tables à comparer : texte, texte compressé gzip, ORC, Parquet. |
| 24 | `static long[] mesurer(Statement st, String sql) throws Exception {` | Méthode `mesurer` : exécute une requête et renvoie un tableau `{meilleure durée en ms, signature du résultat}`. |
| 25 | `long meilleur = Long.MAX_VALUE;` | Meilleure durée, initialisée à la plus grande valeur possible. |
| 26 | `long signature = 0;` | Signature du résultat. |
| 27 | `for (int essai = 0; essai < 2; essai++) {` | Deux essais. |
| 28 | `long debut = System.nanoTime();` | Instant de départ de l'essai. |
| 29 | `long s = 0;` | Accumulateur de la signature de cet essai. |
| 30 | `try (ResultSet rs = st.executeQuery(sql)) {` | Exécute la requête ; le `ResultSet` sera fermé automatiquement. |
| 31 | `while (rs.next()) {` | Lit toutes les lignes (la durée inclut le rapatriement des résultats). |
| 32 | `s += Math.round(rs.getDouble(rs.getMetaData().getColumnCount()) * 100);` | Prend la **dernière** colonne (la somme de CA : `getColumnCount()` donne son index), la convertit en centimes arrondis et l'ajoute à la signature. Travailler en entiers évite les écarts d'arrondi des nombres à virgule. |
| 33 | `}` | Fin de la boucle. |
| 34 | `}` | Fin du `try` : résultat fermé. |
| 35 | `meilleur = Math.min(meilleur, (System.nanoTime() - debut) / 1_000_000);` | Garde la plus petite durée observée, en millisecondes. |
| 36 | `signature = s;` | Mémorise la signature (identique d'un essai à l'autre). |
| 37 | `}` | Fin de la boucle des essais. |
| 38 | `return new long[] {meilleur, signature};` | Renvoie les deux valeurs dans un tableau de `long`. |
| 39 | `}` | Fin de `mesurer`. |
| 41 | `public static void main(String[] args) throws Exception {` | Point d'entrée. |
| 42 | `String url = args.length > 0 ? args[0] : "jdbc:hive2://hiveserver2:10000/default";` | URL JDBC : premier argument ou HiveServer2 par défaut. |
| 43 | `String utilisateur = args.length > 1 ? args[1] : "hive";` | Utilisateur : second argument ou `hive`. |
| 44 | `Class.forName("org.apache.hive.jdbc.HiveDriver");` | Charge le pilote JDBC Hive. |
| 45 | `try (Connection cnx = DriverManager.getConnection(url, utilisateur, "");` | `try`-avec-ressources : ouvre la connexion… |
| 46 | `Statement st = cnx.createStatement()) {` | … et crée le `Statement`. |
| 47 | `st.execute("SET hive.query.results.cache.enabled=false");` | Désactive, pour la session, le cache de résultats de Hive : sinon la seconde exécution d'une requête serait servie depuis le cache et ne mesurerait rien. |
| 48 | `st.executeQuery("SELECT COUNT(*) FROM tp9.ventes_orc").close();          // chauffe : session Tez` | Requête de chauffe sur la table ORC, résultat fermé aussitôt : elle ouvre la session Tez (démarrage de l'ApplicationMaster YARN), coût qui fausserait la première mesure. |
| 49 | `System.out.printf("%-16s %12s %14s%n", "table", "agregat (ms)", "selectif (ms)");` | Affiche l'en-tête du tableau des durées. |
| 50 | `Long reference = null;` | Signature de référence (celle de la première table) ; `Long` (objet) pour pouvoir valoir `null` au départ. |
| 51 | `boolean identiques = true;` | Indicateur « résultats identiques ». |
| 52 | `for (String t : TABLES) {` | Pour chaque table… |
| 53 | `long[] a = mesurer(st, "SELECT ville, COUNT(*) AS n, SUM(ca) AS ca FROM tp9." + t + " GROUP BY ville");` | … mesure l'agrégat complet par ville… |
| 54 | `long[] s = mesurer(st, "SELECT SUM(ca) FROM tp9." + t + " WHERE segment = 'entreprise'");` | … puis la requête sélective sur le segment `entreprise`. |
| 55 | `System.out.printf(Locale.ROOT, "%-16s %12d %14d%n", t, a[0], s[0]);` | Affiche une ligne du tableau : nom de la table et les deux durées. |
| 56 | `System.out.printf("FORMAT_MESURE table=%s agregat_ms=%d selectif_ms=%d signature=%d%n", t, a[0], s[0], a[1]);` | Affiche la même mesure sous forme de ligne `FORMAT_MESURE …` facile à extraire (avec la signature de l'agrégat). |
| 57 | `if (reference == null) {` | Pour la première table… |
| 58 | `reference = a[1];` | … sa signature devient la référence. |
| 59 | `} else if (reference != a[1]) {` | Pour les suivantes, si la signature diffère de la référence… (`a[1]` étant un `long` primitif, `reference` est « déballé » et la comparaison porte sur les valeurs ; entre deux `Long`, `!=` comparerait des références d'objets.) |
| 60 | `identiques = false;` | … les résultats ne sont pas identiques. |
| 61 | `}` | Fin du `if`/`else`. |
| 62 | `}` | Fin de la boucle des tables. |
| 63 | `System.out.println("HDD_FORMATS resultats_identiques=" + identiques);` | Affiche `HDD_FORMATS resultats_identiques=true` (attendu) ou `false`. |
| 64 | `}` | Fin du `try` : statement et connexion fermés. |
| 65 | `}` | Fin de `main`. |
| 66 | `}` | Fin de la classe. |

## À retenir

- Mesurer proprement : désactiver le cache de résultats, « chauffer » le moteur, répéter et garder la meilleure durée.
- Les formats colonnes (ORC, Parquet) ne lisent que les colonnes utiles : avantage net sur les requêtes qui touchent peu de colonnes.
- Une signature calculée en entiers (centimes) permet de vérifier que tous les formats renvoient les mêmes résultats.
- Attention à `!=` entre objets `Long` : il compare des références, pas des valeurs.
