# `VoyageIceberg.java` — explication ligne à ligne

**Fichier source** : `tp/tp9-formats-acid-iceberg/src/main/java/fr/orsys/hdd/tp9/VoyageIceberg.java`  
**En bref** : Parcourt l'historique d'une table Iceberg et compte ses lignes à chaque instantané (voyage dans le temps), en vérifiant si un client supprimé y figure encore.

## Rôle du programme

Une table **Iceberg** conserve un instantané (*snapshot*) à chaque modification. Le programme :
1. lit la table de métadonnées `<table>.snapshots` (identifiant, date, opération) ;
2. pour chaque instantané, interroge la table **telle qu'elle était** à ce moment (`FOR SYSTEM_VERSION AS OF <snapshot_id>`) : nombre de lignes et présence d'un client donné ;
3. affiche l'état courant.

Le client passé en dernier argument a été supprimé pendant le TP : on constate qu'il reste lisible dans les instantanés antérieurs à la suppression. Pour un véritable effacement (RGPD), il faut donc aussi **expirer les anciens instantanés**.

Lancement : `java -cp "$HIVE_JDBC:tp9.jar" fr.orsys.hdd.tp9.VoyageIceberg jdbc:hive2://hiveserver2:10000/default hive tp9.clients_ice C000044`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp9;` | Déclare le paquetage `fr.orsys.hdd.tp9`. |
| 3 | `import java.sql.Connection;` | Importe `Connection`. |
| 4 | `import java.sql.DriverManager;` | Importe `DriverManager`. |
| 5 | `import java.sql.ResultSet;` | Importe `ResultSet`. |
| 6 | `import java.sql.Statement;` | Importe `Statement`. |
| 7 | `import java.util.ArrayList;` | Importe `ArrayList`. |
| 8 | `import java.util.List;` | Importe `List`. |
| 10–19 | `/**`<br>`* Parcourt l'historique d'une table Iceberg et compte ses lignes à chaque instantané`<br>`* (voyage dans le temps : FOR SYSTEM_VERSION AS OF <snapshot_id>).`<br>`*`<br>`*   java -cp "$HIVE_JDBC:tp9.jar" fr.orsys.hdd.tp9.VoyageIceberg jdbc:hive2://hiveserver2:10000/default hive tp9.clients_ice C000044`<br>`*`<br>`* Le dernier argument est un identifiant client supprimé : on vérifie qu'il existe encore`<br>`* dans les instantanés antérieurs à la suppression (d'où l'importance de l'expiration`<br>`* des instantanés pour un véritable effacement RGPD).`<br>`*/` | Javadoc : parcours de l'historique Iceberg et comptage à chaque instantané, ligne de lancement, et rôle du dernier argument (client supprimé, toujours visible dans les anciens instantanés tant qu'ils ne sont pas expirés). |
| 20 | `public class VoyageIceberg {` | Déclare la classe `VoyageIceberg`. |
| 22 | `public static void main(String[] args) throws Exception {` | Point d'entrée. |
| 23 | `String url = args.length > 0 ? args[0] : "jdbc:hive2://hiveserver2:10000/default";` | URL JDBC (1er argument, HiveServer2 par défaut). |
| 24 | `String utilisateur = args.length > 1 ? args[1] : "hive";` | Utilisateur (2e argument, `hive` par défaut). |
| 25 | `String table = args.length > 2 ? args[2] : "tp9.clients_ice";` | Table Iceberg à explorer (3e argument, `tp9.clients_ice` par défaut). |
| 26 | `String supprime = args.length > 3 ? args[3] : "C000044";` | Identifiant du client supprimé (4e argument, `C000044` par défaut). |
| 27 | `Class.forName("org.apache.hive.jdbc.HiveDriver");` | Charge le pilote JDBC Hive. |
| 28 | `try (Connection cnx = DriverManager.getConnection(url, utilisateur, "");` | `try`-avec-ressources : connexion… |
| 29 | `Statement st = cnx.createStatement()) {` | … et `Statement`. |
| 30 | `st.execute("SET hive.query.results.cache.enabled=false");` | Désactive le cache de résultats : chaque requête doit réellement lire l'instantané demandé. |
| 31 | `List<String[]> instantanes = new ArrayList<>();` | Liste des instantanés, chacun sous forme de tableau `{id, date, opération}`. |
| 32 | `try (ResultSet rs = st.executeQuery(` | Exécute la requête sur la table de métadonnées… |
| 33 | `"SELECT snapshot_id, committed_at, operation FROM " + table + ".snapshots ORDER BY committed_at")) {` | … `<table>.snapshots` (exposée par Hive 4 pour les tables Iceberg), triée par date de validation (`committed_at`). |
| 34 | `while (rs.next()) {` | Pour chaque instantané… |
| 35 | `instantanes.add(new String[] {rs.getString(1), rs.getString(2), rs.getString(3)});` | … mémorise son identifiant, sa date et son opération (`append`, `overwrite`, `delete`…), lus en texte. |
| 36 | `}` | Fin de la boucle. |
| 37 | `}` | Fin du `try` : résultat fermé (on lit tout avant de lancer d'autres requêtes sur le même `Statement`). |
| 38 | `for (String[] s : instantanes) {` | Pour chaque instantané mémorisé… |
| 39 | `long lignes;` | … nombre total de lignes… |
| 40 | `long present;` | … nombre de lignes du client supprimé. |
| 41 | `try (ResultSet rs = st.executeQuery("SELECT COUNT(*), SUM(CASE WHEN id = '" + supprime` | Requête de **voyage dans le temps** : compte les lignes et, avec `SUM(CASE WHEN id = '…' THEN 1 ELSE 0 END)`, les occurrences du client… |
| 42 | `+ "' THEN 1 ELSE 0 END) FROM " + table + " FOR SYSTEM_VERSION AS OF " + s[0])) {` | … sur la table **telle qu'elle était** à l'instantané `s[0]` (`FOR SYSTEM_VERSION AS OF`). La requête est construite par concaténation : acceptable pour un outil de TP, mais une valeur venant d'un utilisateur devrait passer par un `PreparedStatement` (risque d'injection SQL). |
| 43 | `rs.next();` | Place le curseur sur l'unique ligne de résultat (un agrégat sans `GROUP BY` renvoie toujours une ligne). |
| 44 | `lignes = rs.getLong(1);` | Lit le nombre de lignes. |
| 45 | `present = rs.getLong(2);` | Lit le nombre d'occurrences du client (`getLong` renvoie 0 pour un SQL `NULL`). |
| 46 | `}` | Fin du `try` : résultat fermé. |
| 47 | `System.out.printf("ICEBERG instantane=%s le=%s operation=%s lignes=%d %s_present=%s%n",` | Affiche une ligne `ICEBERG instantane=… le=… operation=… lignes=… <id>_present=…`… |
| 48 | `s[0], s[1], s[2], lignes, supprime, present > 0 ? "oui" : "non");` | … avec les valeurs de l'instantané ; `oui` si le client y figure, `non` sinon. |
| 49 | `}` | Fin de la boucle. |
| 50 | `try (ResultSet rs = st.executeQuery("SELECT COUNT(*) FROM " + table)) {` | Compte les lignes de l'état **courant** de la table (sans clause de voyage dans le temps). |
| 51 | `rs.next();` | Place le curseur sur la ligne de résultat. |
| 52 | `System.out.println("ICEBERG etat_courant lignes=" + rs.getLong(1));` | Affiche le nombre de lignes actuel. |
| 53 | `}` | Fin du `try`. |
| 54 | `System.out.println("HDD_ICEBERG instantanes=" + instantanes.size());` | Affiche le nombre d'instantanés parcourus (`HDD_ICEBERG instantanes=…`). |
| 55 | `}` | Fin du `try` : statement et connexion fermés. |
| 56 | `}` | Fin de `main`. |
| 57 | `}` | Fin de la classe. |

## À retenir

- Iceberg garde un **instantané** par modification ; `<table>.snapshots` les liste.
- `FOR SYSTEM_VERSION AS OF <id>` interroge la table telle qu'elle était à cet instantané.
- Une suppression n'efface pas les données des anciens instantanés : pour un effacement réel, il faut les expirer.
- Préférer un `PreparedStatement` dès qu'une valeur saisie entre dans une requête.
