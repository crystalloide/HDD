package fr.orsys.hdd.tp6;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.security.PrivilegedExceptionAction;
import java.util.List;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.FSDataOutputStream;
import org.apache.hadoop.fs.FileSystem;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.fs.permission.AclEntry;
import org.apache.hadoop.fs.permission.AclEntryScope;
import org.apache.hadoop.fs.permission.AclEntryType;
import org.apache.hadoop.fs.permission.AclStatus;
import org.apache.hadoop.fs.permission.FsAction;
import org.apache.hadoop.fs.permission.FsPermission;
import org.apache.hadoop.security.UserGroupInformation;

/**
 * TP6, étape 3 — droits POSIX et ACL par programme, puis contrôle d'accès « sous l'identité de ».
 *
 *   HADOOP_USER_NAME=hadoop hadoop jar tp6.jar fr.orsys.hdd.tp6.DroitsHdfs <répertoire HDFS>
 *
 * (setOwner est réservé au superutilisateur : on lance le programme en tant que « hadoop ».)
 *  1. crée <rep>/protege (750, crm_admin:crm) et un fichier rapport.csv (640) ;
 *  2. ajoute des ACL : groupe marketing en lecture, plus une ACL par défaut (héritée) ;
 *  3. tente de lister et de lire en tant que crm_admin, bob (marketing) et eve (stagiaires)
 *     avec UserGroupInformation.createRemoteUser(...).doAs(...).
 * Authentification « simple » : le NameNode croit le nom annoncé. Avec Kerberos, doAs exige
 * un utilisateur proxy autorisé (hadoop.proxyuser.*) : c'est ce que fait Hue.
 */
public class DroitsHdfs {

  static AclEntry acl(AclEntryScope portee, AclEntryType type, String nom, FsAction droits) {
    return new AclEntry.Builder().setScope(portee).setType(type).setName(nom).setPermission(droits).build();
  }

  public static void main(String[] args) throws Exception {
    if (args.length != 1) {
      System.err.println("Usage : DroitsHdfs <repertoire HDFS>");
      System.exit(2);
    }
    Configuration conf = new Configuration();
    Path protege = new Path(args[0], "protege");
    Path rapport = new Path(protege, "rapport.csv");
    System.out.println("Identite courante : " + UserGroupInformation.getCurrentUser().getShortUserName());

    try (FileSystem fs = protege.getFileSystem(conf)) {
      // 1. création, propriétaire, droits POSIX
      fs.mkdirs(protege);
      try (FSDataOutputStream out = fs.create(rapport, true)) {
        out.write("ville;ca\nLYON;8811201.37\n".getBytes(StandardCharsets.UTF_8));
      }
      fs.setOwner(protege, "crm_admin", "crm");
      fs.setOwner(rapport, "crm_admin", "crm");
      fs.setPermission(protege, new FsPermission((short) 0750));
      fs.setPermission(rapport, new FsPermission((short) 0640));

      // 2. ACL : exception nommée pour le groupe marketing (+ ACL par défaut, héritée par les créations)
      fs.modifyAclEntries(protege, List.of(
          acl(AclEntryScope.ACCESS, AclEntryType.GROUP, "marketing", FsAction.READ_EXECUTE),
          acl(AclEntryScope.DEFAULT, AclEntryType.GROUP, "marketing", FsAction.READ_EXECUTE)));
      fs.modifyAclEntries(rapport, List.of(
          acl(AclEntryScope.ACCESS, AclEntryType.GROUP, "marketing", FsAction.READ)));

      AclStatus st = fs.getAclStatus(protege);
      System.out.println("--- " + protege + "  proprietaire=" + st.getOwner() + ":" + st.getGroup()
          + "  droits=" + fs.getFileStatus(protege).getPermission());
      for (AclEntry e : st.getEntries()) {
        System.out.println("  acl " + e);
      }
    }

    // 3. contrôle d'accès sous trois identités
    StringBuilder bilan = new StringBuilder("HDD_ACCES");
    for (String utilisateur : new String[] {"crm_admin", "bob", "eve"}) {
      UserGroupInformation ugi = UserGroupInformation.createRemoteUser(utilisateur);
      String resultat;
      try {
        resultat = ugi.doAs((PrivilegedExceptionAction<String>) () -> {
          // newInstance : une instance propre à cet utilisateur (FileSystem.get la mettrait en cache)
          try (FileSystem fsu = FileSystem.newInstance(protege.toUri(), conf);
               BufferedReader r = new BufferedReader(new InputStreamReader(fsu.open(rapport), StandardCharsets.UTF_8))) {
            int n = fsu.listStatus(protege).length;
            return "OK (" + n + " fichier, 1re ligne : " + r.readLine() + ")";
          }
        });
        bilan.append(' ').append(utilisateur).append("=OK");
      } catch (org.apache.hadoop.security.AccessControlException e) {
        resultat = "REFUSE (" + e.getMessage().split("\n")[0].replaceAll("^.*Permission denied", "Permission denied") + ")";
        bilan.append(' ').append(utilisateur).append("=REFUSE");
      }
      System.out.printf("  %-10s %s%n", utilisateur, resultat);
    }
    System.out.println(bilan);
  }
}
