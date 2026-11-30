# `DroitsHdfs.java` — explication ligne à ligne

**Fichier source** : `tp/tp6-hdfs-api/src/main/java/fr/orsys/hdd/tp6/DroitsHdfs.java`  
**En bref** : TP6 étape 3 — droits POSIX et ACL HDFS par programme, puis test d'accès sous trois identités avec `UserGroupInformation.doAs`.

## Rôle du programme

Le programme, lancé en tant que superutilisateur HDFS (`HADOOP_USER_NAME=hadoop`, car `setOwner` lui est réservé) :
1. crée `<rep>/protege` (droits `750`, propriétaire `crm_admin:crm`) et un fichier `rapport.csv` (`640`) ;
2. ajoute des **ACL** : lecture pour le groupe `marketing`, plus une ACL **par défaut** héritée par les futurs fichiers du répertoire ;
3. tente de lister et de lire le rapport sous l'identité de `crm_admin` (propriétaire), `bob` (groupe `marketing`) et `eve` (groupe `stagiaires`).

Résultat attendu : `crm_admin` et `bob` accèdent, `eve` est refusée.

En authentification « simple », le NameNode croit le nom d'utilisateur annoncé. Avec Kerberos, `doAs` exige un utilisateur proxy autorisé (`hadoop.proxyuser.*`) : c'est ainsi que Hue agit pour le compte de ses utilisateurs.

