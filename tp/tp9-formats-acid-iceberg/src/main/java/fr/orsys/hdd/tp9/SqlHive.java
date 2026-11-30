package fr.orsys.hdd.tp9;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.ResultSetMetaData;
import java.sql.Statement;

/**
 * Petit client JDBC générique (HiveServer2 ou Impala) : exécute les requêtes passées en
 * arguments, dans l'ordre, sur la même connexion, et affiche les résultats séparés par
 * des tabulations (facile à exploiter avec grep / awk dans un paragraphe %sh).
 *
 *   java -cp "$HIVE_JDBC:tp9.jar" fr.orsys.hdd.tp9.SqlHive <url> <utilisateur> "<requête 1>" ["<requête 2>" ...]
 */
public class SqlHive {

  public static void main(String[] args) throws Exception {
    if (args.length < 3) {
      System.err.println("Usage : SqlHive <url> <utilisateur> <requete> [<requete> ...]");
      System.exit(2);
    }
    Class.forName("org.apache.hive.jdbc.HiveDriver");
    try (Connection cnx = DriverManager.getConnection(args[0], args[1], "");
         Statement st = cnx.createStatement()) {
      for (int i = 2; i < args.length; i++) {
        String sql = args[i].trim();
        System.out.println("> " + sql.replaceAll("\\s+", " "));
        if (st.execute(sql)) {
          try (ResultSet rs = st.getResultSet()) {
            ResultSetMetaData md = rs.getMetaData();
            while (rs.next()) {
              StringBuilder ligne = new StringBuilder();
              for (int c = 1; c <= md.getColumnCount(); c++) {
                if (c > 1) {
                  ligne.append('\t');
                }
                String v = rs.getString(c);
                ligne.append(v == null ? "NULL" : v.trim());
              }
              System.out.println(ligne);
            }
          }
        }
      }
    }
  }
}
