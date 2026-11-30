# `SqlHive.java` — explication ligne à ligne

**Fichier source** : `tp/tp9-formats-acid-iceberg/src/main/java/fr/orsys/hdd/tp9/SqlHive.java`  
**En bref** : Petit client JDBC générique (HiveServer2 ou Impala) qui exécute une suite de requêtes sur la même connexion et affiche les résultats séparés par des tabulations.

## Rôle du programme

Outil utilisé dans les paragraphes `%sh` des notebooks du TP9 : chaque argument après l'URL et l'utilisateur est une requête SQL, exécutée dans l'ordre sur **la même connexion** (les `SET` de session restent donc actifs pour les requêtes suivantes). Les résultats sont imprimés colonne par colonne, séparés par des tabulations, pour être faciles à exploiter avec `grep` ou `awk`.

Lancement : `java -cp "$HIVE_JDBC:tp9.jar" fr.orsys.hdd.tp9.SqlHive <url> <utilisateur> "<requête 1>" ["<requête 2>" ...]`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp9;` | Déclare le paquetage `fr.orsys.hdd.tp9`. |
| 3 | `import java.sql.Connection;` | Importe `Connection`. |
| 4 | `import java.sql.DriverManager;` | Importe `DriverManager`. |
| 5 | `import java.sql.ResultSet;` | Importe `ResultSet`. |
| 6 | `import java.sql.ResultSetMetaData;` | Importe `ResultSetMetaData`, qui décrit les colonnes d'un résultat (nombre, noms, types). |
| 7 | `import java.sql.Statement;` | Importe `Statement`. |
| 9–15 | `/**`<br>`* Petit client JDBC générique (HiveServer2 ou Impala) : exécute les requêtes passées en`<br>`* arguments, dans l'ordre, sur la même connexion, et affiche les résultats séparés par`<br>`* des tabulations (facile à exploiter avec grep / awk dans un paragraphe %sh).`<br>`*`<br>`*   java -cp "$HIVE_JDBC:tp9.jar" fr.orsys.hdd.tp9.SqlHive <url> <utilisateur> "<requête 1>" ["<requête 2>" ...]`<br>`*/` | Javadoc : rôle du client (requêtes exécutées dans l'ordre sur une même connexion, sortie tabulée exploitable en `%sh`) et ligne de lancement. |
| 16 | `public class SqlHive {` | Déclare la classe `SqlHive`. |
| 18 | `public static void main(String[] args) throws Exception {` | Point d'entrée ; toutes les exceptions remontent (le programme s'arrête à la première requête en erreur). |
| 19 | `if (args.length < 3) {` | Il faut au moins trois arguments : URL, utilisateur et une requête… |
| 20 | `System.err.println("Usage : SqlHive <url> <utilisateur> <requete> [<requete> ...]");` | … sinon affiche l'usage… |
| 21 | `System.exit(2);` | … et quitte avec le code 2. |
| 22 | `}` | Fin du `if`. |
| 23 | `Class.forName("org.apache.hive.jdbc.HiveDriver");` | Charge explicitement le pilote JDBC Hive (erreur claire s'il manque dans le classpath). |
| 24 | `try (Connection cnx = DriverManager.getConnection(args[0], args[1], "");` | `try`-avec-ressources : ouvre la connexion avec l'URL et l'utilisateur fournis, mot de passe vide… |
| 25 | `Statement st = cnx.createStatement()) {` | … et crée un `Statement` réutilisé pour toutes les requêtes. |
| 26 | `for (int i = 2; i < args.length; i++) {` | Parcourt les requêtes, à partir du 3e argument (indice 2). |
| 27 | `String sql = args[i].trim();` | Supprime les blancs de début et de fin de la requête. |
| 28 | `System.out.println("> " + sql.replaceAll("\\s+", " "));` | Affiche la requête précédée de `> `, sur une seule ligne (toute suite de blancs, y compris les sauts de ligne, devient un espace). |
| 29 | `if (st.execute(sql)) {` | `execute` lance n'importe quelle instruction (SELECT, SET, CREATE, INSERT…) et renvoie `true` seulement si elle produit un jeu de résultats. |
| 30 | `try (ResultSet rs = st.getResultSet()) {` | Dans ce cas, récupère le `ResultSet` (fermé automatiquement). |
| 31 | `ResultSetMetaData md = rs.getMetaData();` | Lit les métadonnées pour connaître le nombre de colonnes. |
| 32 | `while (rs.next()) {` | Parcourt les lignes du résultat. |
| 33 | `StringBuilder ligne = new StringBuilder();` | Prépare la ligne de texte. |
| 34 | `for (int c = 1; c <= md.getColumnCount(); c++) {` | Parcourt les colonnes (les index JDBC commencent à 1). |
| 35 | `if (c > 1) {` | À partir de la 2e colonne… |
| 36 | `ligne.append('\t');` | … ajoute une tabulation comme séparateur. |
| 37 | `}` | Fin du `if`. |
| 38 | `String v = rs.getString(c);` | Lit la valeur de la colonne sous forme de texte. |
| 39 | `ligne.append(v == null ? "NULL" : v.trim());` | Ajoute `NULL` si la valeur SQL est nulle, sinon la valeur sans les espaces de remplissage (fréquents dans les sorties de `DESCRIBE`). |
| 40 | `}` | Fin de la boucle des colonnes. |
| 41 | `System.out.println(ligne);` | Affiche la ligne. |
| 42 | `}` | Fin de la boucle des lignes. |
| 43 | `}` | Fin du `try` : le `ResultSet` est fermé. |
| 44 | `}` | Fin du `if` : une instruction sans résultat (SET, DDL, INSERT) n'affiche rien de plus. |
| 45 | `}` | Fin de la boucle des requêtes. |
| 46 | `}` | Fin du `try` : statement et connexion fermés. |
| 47 | `}` | Fin de `main`. |
| 48 | `}` | Fin de la classe. |

## À retenir

- `Statement.execute()` traite tout type d'instruction ; son booléen indique s'il y a un `ResultSet` à lire.
- `ResultSetMetaData` permet d'afficher un résultat sans connaître ses colonnes à l'avance.
- Une seule connexion = une seule session : les `SET` s'appliquent aux requêtes suivantes.