Lancement : `HADOOP_USER_NAME=hadoop hadoop jar tp6.jar fr.orsys.hdd.tp6.DroitsHdfs <répertoire HDFS>`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp6;` | Déclare le paquetage `fr.orsys.hdd.tp6`. |
| 3 | `import java.io.BufferedReader;` | Importe `BufferedReader`. |
| 4 | `import java.io.InputStreamReader;` | Importe `InputStreamReader`. |
| 5 | `import java.nio.charset.StandardCharsets;` | Importe `StandardCharsets`. |
| 6 | `import java.security.PrivilegedExceptionAction;` | Importe `PrivilegedExceptionAction`, l'interface de l'action exécutée « sous l'identité de » (elle peut lever une exception). |
| 7 | `import java.util.List;` | Importe `List`. |
| 9 | `import org.apache.hadoop.conf.Configuration;` | Importe `Configuration`. |
| 10 | `import org.apache.hadoop.fs.FSDataOutputStream;` | Importe `FSDataOutputStream`. |
| 11 | `import org.apache.hadoop.fs.FileSystem;` | Importe `FileSystem`. |
| 12 | `import org.apache.hadoop.fs.Path;` | Importe `Path`. |
| 13 | `import org.apache.hadoop.fs.permission.AclEntry;` | Importe `AclEntry`, une entrée d'ACL. |
| 14 | `import org.apache.hadoop.fs.permission.AclEntryScope;` | Importe `AclEntryScope` : `ACCESS` (s'applique à l'objet) ou `DEFAULT` (héritée par les nouveaux enfants d'un répertoire). |
| 15 | `import org.apache.hadoop.fs.permission.AclEntryType;` | Importe `AclEntryType` : `USER`, `GROUP`, `MASK` ou `OTHER`. |
| 16 | `import org.apache.hadoop.fs.permission.AclStatus;` | Importe `AclStatus`, l'état des ACL d'un chemin. |
| 17 | `import org.apache.hadoop.fs.permission.FsAction;` | Importe `FsAction`, une combinaison de droits (`READ`, `READ_EXECUTE`, `ALL`…). |
| 18 | `import org.apache.hadoop.fs.permission.FsPermission;` | Importe `FsPermission`, les droits POSIX (propriétaire/groupe/autres). |
| 19 | `import org.apache.hadoop.security.UserGroupInformation;` | Importe `UserGroupInformation`, la classe Hadoop qui représente une identité (utilisateur et groupes). |
| 21–33 | `/**`<br>`* TP6, étape 3 — droits POSIX et ACL par programme, puis contrôle d'accès « sous l'identité de ».`<br>`*`<br>`*   HADOOP_USER_NAME=hadoop hadoop jar tp6.jar fr.orsys.hdd.tp6.DroitsHdfs <répertoire HDFS>`<br>`*`<br>`* (setOwner est réservé au superutilisateur : on lance le programme en tant que « hadoop ».)`<br>`*  1. crée <rep>/protege (750, crm_admin:crm) et un fichier rapport.csv (640) ;`<br>`*  2. ajoute des ACL : groupe marketing en lecture, plus une ACL par défaut (héritée) ;`<br>`*  3. tente de lister et de lire en tant que crm_admin, bob (marketing) et eve (stagiaires)`<br>`*     avec UserGroupInformation.createRemoteUser(...).doAs(...).`<br>`* Authentification « simple » : le NameNode croit le nom annoncé. Avec Kerberos, doAs exige`<br>`* un utilisateur proxy autorisé (hadoop.proxyuser.*) : c'est ce que fait Hue.`<br>`*/` | Javadoc : objectif de l'étape 3, ligne de lancement (en tant que `hadoop`, seul autorisé à faire `setOwner`), les trois étapes, et la différence entre authentification simple et Kerberos (utilisateur proxy, comme Hue). |
| 34 | `public class DroitsHdfs {` | Déclare la classe `DroitsHdfs`. |
| 36 | `static AclEntry acl(AclEntryScope portee, AclEntryType type, String nom, FsAction droits) {` | Méthode utilitaire `acl` : fabrique une entrée d'ACL à partir de sa portée, son type, son nom et ses droits. |
| 37 | `return new AclEntry.Builder().setScope(portee).setType(type).setName(nom).setPermission(droits).build();` | Utilise le builder `AclEntry.Builder` : chaque `set…` renvoie le builder, `build()` produit l'entrée. |
| 38 | `}` | Fin de `acl`. |
| 40 | `public static void main(String[] args) throws Exception {` | Point d'entrée. |
| 41 | `if (args.length != 1) {` | Un argument attendu (répertoire HDFS de travail)… |
| 42 | `System.err.println("Usage : DroitsHdfs <repertoire HDFS>");` | … sinon affiche l'usage… |
| 43 | `System.exit(2);` | … et quitte avec le code 2. |
| 44 | `}` | Fin du `if`. |
| 45 | `Configuration conf = new Configuration();` | Crée la configuration Hadoop. |
| 46 | `Path protege = new Path(args[0], "protege");` | Chemin `<rep>/protege`. |
| 47 | `Path rapport = new Path(protege, "rapport.csv");` | Chemin `<rep>/protege/rapport.csv`. |
| 48 | `System.out.println("Identite courante : " + UserGroupInformation.getCurrentUser().getShortUserName());` | Affiche l'identité sous laquelle tourne le programme (`hadoop` si `HADOOP_USER_NAME=hadoop`). |
| 50 | `try (FileSystem fs = protege.getFileSystem(conf)) {` | `try`-avec-ressources : `FileSystem` du superutilisateur. |
| 51 | `// 1. création, propriétaire, droits POSIX` | Commentaire : étape 1. |
| 52 | `fs.mkdirs(protege);` | Crée le répertoire protégé (et ses parents). |
| 53 | `try (FSDataOutputStream out = fs.create(rapport, true)) {` | Crée (ou écrase) le fichier rapport… |
| 54 | `out.write("ville;ca\nLYON;8811201.37\n".getBytes(StandardCharsets.UTF_8));` | … et y écrit deux lignes CSV (en-tête + une ville), converties en octets UTF-8. |
| 55 | `}` | Fin du `try` : le fichier est fermé. |
| 56 | `fs.setOwner(protege, "crm_admin", "crm");` | Donne le répertoire à l'utilisateur `crm_admin` et au groupe `crm` (opération réservée au superutilisateur). |
| 57 | `fs.setOwner(rapport, "crm_admin", "crm");` | Même chose pour le fichier. |
| 58 | `fs.setPermission(protege, new FsPermission((short) 0750));` | Droits du répertoire : `0750` — attention, en Java un littéral qui commence par `0` est **octal** : `rwx` pour le propriétaire, `r-x` pour le groupe, rien pour les autres. Le transtypage `(short)` correspond au constructeur de `FsPermission`. |
| 59 | `fs.setPermission(rapport, new FsPermission((short) 0640));` | Droits du fichier : `0640` = `rw-` / `r--` / `---`. |
| 61 | `// 2. ACL : exception nommée pour le groupe marketing (+ ACL par défaut, héritée par les créations)` | Commentaire : étape 2, une exception nommée pour le groupe `marketing`, plus une ACL par défaut héritée par les créations. |
| 62 | `fs.modifyAclEntries(protege, List.of(` | Ajoute des entrées d'ACL au répertoire sans supprimer les existantes (`modifyAclEntries`). `List.of` (Java 9+) crée une liste immuable… |
| 63 | `acl(AclEntryScope.ACCESS, AclEntryType.GROUP, "marketing", FsAction.READ_EXECUTE),` | … entrée d'accès : groupe `marketing` en lecture + traversée (`r-x`), nécessaire pour lister le répertoire… |
| 64 | `acl(AclEntryScope.DEFAULT, AclEntryType.GROUP, "marketing", FsAction.READ_EXECUTE)));` | … entrée par défaut identique : les fichiers et sous-répertoires créés ensuite dans `protege` en hériteront. |
| 65 | `fs.modifyAclEntries(rapport, List.of(` | Ajoute au fichier `rapport.csv`… |
| 66 | `acl(AclEntryScope.ACCESS, AclEntryType.GROUP, "marketing", FsAction.READ)));` | … une entrée d'accès : groupe `marketing` en lecture seule (une ACL par défaut n'a de sens que sur un répertoire). |
| 68 | `AclStatus st = fs.getAclStatus(protege);` | Relit l'état des ACL du répertoire. |
| 69 | `System.out.println("--- " + protege + "  proprietaire=" + st.getOwner() + ":" + st.getGroup()` | Affiche le chemin, le propriétaire et le groupe… |
| 70 | `+ "  droits=" + fs.getFileStatus(protege).getPermission());` | … ainsi que les droits POSIX du répertoire. |
| 71 | `for (AclEntry e : st.getEntries()) {` | Parcourt les entrées d'ACL étendues… |
| 72 | `System.out.println("  acl " + e);` | … et affiche chacune (ex. `group:marketing:r-x`, `default:group:marketing:r-x`). |
| 73 | `}` | Fin de la boucle. |
| 74 | `}` | Fin du `try` : `FileSystem` du superutilisateur fermé. |
| 76 | `// 3. contrôle d'accès sous trois identités` | Commentaire : étape 3, contrôle d'accès sous trois identités. |
| 77 | `StringBuilder bilan = new StringBuilder("HDD_ACCES");` | `StringBuilder` qui accumule la ligne de synthèse, initialisée à `HDD_ACCES`. |
| 78 | `for (String utilisateur : new String[] {"crm_admin", "bob", "eve"}) {` | Boucle sur les trois utilisateurs à tester. |
| 79 | `UserGroupInformation ugi = UserGroupInformation.createRemoteUser(utilisateur);` | Crée une identité « distante » pour cet utilisateur, sans mot de passe ni ticket : en authentification simple, le NameNode croit ce nom. |
| 80 | `String resultat;` | Message de résultat pour cet utilisateur. |
| 81 | `try {` | Bloc `try` : l'accès peut être refusé. |
| 82 | `resultat = ugi.doAs((PrivilegedExceptionAction<String>) () -> {` | Exécute la lambda **sous l'identité** `ugi`. Le transtypage en `PrivilegedExceptionAction<String>` lève l'ambiguïté entre les deux surcharges de `doAs` ; la lambda renvoie une chaîne. |
| 83 | `// newInstance : une instance propre à cet utilisateur (FileSystem.get la mettrait en cache)` | Commentaire : `newInstance` crée une instance de `FileSystem` propre à cet utilisateur, hors du cache utilisé par `FileSystem.get`, et que l'on peut fermer sans effet de bord. |
| 84 | `try (FileSystem fsu = FileSystem.newInstance(protege.toUri(), conf);` | `try`-avec-ressources : ouvre le `FileSystem` sous l'identité courante (`bob`, `eve`…)… |
| 85 | `BufferedReader r = new BufferedReader(new InputStreamReader(fsu.open(rapport), StandardCharsets.UTF_8))) {` | … et ouvre `rapport.csv` en lecture : il faut la traversée (`x`) sur le répertoire et la lecture (`r`) sur le fichier, sinon le NameNode refuse. |
| 86 | `int n = fsu.listStatus(protege).length;` | Liste le répertoire (il faut `r-x` dessus) et compte ses entrées. |
| 87 | `return "OK (" + n + " fichier, 1re ligne : " + r.readLine() + ")";` | Renvoie `OK`, le nombre de fichiers et la première ligne du rapport (`ville;ca`). |
| 88 | `}` | Fin du `try` interne : flux et `FileSystem` fermés. |
| 89 | `});` | Fin de la lambda et de l'appel `doAs`. |
| 90 | `bilan.append(' ').append(utilisateur).append("=OK");` | Accès réussi : ajoute ` utilisateur=OK` au bilan (les `append` s'enchaînent). |
| 91 | `} catch (org.apache.hadoop.security.AccessControlException e) {` | Accès refusé : le NameNode renvoie une `AccessControlException` Hadoop. Le nom complet évite la confusion avec `java.security.AccessControlException`. |
| 92 | `resultat = "REFUSE (" + e.getMessage().split("\n")[0].replaceAll("^.*Permission denied", "Permission denied") + ")";` | Construit un message court : première ligne du message d'erreur, en supprimant tout ce qui précède `Permission denied`. |
| 93 | `bilan.append(' ').append(utilisateur).append("=REFUSE");` | Ajoute ` utilisateur=REFUSE` au bilan. |
| 94 | `}` | Fin du `try`/`catch`. |
| 95 | `System.out.printf("  %-10s %s%n", utilisateur, resultat);` | Affiche l'utilisateur (aligné sur 10 caractères) et son résultat. |
| 96 | `}` | Fin de la boucle. |
| 97 | `System.out.println(bilan);` | Affiche la ligne de synthèse, par exemple `HDD_ACCES crm_admin=OK bob=OK eve=REFUSE`. |
| 98 | `}` | Fin de `main`. |
| 99 | `}` | Fin de la classe. |

## À retenir

- Droits POSIX : `setOwner` (superutilisateur), `setPermission(new FsPermission((short) 0750))` — littéral **octal**.
- ACL : entrées `ACCESS` (sur l'objet) et `DEFAULT` (héritées, sur les répertoires seulement) ; `modifyAclEntries` ajoute sans effacer.
- `UserGroupInformation.createRemoteUser(...).doAs(...)` exécute du code sous une autre identité ; avec Kerberos, il faut passer par un utilisateur proxy.
- Un refus d'accès se traduit par une `org.apache.hadoop.security.AccessControlException`.
