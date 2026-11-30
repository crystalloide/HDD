# `DepotHdfs.java` — explication ligne à ligne

**Fichier source** : `tp/tp6-hdfs-api/src/main/java/fr/orsys/hdd/tp6/DepotHdfs.java`  
**En bref** : TP6 étape 1 — écrire dans HDFS avec l'API `FileSystem` : copie de fichiers, création d'un fichier découpé en blocs de 1 Mio, écriture puis relecture d'un manifeste.

## Rôle du programme

Le programme montre les principales opérations d'écriture de l'API Java HDFS :
1. copie des fichiers `.csv` d'un répertoire local vers `<HDFS>/brut` (`copyFromLocalFile`) ;
2. écriture de leur concaténation dans `<HDFS>/gros/clients_concat.csv` avec une **taille de bloc de 1 Mio** choisie à la création : le fichier, de quelques Mio, occupe donc plusieurs blocs (la taille par défaut est 128 Mio) ;
3. écriture d'un manifeste `nom;taille;somme de contrôle` avec un `FSDataOutputStream` ;
4. relecture du manifeste avec un `FSDataInputStream`.

Lancement : `hadoop jar tp6.jar fr.orsys.hdd.tp6.DepotHdfs <répertoire local> <répertoire HDFS>`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp6;` | Déclare le paquetage `fr.orsys.hdd.tp6`. |
| 3 | `import java.io.BufferedReader;` | Importe `BufferedReader` (lecture ligne par ligne). |
| 4 | `import java.io.File;` | Importe `java.io.File`, un fichier ou répertoire du système **local**. |
| 5 | `import java.io.FileInputStream;` | Importe `FileInputStream`, flux de lecture d'un fichier local. |
| 6 | `import java.io.InputStream;` | Importe `InputStream`, type générique de flux d'entrée. |
| 7 | `import java.io.InputStreamReader;` | Importe `InputStreamReader`, qui transforme un flux d'octets en flux de caractères selon un encodage. |
| 8 | `import java.nio.charset.StandardCharsets;` | Importe `StandardCharsets` (UTF-8). |
| 9 | `import java.util.Arrays;` | Importe `Arrays` (tri du tableau de fichiers). |
| 11 | `import org.apache.hadoop.conf.Configuration;` | Importe `Configuration`, la configuration Hadoop. |
| 12 | `import org.apache.hadoop.fs.FSDataInputStream;` | Importe `FSDataInputStream`, flux de lecture HDFS (permet aussi de se positionner dans le fichier). |
| 13 | `import org.apache.hadoop.fs.FSDataOutputStream;` | Importe `FSDataOutputStream`, flux d'écriture HDFS. |
| 14 | `import org.apache.hadoop.fs.FileChecksum;` | Importe `FileChecksum`, somme de contrôle d'un fichier calculée par le système de fichiers. |
| 15 | `import org.apache.hadoop.fs.FileStatus;` | Importe `FileStatus`, les métadonnées d'un fichier (taille, droits, taille de bloc…). |
| 16 | `import org.apache.hadoop.fs.FileSystem;` | Importe `FileSystem`, l'abstraction de système de fichiers de Hadoop (HDFS, local, S3…). |
| 17 | `import org.apache.hadoop.fs.Path;` | Importe `Path`, un chemin Hadoop. |
| 18 | `import org.apache.hadoop.io.IOUtils;` | Importe `IOUtils` (Hadoop), utilitaire de copie de flux. |
| 19 | `import org.apache.hadoop.util.StringUtils;` | Importe `StringUtils` (Hadoop), utilitaire de conversion octets → hexadécimal. |
| 21–31 | `/**`<br>`* TP6, étape 1 — écrire dans HDFS avec l'API FileSystem.`<br>`*`<br>`*   hadoop jar tp6.jar fr.orsys.hdd.tp6.DepotHdfs <répertoire local> <répertoire HDFS>`<br>`*`<br>`*  1. copie les fichiers .csv du répertoire local dans <HDFS>/brut (copyFromLocalFile) ;`<br>`*  2. écrit leur concaténation dans <HDFS>/gros/clients_concat.csv avec des blocs de 1 Mo`<br>`*     (fs.create avec taille de bloc explicite) : le fichier est découpé en plusieurs blocs ;`<br>`*  3. écrit un manifeste (nom;taille;somme de contrôle) avec un FSDataOutputStream ;`<br>`*  4. relit le manifeste avec un FSDataInputStream.`<br>`*/` | Javadoc : étape 1 du TP6, ligne de lancement et les quatre opérations réalisées (copie, fichier en blocs de 1 Mo, manifeste, relecture). |
| 32 | `public class DepotHdfs {` | Déclare la classe `DepotHdfs`. |
| 34 | `static final long BLOC_1_MO = 1024L * 1024L;     // minimum accepté par le NameNode (dfs.namenode.fs-limits.min-block-size)` | Constante : 1 Mio = 1024 × 1024 octets (`1024L` force un calcul en `long`). Le commentaire rappelle que c'est la taille de bloc minimale acceptée par le NameNode (`dfs.namenode.fs-limits.min-block-size`). |
| 36 | `public static void main(String[] args) throws Exception {` | Point d'entrée ; toutes les exceptions remontent. |
| 37 | `if (args.length != 2) {` | Deux arguments attendus… |
| 38 | `System.err.println("Usage : DepotHdfs <repertoire local> <repertoire HDFS>");` | … sinon affiche l'usage… |
| 39 | `System.exit(2);` | … et quitte avec le code 2. |
| 40 | `}` | Fin du `if`. |
| 41 | `File local = new File(args[0]);` | Représente le répertoire local passé en premier argument. |
| 42 | `File[] csv = local.listFiles((d, n) -> n.endsWith(".csv"));` | Liste les fichiers dont le nom se termine par `.csv`. Le filtre est une **lambda** `(d, n) -> …` (`d` = répertoire, `n` = nom), qui implémente l'interface `FilenameFilter`. |
| 43 | `if (csv == null \|\| csv.length == 0) {` | `listFiles` renvoie `null` si le chemin n'est pas un répertoire lisible ; on traite aussi le cas « aucun fichier »… |
| 44 | `System.err.println("Aucun fichier .csv dans " + local);` | … message d'erreur… |
| 45 | `System.exit(1);` | … et sortie avec le code 1. |
| 46 | `}` | Fin du `if`. |
| 47 | `Arrays.sort(csv);` | Trie les fichiers par nom, pour un ordre de concaténation reproductible. |
| 49 | `Configuration conf = new Configuration();          // lit core-site.xml et hdfs-site.xml (HADOOP_CONF_DIR)` | Crée la configuration Hadoop ; elle est lue dans le classpath (`HADOOP_CONF_DIR`) : `core-site.xml` (dont `fs.defaultFS`), puis `hdfs-site.xml` lorsque le client HDFS est chargé. |
| 50 | `Path racine = new Path(args[1]);` | Chemin HDFS racine (second argument). |
| 51 | `try (FileSystem fs = racine.getFileSystem(conf)) {` | `try`-avec-ressources : obtient le `FileSystem` qui correspond au chemin (HDFS ici, d'après son schéma ou `fs.defaultFS`) ; il sera fermé en fin de bloc. |
| 52 | `System.out.println("Systeme de fichiers : " + fs.getUri() + " (" + fs.getClass().getSimpleName() + ")");` | Affiche l'URI du système de fichiers (ex. `hdfs://namenode:8020`) et la classe d'implémentation (ex. `DistributedFileSystem`). |
| 54 | `// 1. copie depuis le système de fichiers local` | Commentaire : étape 1, copie depuis le système de fichiers local. |
| 55 | `Path brut = new Path(racine, "brut");` | Chemin `<racine>/brut` (le constructeur `Path(parent, enfant)` assemble les chemins). |
| 56 | `fs.mkdirs(brut);` | Crée le répertoire, et ses parents si besoin (comme `mkdir -p`) ; sans effet s'il existe déjà. |
| 57 | `for (File f : csv) {` | Pour chaque fichier CSV local… |
| 58 | `fs.copyFromLocalFile(false, true, new Path(f.getAbsolutePath()), new Path(brut, f.getName()));` | … le copie dans `brut` : `false` = ne pas supprimer la source, `true` = écraser la destination si elle existe. |
| 59 | `}` | Fin de la boucle. |
| 61 | `// 2. un fichier en plusieurs blocs : taille de bloc choisie à la création` | Commentaire : étape 2, un fichier en plusieurs blocs grâce à une taille de bloc choisie à la création. |
| 62 | `Path gros = new Path(racine, "gros/clients_concat.csv");` | Chemin du fichier concaténé. |
| 63 | `short replication = fs.getDefaultReplication(gros);` | Facteur de réplication par défaut pour ce chemin (`dfs.replication`). |
| 64 | `long octets = 0;` | Compteur d'octets écrits. |
| 65 | `try (FSDataOutputStream out = fs.create(gros, true, 4096, replication, BLOC_1_MO)) {` | Crée le fichier : écrasement autorisé (`true`), tampon de 4096 octets, réplication par défaut, et **taille de bloc 1 Mio**. La taille de bloc est une propriété de chaque fichier, fixée à sa création. |
| 66 | `for (File f : csv) {` | Pour chaque fichier CSV local… |
| 67 | `try (InputStream in = new FileInputStream(f)) {` | … ouvre un flux de lecture local (fermé automatiquement)… |
| 68 | `IOUtils.copyBytes(in, out, 4096, false);` | … et copie son contenu dans le flux HDFS par paquets de 4096 octets ; `false` = ne fermer aucun des deux flux (le flux HDFS doit rester ouvert pour les fichiers suivants). |
| 69 | `}` | Fin du `try` interne : le fichier local est fermé. |
| 70 | `octets += f.length();` | Ajoute la taille du fichier local au total. |
| 71 | `}` | Fin de la boucle. |
| 72 | `}` | Fin du `try` : le flux HDFS est fermé, ce qui finalise le fichier (le dernier bloc est confirmé auprès du NameNode). |
| 74 | `// 3. manifeste : une ligne par fichier copié` | Commentaire : étape 3, le manifeste. |
| 75 | `Path manifeste = new Path(racine, "MANIFESTE.txt");` | Chemin du manifeste. |
| 76 | `try (FSDataOutputStream out = fs.create(manifeste, true)) {` | Crée (ou écrase) le manifeste. |
| 77 | `for (FileStatus st : fs.listStatus(brut)) {` | Pour chaque entrée du répertoire `brut` (listage non récursif)… |
| 78 | `FileChecksum ck = fs.getFileChecksum(st.getPath());` | … demande la somme de contrôle du fichier (pour HDFS, un MD5 calculé à partir des CRC des blocs) ; elle peut être `null` si le système de fichiers n'en fournit pas. |
| 79 | `String somme = ck == null ? "-" : ck.getAlgorithmName() + ":" + StringUtils.byteToHexString(ck.getBytes()).substring(0, 16);` | Construit le texte de la somme : `-` si absente, sinon nom de l'algorithme + `:` + les 16 premiers caractères hexadécimaux. |
| 80 | `out.write((st.getPath().getName() + ";" + st.getLen() + ";" + somme + "\n").getBytes(StandardCharsets.UTF_8));` | Écrit la ligne `nom;taille;somme` terminée par `\n`, convertie en octets UTF-8 (`FSDataOutputStream` écrit des octets). |
| 81 | `}` | Fin de la boucle. |
| 82 | `}` | Fin du `try` : le manifeste est fermé. |
| 84 | `// 4. relecture` | Commentaire : étape 4, relecture. |
| 85 | `System.out.println("--- " + manifeste);` | Affiche le chemin du manifeste. |
| 86 | `try (FSDataInputStream in = fs.open(manifeste);` | Ouvre le manifeste en lecture (`fs.open` renvoie un `FSDataInputStream`)… |
| 87 | `BufferedReader r = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8))) {` | … et l'enveloppe dans un lecteur de lignes UTF-8. |
| 88 | `String ligne;` | Variable de lecture. |
| 89 | `while ((ligne = r.readLine()) != null) {` | Lit le fichier ligne par ligne jusqu'à la fin. |
| 90 | `System.out.println("  " + ligne);` | Affiche chaque ligne avec un retrait. |
| 91 | `}` | Fin de la boucle. |
| 92 | `}` | Fin du `try` : flux fermés. |
| 93 | `System.out.printf("HDD_DEPOT fichiers=%d octets=%d gros=%s taille_bloc=%d%n",` | Affiche une ligne de synthèse `HDD_DEPOT` (exploitée par le notebook)… |
| 94 | `csv.length, octets, gros, fs.getFileStatus(gros).getBlockSize());` | … nombre de fichiers, octets écrits, chemin du gros fichier, et sa taille de bloc **relue dans HDFS** (`getFileStatus(...).getBlockSize()`, 1048576 attendu). |
| 95 | `}` | Fin du `try` principal : le `FileSystem` est fermé. |
| 96 | `}` | Fin de `main`. |
| 97 | `}` | Fin de la classe. |

## À retenir

- `FileSystem` s'obtient à partir d'un `Path` et d'une `Configuration` : le même code fonctionne sur HDFS ou en local.
- La **taille de bloc** et la **réplication** se choisissent fichier par fichier, à la création (`fs.create(...)`).
- `FSDataOutputStream` / `FSDataInputStream` : flux Java classiques, à fermer (le fichier n'est finalisé qu'à la fermeture).
- `IOUtils.copyBytes(..., false)` pour copier sans fermer les flux.
