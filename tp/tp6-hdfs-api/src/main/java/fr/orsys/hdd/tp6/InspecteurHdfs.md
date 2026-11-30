# `InspecteurHdfs.java` — explication ligne à ligne

**Fichier source** : `tp/tp6-hdfs-api/src/main/java/fr/orsys/hdd/tp6/InspecteurHdfs.java`  
**En bref** : TP6 étape 2 — lire les métadonnées HDFS : parcours récursif, emplacement des blocs, résumé d'arborescence et filtrage par motif glob.

## Rôle du programme

Le programme illustre les principales API de **lecture des métadonnées** :
- `listFiles(rep, true)` : parcours récursif « paresseux » ; chaque `LocatedFileStatus` porte déjà la liste de ses blocs ;
- `getFileBlockLocations` : détail des blocs d'un fichier (décalage, longueur, DataNodes qui en détiennent une copie) ;
- `getContentSummary` : nombre de fichiers et de répertoires, volume, espace consommé et quotas ;
- `globStatus` : filtrage par motif (`*`, `?`, `[abc]`, `{a,b}`), comme dans le shell.

Lancement : `hadoop jar tp6.jar fr.orsys.hdd.tp6.InspecteurHdfs <répertoire HDFS> [motif glob]`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp6;` | Déclare le paquetage `fr.orsys.hdd.tp6`. |
| 3 | `import java.text.SimpleDateFormat;` | Importe `SimpleDateFormat`, pour formater les dates de modification. |
| 4 | `import java.util.Date;` | Importe `java.util.Date`. |
| 6 | `import org.apache.hadoop.conf.Configuration;` | Importe `Configuration`. |
| 7 | `import org.apache.hadoop.fs.BlockLocation;` | Importe `BlockLocation`, la description d'un bloc (décalage, longueur, hôtes). |
| 8 | `import org.apache.hadoop.fs.ContentSummary;` | Importe `ContentSummary`, le résumé d'une arborescence. |
| 9 | `import org.apache.hadoop.fs.FileStatus;` | Importe `FileStatus`. |
| 10 | `import org.apache.hadoop.fs.FileSystem;` | Importe `FileSystem`. |
| 11 | `import org.apache.hadoop.fs.LocatedFileStatus;` | Importe `LocatedFileStatus`, un `FileStatus` enrichi des emplacements de blocs. |
| 12 | `import org.apache.hadoop.fs.Path;` | Importe `Path`. |
| 13 | `import org.apache.hadoop.fs.RemoteIterator;` | Importe `RemoteIterator`, un itérateur dont `hasNext`/`next` peuvent lever `IOException` (les résultats arrivent du NameNode par pages). |
| 15–24 | `/**`<br>`* TP6, étape 2 — lire les métadonnées : FileStatus, BlockLocation, ContentSummary, globStatus.`<br>`*`<br>`*   hadoop jar tp6.jar fr.orsys.hdd.tp6.InspecteurHdfs <répertoire HDFS> [motif glob]`<br>`*`<br>`*  - parcours récursif paresseux (listFiles) : chaque LocatedFileStatus porte déjà ses blocs ;`<br>`*  - détail des blocs d'un fichier (getFileBlockLocations) : décalage, longueur, hôtes ;`<br>`*  - résumé de l'arborescence (getContentSummary) : nombre de fichiers, volume, quotas ;`<br>`*  - filtrage par motif (globStatus) : * ? [abc] {a,b} comme dans le shell.`<br>`*/` | Javadoc : étape 2 du TP6, ligne de lancement et les quatre API démontrées. |
| 25 | `public class InspecteurHdfs {` | Déclare la classe `InspecteurHdfs`. |
| 27 | `public static void main(String[] args) throws Exception {` | Point d'entrée. |
| 28 | `if (args.length < 1) {` | Au moins un argument (le répertoire) est requis… |
| 29 | `System.err.println("Usage : InspecteurHdfs <repertoire HDFS> [motif glob]");` | … sinon affiche l'usage… |
| 30 | `System.exit(2);` | … et quitte avec le code 2. |
| 31 | `}` | Fin du `if`. |
| 32 | `Path racine = new Path(args[0]);` | Répertoire HDFS à inspecter. |
| 33 | `SimpleDateFormat date = new SimpleDateFormat("yyyy-MM-dd HH:mm");` | Format d'affichage des dates (`année-mois-jour heure:minute`, fuseau de la JVM). |
| 34 | `try (FileSystem fs = racine.getFileSystem(new Configuration())) {` | `try`-avec-ressources : `FileSystem` correspondant au chemin, avec une configuration créée à la volée. |
| 36 | `System.out.println("=== Parcours recursif (listFiles) de " + racine);` | Titre de la première partie. |
| 37 | `int maxBlocs = 0;` | Plus grand nombre de blocs rencontré. |
| 38 | `Path plusDecoupe = null;` | Fichier correspondant (le plus découpé). |
| 39 | `RemoteIterator<LocatedFileStatus> it = fs.listFiles(racine, true);` | Lance le parcours **récursif** (`true`) : seuls les fichiers sont renvoyés, pas les répertoires. |
| 40 | `while (it.hasNext()) {` | Tant qu'il reste des fichiers… |
| 41 | `LocatedFileStatus st = it.next();` | … récupère le suivant. |
| 42 | `System.out.printf("  %-45s %10d o  repl=%d  bloc=%3d Mo  %s %s:%s  %s  blocs=%d%n",` | Affiche une ligne formatée : chemin (aligné à gauche sur 45 caractères), taille en octets (`o`), réplication, taille de bloc en Mio, droits, propriétaire:groupe, date, nombre de blocs… |
| 43 | `st.getPath().toUri().getPath(), st.getLen(), st.getReplication(),` | … chemin sans le schéma ni l'hôte (`toUri().getPath()`), taille, facteur de réplication… |
| 44 | `st.getBlockSize() / (1024 * 1024), st.getPermission(), st.getOwner(), st.getGroup(),` | … taille de bloc convertie en Mio (division entière), droits (ex. `rw-r--r--`), propriétaire, groupe… |
| 45 | `date.format(new Date(st.getModificationTime())), st.getBlockLocations().length);` | … date de modification (millisecondes → `Date` → texte) et nombre de blocs (`getBlockLocations().length`, déjà fourni par `listFiles`). |
| 46 | `if (st.getBlockLocations().length > maxBlocs) {` | Si ce fichier a plus de blocs que le maximum courant… |
| 47 | `maxBlocs = st.getBlockLocations().length;` | … on met à jour le maximum… |
| 48 | `plusDecoupe = st.getPath();` | … et on retient son chemin. |
| 49 | `}` | Fin du `if`. |
| 50 | `}` | Fin de la boucle. |
| 52 | `if (plusDecoupe != null) {` | Si au moins un fichier a été trouvé… |
| 53 | `System.out.println("=== Blocs de " + plusDecoupe.toUri().getPath() + " (getFileBlockLocations)");` | … affiche le titre de la deuxième partie. |
| 54 | `FileStatus st = fs.getFileStatus(plusDecoupe);` | Relit les métadonnées du fichier le plus découpé. |
| 55 | `BlockLocation[] blocs = fs.getFileBlockLocations(st, 0, st.getLen());` | Demande les blocs qui couvrent la plage `[0, taille]`, c'est-à-dire tout le fichier. |
| 56 | `for (BlockLocation b : blocs) {` | Pour chaque bloc… |
| 57 | `System.out.printf("  decalage=%9d  longueur=%8d  hotes=%s%n",` | … affiche son décalage dans le fichier, sa longueur… |
| 58 | `b.getOffset(), b.getLength(), String.join(",", b.getHosts()));` | … et les noms des DataNodes qui en détiennent une réplique (`getHosts()`), séparés par des virgules. |
| 59 | `}` | Fin de la boucle. |
| 60 | `System.out.printf("HDD_BLOCS fichier=%s nb_blocs=%d%n", plusDecoupe.getName(), blocs.length);` | Ligne de synthèse `HDD_BLOCS` : nom du fichier et nombre de blocs. |
| 61 | `}` | Fin du `if`. |
| 63 | `ContentSummary cs = fs.getContentSummary(racine);` | Calcule le résumé de l'arborescence (un seul appel au NameNode). |
| 64 | `System.out.println("=== Resume (getContentSummary) de " + racine);` | Titre de la troisième partie. |
| 65 | `System.out.printf("  fichiers=%d  repertoires=%d  octets=%d  espace_consomme=%d  quota_noms=%d  quota_espace=%d%n",` | Affiche : nombre de fichiers, de répertoires (y compris la racine), octets logiques, espace consommé (octets × réplication), quota de noms et quota d'espace… |
| 66 | `cs.getFileCount(), cs.getDirectoryCount(), cs.getLength(), cs.getSpaceConsumed(),` | … valeurs lues dans le `ContentSummary`… |
| 67 | `cs.getQuota(), cs.getSpaceQuota());` | … les quotas valent -1 lorsqu'ils ne sont pas définis. |
| 68 | `System.out.printf("HDD_RESUME fichiers=%d repertoires=%d octets=%d%n",` | Ligne de synthèse `HDD_RESUME`… |
| 69 | `cs.getFileCount(), cs.getDirectoryCount(), cs.getLength());` | … avec les trois premières valeurs. |
| 71 | `if (args.length > 1) {` | Si un motif glob a été fourni en second argument… |
| 72 | `System.out.println("=== Motif (globStatus) " + args[1]);` | … affiche le titre de la quatrième partie. |
| 73 | `FileStatus[] trouves = fs.globStatus(new Path(args[1]));` | Recherche les chemins correspondant au motif. |
| 74 | `int n = trouves == null ? 0 : trouves.length;` | `globStatus` peut renvoyer `null` (chemin sans caractère générique et inexistant) : on compte alors 0. |
| 75 | `if (trouves != null) {` | Si le résultat n'est pas `null`… |
| 76 | `for (FileStatus f : trouves) {` | … pour chaque chemin trouvé… |
| 77 | `System.out.printf("  %-45s %10d o%n", f.getPath().toUri().getPath(), f.getLen());` | … affiche le chemin et la taille. |
| 78 | `}` | Fin de la boucle. |
| 79 | `}` | Fin du `if`. |
| 80 | `System.out.printf("HDD_GLOB motif=%s trouves=%d%n", args[1], n);` | Ligne de synthèse `HDD_GLOB` : motif et nombre de chemins trouvés. |
| 81 | `}` | Fin du `if`. |
| 82 | `}` | Fin du `try` : le `FileSystem` est fermé. |
| 83 | `}` | Fin de `main`. |
| 84 | `}` | Fin de la classe. |

## À retenir

- `listFiles(rep, true)` est récursif et paresseux ; `listStatus(rep)` ne liste qu'un niveau.
- Les métadonnées viennent du **NameNode** ; les données restent sur les DataNodes.
- `getSpaceConsumed()` tient compte de la réplication, `getLength()` non.
- `globStatus` peut renvoyer `null` : toujours tester.
