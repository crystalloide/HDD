package fr.orsys.hdd.tp9;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.Statement;
import java.util.Locale;

/**
 * Mesure, par JDBC, la durée de deux requêtes sur les quatre tables du TP9
 * (texte, texte gzip, ORC Zstandard, Parquet Snappy) qui ont exactement le même contenu.
 *
 *   java -cp "$HIVE_JDBC:tp9.jar" fr.orsys.hdd.tp9.MesureFormats jdbc:hive2://hiveserver2:10000/default hive
 *
 *  - agrégat complet : nombre de lignes et CA par ville (lit 2 colonnes sur 8) ;
 *  - requête sélective : CA des clients « entreprise » (filtre + 1 colonne).
 * Le cache de résultats de Hive est désactivé, une requête de chauffe ouvre la session
 * Tez, et chaque requête est jouée deux fois (on garde la meilleure durée).
 */
public class MesureFormats {

  static final String[] TABLES = {"ventes_csv", "ventes_csv_gz", "ventes_orc", "ventes_parquet"};

  static long[] mesurer(Statement st, String sql) throws Exception {
    long meilleur = Long.MAX_VALUE;
    long signature = 0;
    for (int essai = 0; essai < 2; essai++) {
      long debut = System.nanoTime();
      long s = 0;
      try (ResultSet rs = st.executeQuery(sql)) {
        while (rs.next()) {
          s += Math.round(rs.getDouble(rs.getMetaData().getColumnCount()) * 100);
        }
      }
      meilleur = Math.min(meilleur, (System.nanoTime() - debut) / 1_000_000);
      signature = s;
    }
    return new long[] {meilleur, signature};
  }

  public static void main(String[] args) throws Exception {
    String url = args.length > 0 ? args[0] : "jdbc:hive2://hiveserver2:10000/default";
    String utilisateur = args.length > 1 ? args[1] : "hive";
    Class.forName("org.apache.hive.jdbc.HiveDriver");
    try (Connection cnx = DriverManager.getConnection(url, utilisateur, "");
         Statement st = cnx.createStatement()) {
      st.execute("SET hive.query.results.cache.enabled=false");
      st.executeQuery("SELECT COUNT(*) FROM tp9.ventes_orc").close();          // chauffe : session Tez
      System.out.printf("%-16s %12s %14s%n", "table", "agregat (ms)", "selectif (ms)");
      Long reference = null;
      boolean identiques = true;
      for (String t : TABLES) {
        long[] a = mesurer(st, "SELECT ville, COUNT(*) AS n, SUM(ca) AS ca FROM tp9." + t + " GROUP BY ville");
        long[] s = mesurer(st, "SELECT SUM(ca) FROM tp9." + t + " WHERE segment = 'entreprise'");
        System.out.printf(Locale.ROOT, "%-16s %12d %14d%n", t, a[0], s[0]);
        System.out.printf("FORMAT_MESURE table=%s agregat_ms=%d selectif_ms=%d signature=%d%n", t, a[0], s[0], a[1]);
        if (reference == null) {
          reference = a[1];
        } else if (reference != a[1]) {
          identiques = false;
        }
      }
      System.out.println("HDD_FORMATS resultats_identiques=" + identiques);
    }
  }
}
