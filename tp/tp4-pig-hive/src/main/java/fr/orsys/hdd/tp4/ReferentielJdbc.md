# `ReferentielJdbc.java` — explication ligne à ligne

**Fichier source** : `tp/tp4-pig-hive/src/main/java/fr/orsys/hdd/tp4/ReferentielJdbc.java`  
**En bref** : Client JDBC qui interroge le référentiel clients via HiveServer2 ou via Impala, avec le même pilote et la même requête, et mesure la durée.

## Rôle du programme

Impala parle le même protocole que HiveServer2 : le pilote JDBC Hive (`org.apache.hive.jdbc.HiveDriver`) permet donc d'interroger les deux moteurs. Seule l'URL change. Le programme exécute un « top 10 » des villes par chiffre d'affaires sur la table `referentiel.clients_orc` et affiche la durée totale, pour comparer les deux moteurs.

Lancement :
```bash
java -cp "$HIVE_JDBC:referentiel-pig.jar" fr.orsys.hdd.tp4.ReferentielJdbc "jdbc:hive2://hiveserver2:10000/default" hive
java -cp "$HIVE_JDBC:referentiel-pig.jar" fr.orsys.hdd.tp4.ReferentielJdbc "jdbc:hive2://impalad:21050/default;auth=noSasl" impala
```

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp4;` | Déclare le paquetage `fr.orsys.hdd.tp4`. |
| 3 | `import java.sql.Connection;` | Importe `java.sql.Connection`, une connexion JDBC à une base. |
| 4 | `import java.sql.DriverManager;` | Importe `DriverManager`, qui ouvre une connexion à partir d'une URL JDBC. |
| 5 | `import java.sql.ResultSet;` | Importe `ResultSet`, le curseur sur les lignes de résultat. |
| 6 | `import java.sql.SQLException;` | Importe `SQLException`, l'exception générale de JDBC. |
| 7 | `import java.sql.Statement;` | Importe `Statement`, objet qui exécute une requête SQL. |
| 9–17 | `/**`<br>`* Client Java JDBC : interroge le référentiel par HiveServer2... ou par Impala,`<br>`* avec le même pilote (protocole HiveServer2) et la même requête.`<br>`*`<br>`*   java -cp "$HIVE_JDBC:referentiel-pig.jar" fr.orsys.hdd.tp4.ReferentielJdbc \`<br>`*        "jdbc:hive2://hiveserver2:10000/default" hive`<br>`*   java -cp "$HIVE_JDBC:referentiel-pig.jar" fr.orsys.hdd.tp4.ReferentielJdbc \`<br>`*        "jdbc:hive2://impalad:21050/default;auth=noSasl" impala`<br>`*/` | Javadoc : un même client pour HiveServer2 (port 10000) et Impala (port 21050, `auth=noSasl`), avec les deux lignes de lancement. |
| 18 | `public class ReferentielJdbc {` | Déclare la classe `ReferentielJdbc`. |
| 20 | `static final String REQUETE =` | Constante `REQUETE` (visibilité paquetage), la requête SQL commune aux deux moteurs… |
| 21 | `"SELECT ville, COUNT(*) AS nb_clients, ROUND(SUM(ca_total), 2) AS ca_total "` | … sélectionne la ville, le nombre de clients et le CA total arrondi à 2 décimales… |
| 22 | `+ "FROM referentiel.clients_orc GROUP BY ville ORDER BY ca_total DESC LIMIT 10";` | … depuis la table ORC du référentiel, regroupe par ville, trie par CA décroissant et garde les 10 premières. |
| 24 | `public static void main(String[] args) throws SQLException, ClassNotFoundException {` | Point d'entrée ; laisse remonter les erreurs SQL et l'absence éventuelle du pilote. |
| 25 | `String url = args.length > 0 ? args[0] : "jdbc:hive2://hiveserver2:10000/default";` | URL JDBC : premier argument, ou HiveServer2 par défaut. |
| 26 | `String utilisateur = args.length > 1 ? args[1] : "hive";` | Nom d'utilisateur : second argument, ou `hive` par défaut. |
| 27 | `Class.forName("org.apache.hive.jdbc.HiveDriver");` | Charge explicitement la classe du pilote JDBC Hive. Avec JDBC 4 c'est en principe automatique ; l'appel explicite échoue tôt et clairement (`ClassNotFoundException`) si le jar du pilote manque dans le classpath. |
| 28 | `long debut = System.nanoTime();` | Mémorise l'instant de départ (`nanoTime` : horloge monotone, adaptée aux mesures de durée). |
| 29 | `try (Connection cnx = DriverManager.getConnection(url, utilisateur, "");` | `try`-avec-ressources : ouvre la connexion (mot de passe vide)… |
| 30 | `Statement st = cnx.createStatement();` | … crée un `Statement`… |
| 31 | `ResultSet rs = st.executeQuery(REQUETE)) {` | … et exécute la requête. Les trois ressources seront fermées automatiquement, dans l'ordre inverse. |
| 32 | `System.out.printf("%-22s %10s %16s%n", "ville", "clients", "ca_total");` | Affiche l'en-tête du tableau : `%-22s` = texte aligné à gauche sur 22 caractères, `%10s` et `%16s` = alignés à droite. |
| 33 | `while (rs.next()) {` | Parcourt les lignes de résultat (`next()` avance le curseur et renvoie `false` à la fin). |
| 34 | `System.out.printf("%-22s %10d %16.2f%n", rs.getString(1), rs.getLong(2), rs.getDouble(3));` | Affiche chaque ligne : colonne 1 (ville) en texte, colonne 2 (nombre) en entier long, colonne 3 (CA) avec 2 décimales. Les index JDBC commencent à 1. Le séparateur décimal suit la locale par défaut de la JVM. |
| 35 | `}` | Fin de la boucle. |
| 36 | `}` | Fin du `try` : fermeture du curseur, du statement et de la connexion. |
| 37 | `System.out.printf("JDBC_DUREE_MS=%d (%s)%n", (System.nanoTime() - debut) / 1_000_000, url);` | Affiche la durée totale (connexion + exécution + lecture) en millisecondes (`1_000_000` : séparateurs `_` autorisés dans les littéraux numériques) et l'URL utilisée. |
| 38 | `}` | Fin de `main`. |
| 39 | `}` | Fin de la classe. |

## À retenir

- Hive et Impala se comparent avec le **même** code JDBC : seul l'URL change.
- `try`-avec-ressources pour `Connection`, `Statement`, `ResultSet`.
- `System.nanoTime()` pour mesurer une durée (et non `currentTimeMillis()`).
