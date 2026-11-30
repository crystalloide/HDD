package fr.orsys.hdd.tp6;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.FSDataInputStream;
import org.apache.hadoop.fs.FSDataOutputStream;
import org.apache.hadoop.fs.FileChecksum;
import org.apache.hadoop.fs.FileStatus;
import org.apache.hadoop.fs.FileSystem;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.IOUtils;
import org.apache.hadoop.util.StringUtils;

/**
 * TP6, étape 1 — écrire dans HDFS avec l'API FileSystem.
 *
 *   hadoop jar tp6.jar fr.orsys.hdd.tp6.DepotHdfs <répertoire local> <répertoire HDFS>
 *
 *  1. copie les fichiers .csv du répertoire local dans <HDFS>/brut (copyFromLocalFile) ;
 *  2. écrit leur concaténation dans <HDFS>/gros/clients_concat.csv avec des blocs de 1 Mo
 *     (fs.create avec taille de bloc explicite) : le fichier est découpé en plusieurs blocs ;
 *  3. écrit un manifeste (nom;taille;somme de contrôle) avec un FSDataOutputStream ;
 *  4. relit le manifeste avec un FSDataInputStream.
 */
public class DepotHdfs {

  static final long BLOC_1_MO = 1024L * 1024L;     // minimum accepté par le NameNode (dfs.namenode.fs-limits.min-block-size)

  public static void main(String[] args) throws Exception {
    if (args.length != 2) {
      System.err.println("Usage : DepotHdfs <repertoire local> <repertoire HDFS>");
      System.exit(2);
    }
    File local = new File(args[0]);
    File[] csv = local.listFiles((d, n) -> n.endsWith(".csv"));
    if (csv == null || csv.length == 0) {
      System.err.println("Aucun fichier .csv dans " + local);
      System.exit(1);
    }
    Arrays.sort(csv);

    Configuration conf = new Configuration();          // lit core-site.xml et hdfs-site.xml (HADOOP_CONF_DIR)
    Path racine = new Path(args[1]);
    try (FileSystem fs = racine.getFileSystem(conf)) {
      System.out.println("Systeme de fichiers : " + fs.getUri() + " (" + fs.getClass().getSimpleName() + ")");

      // 1. copie depuis le système de fichiers local
      Path brut = new Path(racine, "brut");
      fs.mkdirs(brut);
      for (File f : csv) {
        fs.copyFromLocalFile(false, true, new Path(f.getAbsolutePath()), new Path(brut, f.getName()));
      }

      // 2. un fichier en plusieurs blocs : taille de bloc choisie à la création
      Path gros = new Path(racine, "gros/clients_concat.csv");
      short replication = fs.getDefaultReplication(gros);
      long octets = 0;
      try (FSDataOutputStream out = fs.create(gros, true, 4096, replication, BLOC_1_MO)) {
        for (File f : csv) {
          try (InputStream in = new FileInputStream(f)) {
            IOUtils.copyBytes(in, out, 4096, false);
          }
          octets += f.length();
        }
      }

      // 3. manifeste : une ligne par fichier copié
      Path manifeste = new Path(racine, "MANIFESTE.txt");
      try (FSDataOutputStream out = fs.create(manifeste, true)) {
        for (FileStatus st : fs.listStatus(brut)) {
          FileChecksum ck = fs.getFileChecksum(st.getPath());
          String somme = ck == null ? "-" : ck.getAlgorithmName() + ":" + StringUtils.byteToHexString(ck.getBytes()).substring(0, 16);
          out.write((st.getPath().getName() + ";" + st.getLen() + ";" + somme + "\n").getBytes(StandardCharsets.UTF_8));
        }
      }

      // 4. relecture
      System.out.println("--- " + manifeste);
      try (FSDataInputStream in = fs.open(manifeste);
           BufferedReader r = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8))) {
        String ligne;
        while ((ligne = r.readLine()) != null) {
          System.out.println("  " + ligne);
        }
      }
      System.out.printf("HDD_DEPOT fichiers=%d octets=%d gros=%s taille_bloc=%d%n",
          csv.length, octets, gros, fs.getFileStatus(gros).getBlockSize());
    }
  }
}
