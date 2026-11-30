package fr.orsys.hdd.tp9;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.List;

/**
 * Parcourt l'historique d'une table Iceberg et compte ses lignes à chaque instantané
 * (voyage dans le temps : FOR SYSTEM_VERSION AS OF <snapshot_id>).
 *
 *   java -cp "$HIVE_JDBC:tp9.jar" fr.orsys.hdd.tp9.VoyageIceberg jdbc:hive2://hiveserver2:10000/default hive tp9.clients_ice C000044
 *
 * Le dernier argument est un identifiant client supprimé : on vérifie qu'il existe encore
 * dans les instantanés antérieurs à la suppression (d'où l'importance de l'expiration
 * des instantanés pour un véritable effacement RGPD).
 */
public class VoyageIceberg {

  public static void main(String[] args) throws Exception {
    String url = args.length > 0 ? args[0] : "jdbc:hive2://hiveserver2:10000/default";
    String utilisateur = args.length > 1 ? args[1] : "hive";
    String table = args.length > 2 ? args[2] : "tp9.clients_ice";
    String supprime = args.length > 3 ? args[3] : "C000044";
    Class.forName("org.apache.hive.jdbc.HiveDriver");
    try (Connection cnx = DriverManager.getConnection(url, utilisateur, "");
         Statement st = cnx.createStatement()) {
      st.execute("SET hive.query.results.cache.enabled=false");
      List<String[]> instantanes = new ArrayList<>();
      try (ResultSet rs = st.executeQuery(
          "SELECT snapshot_id, committed_at, operation FROM " + table + ".snapshots ORDER BY committed_at")) {
        while (rs.next()) {
          instantanes.add(new String[] {rs.getString(1), rs.getString(2), rs.getString(3)});
        }
      }
      for (String[] s : instantanes) {
        long lignes;
        long present;
        try (ResultSet rs = st.executeQuery("SELECT COUNT(*), SUM(CASE WHEN id = '" + supprime
            + "' THEN 1 ELSE 0 END) FROM " + table + " FOR SYSTEM_VERSION AS OF " + s[0])) {
          rs.next();
          lignes = rs.getLong(1);
          present = rs.getLong(2);
        }
        System.out.printf("ICEBERG instantane=%s le=%s operation=%s lignes=%d %s_present=%s%n",
            s[0], s[1], s[2], lignes, supprime, present > 0 ? "oui" : "non");
      }
      try (ResultSet rs = st.executeQuery("SELECT COUNT(*) FROM " + table)) {
        rs.next();
        System.out.println("ICEBERG etat_courant lignes=" + rs.getLong(1));
      }
      System.out.println("HDD_ICEBERG instantanes=" + instantanes.size());
    }
  }
}
