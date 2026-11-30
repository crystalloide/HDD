package fr.orsys.hdd.tp6;

import java.text.SimpleDateFormat;
import java.util.Date;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.BlockLocation;
import org.apache.hadoop.fs.ContentSummary;
import org.apache.hadoop.fs.FileStatus;
import org.apache.hadoop.fs.FileSystem;
import org.apache.hadoop.fs.LocatedFileStatus;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.fs.RemoteIterator;

/**
 * TP6, étape 2 — lire les métadonnées : FileStatus, BlockLocation, ContentSummary, globStatus.
 *
 *   hadoop jar tp6.jar fr.orsys.hdd.tp6.InspecteurHdfs <répertoire HDFS> [motif glob]
 *
 *  - parcours récursif paresseux (listFiles) : chaque LocatedFileStatus porte déjà ses blocs ;
 *  - détail des blocs d'un fichier (getFileBlockLocations) : décalage, longueur, hôtes ;
 *  - résumé de l'arborescence (getContentSummary) : nombre de fichiers, volume, quotas ;
 *  - filtrage par motif (globStatus) : * ? [abc] {a,b} comme dans le shell.
 */
public class InspecteurHdfs {

  public static void main(String[] args) throws Exception {
    if (args.length < 1) {
      System.err.println("Usage : InspecteurHdfs <repertoire HDFS> [motif glob]");
      System.exit(2);
    }
    Path racine = new Path(args[0]);
    SimpleDateFormat date = new SimpleDateFormat("yyyy-MM-dd HH:mm");
    try (FileSystem fs = racine.getFileSystem(new Configuration())) {

      System.out.println("=== Parcours recursif (listFiles) de " + racine);
      int maxBlocs = 0;
      Path plusDecoupe = null;
      RemoteIterator<LocatedFileStatus> it = fs.listFiles(racine, true);
      while (it.hasNext()) {
        LocatedFileStatus st = it.next();
        System.out.printf("  %-45s %10d o  repl=%d  bloc=%3d Mo  %s %s:%s  %s  blocs=%d%n",
            st.getPath().toUri().getPath(), st.getLen(), st.getReplication(),
            st.getBlockSize() / (1024 * 1024), st.getPermission(), st.getOwner(), st.getGroup(),
            date.format(new Date(st.getModificationTime())), st.getBlockLocations().length);
        if (st.getBlockLocations().length > maxBlocs) {
          maxBlocs = st.getBlockLocations().length;
          plusDecoupe = st.getPath();
        }
      }

      if (plusDecoupe != null) {
        System.out.println("=== Blocs de " + plusDecoupe.toUri().getPath() + " (getFileBlockLocations)");
        FileStatus st = fs.getFileStatus(plusDecoupe);
        BlockLocation[] blocs = fs.getFileBlockLocations(st, 0, st.getLen());
        for (BlockLocation b : blocs) {
          System.out.printf("  decalage=%9d  longueur=%8d  hotes=%s%n",
              b.getOffset(), b.getLength(), String.join(",", b.getHosts()));
        }
        System.out.printf("HDD_BLOCS fichier=%s nb_blocs=%d%n", plusDecoupe.getName(), blocs.length);
      }

      ContentSummary cs = fs.getContentSummary(racine);
      System.out.println("=== Resume (getContentSummary) de " + racine);
      System.out.printf("  fichiers=%d  repertoires=%d  octets=%d  espace_consomme=%d  quota_noms=%d  quota_espace=%d%n",
          cs.getFileCount(), cs.getDirectoryCount(), cs.getLength(), cs.getSpaceConsumed(),
          cs.getQuota(), cs.getSpaceQuota());
      System.out.printf("HDD_RESUME fichiers=%d repertoires=%d octets=%d%n",
          cs.getFileCount(), cs.getDirectoryCount(), cs.getLength());

      if (args.length > 1) {
        System.out.println("=== Motif (globStatus) " + args[1]);
        FileStatus[] trouves = fs.globStatus(new Path(args[1]));
        int n = trouves == null ? 0 : trouves.length;
        if (trouves != null) {
          for (FileStatus f : trouves) {
            System.out.printf("  %-45s %10d o%n", f.getPath().toUri().getPath(), f.getLen());
          }
        }
        System.out.printf("HDD_GLOB motif=%s trouves=%d%n", args[1], n);
      }
    }
  }
}
