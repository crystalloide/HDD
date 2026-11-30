# -*- coding: utf-8 -*-
from zep import md, code, source, heredoc

NAME = "TP6 - Optionnel - API HDFS Java"
SRC = "tp/tp6-hdfs-api/src/main/java/fr/orsys/hdd/tp6/"
W = "/tmp/hdd/tp6"
J = W + "/src/fr/orsys/hdd/tp6/"
Z = "/data/tp6"


def remplacer(texte, avant, apres):
    assert avant in texte, avant[:70]
    return texte.replace(avant, apres)


def java(fichier, enonce=None, titre=None):
    corr = source(SRC + fichier)
    return code("sh", heredoc(J + fichier, corr), title=titre or fichier,
                enonce=heredoc(J + fichier, enonce) if enonce else None)


DEPOT = source(SRC + "DepotHdfs.java")
DEPOT_ENONCE = remplacer(DEPOT, """      for (File f : csv) {
        fs.copyFromLocalFile(false, true, new Path(f.getAbsolutePath()), new Path(brut, f.getName()));
      }""", """      for (File f : csv) {
        // TODO 1 : copier le fichier local f dans le répertoire HDFS « brut » (même nom)
        //          fs.copyFromLocalFile(supprimerSource, écraser, source, destination)
      }""")
DEPOT_ENONCE = remplacer(DEPOT_ENONCE, """      try (FSDataOutputStream out = fs.create(gros, true, 4096, replication, BLOC_1_MO)) {""",
                         """      // TODO 2 : ouvrir le fichier « gros » en écriture avec une taille de bloc de 1 Mo
      //          fs.create(chemin, écraser, tailleTampon, réplication, tailleBloc)
      try (FSDataOutputStream out = null) {""")

INSPECT = source(SRC + "InspecteurHdfs.java")
INSPECT_ENONCE = remplacer(INSPECT, """        BlockLocation[] blocs = fs.getFileBlockLocations(st, 0, st.getLen());""",
                           """        // TODO 1 : obtenir les emplacements des blocs du fichier, du début à la fin
        BlockLocation[] blocs = new BlockLocation[0];""")
INSPECT_ENONCE = remplacer(INSPECT_ENONCE, """      ContentSummary cs = fs.getContentSummary(racine);""",
                           """      // TODO 2 : obtenir le résumé (nombre de fichiers, volume, quotas) de l'arborescence
      ContentSummary cs = null;""")
INSPECT_ENONCE = remplacer(INSPECT_ENONCE, """        FileStatus[] trouves = fs.globStatus(new Path(args[1]));""",
                           """        // TODO 3 : lister les fichiers qui correspondent au motif args[1]
        FileStatus[] trouves = null;""")

DROITS = source(SRC + "DroitsHdfs.java")
DROITS_ENONCE = remplacer(DROITS, """      fs.modifyAclEntries(protege, List.of(
          acl(AclEntryScope.ACCESS, AclEntryType.GROUP, "marketing", FsAction.READ_EXECUTE),
          acl(AclEntryScope.DEFAULT, AclEntryType.GROUP, "marketing", FsAction.READ_EXECUTE)));""",
                          """      // TODO 1 : sur le répertoire, ajouter deux entrées d'ACL pour le groupe marketing (r-x) :
      //          une en portée ACCESS, une en portée DEFAULT (héritée par les créations)
      //          fs.modifyAclEntries(chemin, List.of(acl(...), acl(...)))""")
DROITS_ENONCE = remplacer(DROITS_ENONCE, """        resultat = ugi.doAs((PrivilegedExceptionAction<String>) () -> {""",
                          """        // TODO 2 : exécuter le bloc suivant SOUS L'IDENTITÉ de « ugi »
        //          resultat = ugi.doAs((PrivilegedExceptionAction<String>) () -> { ... });
        resultat = ((PrivilegedExceptionAction<String>) () -> {""")
DROITS_ENONCE = remplacer(DROITS_ENONCE, """            return "OK (" + n + " fichier, 1re ligne : " + r.readLine() + ")";
          }
        });""", """            return "OK (" + n + " fichier, 1re ligne : " + r.readLine() + ")";
          }
        }).run();""")

COMPILE = f"""cd {W}
rm -rf classes && mkdir -p classes
/opt/jdk17/bin/javac --release 17 -encoding UTF-8 -cp "$(hadoop classpath)" -d classes $(find src -name '*.java') \\
  && /opt/jdk17/bin/jar cf tp6.jar -C classes . && echo "OK : $(ls -l tp6.jar)" """

RUN = f"hadoop jar {W}/tp6.jar"
FILTRE = "2>&1 | grep -vE 'WARN|SLF4J|^\\s*$'"

P = [
md(f"""
## TP6 (optionnel) — Développer avec l'API HDFS Java

**Objectif** : écrire, lire et administrer des fichiers HDFS **par programme**, avec la classe `FileSystem` : c'est l'API qu'utilisent MapReduce, Hive, Spark… et vos propres applications.

Programme HDD : *L'API HDFS Java*. Support : chapitre 2 (API HDFS Java, métadonnées et blocs, copier / lister / supprimer). Durée indicative : 45 min, en autonomie.

| Étape | Contenu |
|---|---|
| 1. Écrire | `DepotHdfs` : `copyFromLocalFile`, `create` avec une taille de bloc choisie, `FSDataOutputStream`, relecture par `FSDataInputStream` |
| 2. Inspecter | `InspecteurHdfs` : `listFiles` (parcours récursif), `getFileBlockLocations`, `getContentSummary`, `globStatus` |
| 3. Protéger | `DroitsHdfs` : `setOwner`, `setPermission`, `modifyAclEntries`, puis accès « en tant que » (`UserGroupInformation.doAs`) |

**Critères de réussite** : 3 fichiers déposés et un manifeste relisible ; le fichier concaténé occupe **3 blocs** de 1 Mo ; `bob` (marketing) lit la zone protégée grâce à l'ACL, `eve` est refusée.

Prérequis : profil `zeppelin` (ou `full`). Zone de travail : `{Z}`. Le code est compilé avec `javac` dans le conteneur Zeppelin (le `pom.xml` est fourni dans `tp/tp6-hdfs-api` pour un IDE).
""", title="Présentation du TP"),

code("sh", f"""
hdfs dfs -rm -r -f -skipTrash {Z} > /dev/null 2>&1
HADOOP_USER_NAME=hadoop hdfs dfs -rm -r -f -skipTrash {Z} > /dev/null 2>&1
hdfs dfs -mkdir -p {Z} && hdfs dfs -ls -d {Z}
ls -l /opt/data/hdd/clients/
""", title="0.1 Repartir d'une zone vide"),

md("""
### Étape 1 — Écrire dans HDFS

`FileSystem.get` (ou `path.getFileSystem(conf)`) choisit l'implémentation d'après l'URI : `hdfs://` → `DistributedFileSystem`, `file://` → système local, `s3a://`… Le même code fonctionne partout.

`fs.create(chemin, écraser, tampon, réplication, tailleBloc)` fixe la **taille de bloc par fichier** : on prend ici 1 Mo (le minimum accepté par le NameNode) pour obtenir plusieurs blocs avec un petit fichier.
""", title="Étape 1"),

java("DepotHdfs.java", DEPOT_ENONCE, "1.1 DepotHdfs.java"),
java("InspecteurHdfs.java", INSPECT_ENONCE, "1.2 InspecteurHdfs.java (utilisé à l'étape 2)"),
java("DroitsHdfs.java", DROITS_ENONCE, "1.3 DroitsHdfs.java (utilisé à l'étape 3)"),
code("sh", COMPILE, title="1.4 Compiler (classpath : hadoop classpath)"),

code("sh", f"""
{RUN} fr.orsys.hdd.tp6.DepotHdfs /opt/data/hdd/clients {Z} {FILTRE} | tee {W}/depot.txt
echo "--- vu par le shell"
hdfs dfs -ls -R {Z}
""", title="1.5 Exécuter le dépôt"),

code("sh", f"""
# le NameNode connaît les blocs et leurs DataNodes (fsck : superutilisateur)
HADOOP_USER_NAME=hadoop hdfs fsck {Z}/gros/clients_concat.csv -files -blocks -locations | grep -E 'clients_concat|blk_|Total blocks'
""", title="1.6 Les blocs vus par fsck"),

md("""
### Étape 2 — Inspecter : métadonnées, blocs, résumé, motifs

* `listFiles(racine, true)` renvoie un **itérateur paresseux** de `LocatedFileStatus` : adapté aux très grandes arborescences, et chaque entrée porte déjà ses blocs ;
* `getFileBlockLocations` : décalage, longueur et hôtes de chaque bloc — c'est ce qu'utilisent `InputFormat` et YARN pour la **localité** ;
* `getContentSummary` : l'équivalent de `hdfs dfs -count -q` ;
* `globStatus` : motifs `*`, `?`, `[abc]`, `{a,b}` comme dans le shell.
""", title="Étape 2"),

code("sh", f"""
{RUN} fr.orsys.hdd.tp6.InspecteurHdfs {Z} '{Z}/brut/{{crm,web}}_*.csv' {FILTRE} | tee {W}/inspecteur.txt
echo "--- comparaison avec le shell"
hdfs dfs -count -q -h {Z}
hdfs dfs -ls '{Z}/brut/{{crm,web}}_*.csv'
""", title="2.1 Exécuter l'inspecteur"),

md("""
### Étape 3 — Droits, ACL et identité

`DroitsHdfs` crée `protege/` (750, `crm_admin:crm`), y écrit `rapport.csv` (640), ajoute une **ACL** pour le groupe `marketing`, puis tente de lire en tant que `crm_admin`, `bob` (groupe `marketing`) et `eve` (groupe `stagiaires`).

`setOwner` est réservé au superutilisateur : on lance donc le programme sous l'identité `hadoop`. En authentification *simple*, `UserGroupInformation.createRemoteUser("bob").doAs(...)` suffit à parler au NameNode « en tant que bob » : avec Kerberos, il faudrait être un utilisateur *proxy* autorisé (comme Hue).
""", title="Étape 3"),

code("sh", f"""
HADOOP_USER_NAME=hadoop {RUN} fr.orsys.hdd.tp6.DroitsHdfs {Z} {FILTRE} | tee {W}/droits.txt
echo "--- vu par le shell"
hdfs dfs -getfacl {Z}/protege
for u in bob eve; do printf "%-4s : " $u; HADOOP_USER_NAME=$u hdfs dfs -cat {Z}/protege/rapport.csv 2>&1 | head -1; done
""", title="3.1 Exécuter (en tant que hadoop)"),

md("""
**Questions**

1. Pourquoi `listFiles` est-il préférable à `listStatus` récursif « à la main » sur des millions de fichiers ?
2. Le fichier concaténé fait environ 2,3 Mo : combien de blocs, et que vaut le dernier ?
3. Quelle est la différence entre `getLen()` et `getSpaceConsumed()` dans un cluster en réplication 3 ?
4. Pourquoi faut-il `FileSystem.newInstance` (et non `FileSystem.get`) dans le `doAs` ?
5. Que changerait Kerberos pour `DroitsHdfs` ?
""", title="Questions"),

md("""
**Réponses**

1. `listFiles` interroge le NameNode par pages et renvoie un itérateur : la mémoire du client ne dépend pas de la taille de l'arborescence, et les emplacements de blocs arrivent avec chaque fichier (pas d'appel supplémentaire).
2. 3 blocs : deux de 1 Mo et un dernier de ~0,3 Mo. Un bloc HDFS n'occupe que sa taille réelle sur disque.
3. `getLen()` est la taille logique ; l'espace consommé la multiplie par le facteur de réplication (ici 1, un seul DataNode). Les quotas d'espace comptent l'espace consommé.
4. `FileSystem.get` met les instances en cache par (schéma, autorité, **utilisateur**) : un `newInstance` garantit une instance propre à l'identité du `doAs`, que l'on ferme ensuite.
5. Il faudrait un ticket Kerberos (keytab) pour `hadoop`, et `bob`/`eve` ne pourraient être « empruntés » que si `hadoop.proxyuser.<compte>.users/groups` l'autorise : on ne peut plus se déclarer qui l'on veut.
""", title="Réponses", only="corrige"),

md("""
### Contrôle des critères de réussite
""", title="Contrôle"),

code("sh", f"""
ok () {{ printf "  [ OK ] %s\\n" "$1"; }}; ko () {{ printf "  [ KO ] %s\\n" "$1"; }}
n=$(hdfs dfs -ls {Z}/brut 2>/dev/null | grep -c '\\.csv$')
[ "$n" = 3 ] && ok "3 fichiers copiés dans {Z}/brut" || ko "fichiers copiés : $n (étape 1)"
hdfs dfs -cat {Z}/MANIFESTE.txt 2>/dev/null | grep -q 'crm_2026-11.csv;1225877;' && ok "manifeste écrit et relisible" || ko "manifeste (étape 1)"
b=$(grep -o 'nb_blocs=[0-9]*' {W}/inspecteur.txt 2>/dev/null | cut -d= -f2)
[ "$b" = 3 ] && ok "fichier concaténé : 3 blocs de 1 Mo" || ko "nombre de blocs : '$b' (3 attendus, étapes 1 et 2)"
grep -q 'trouves=2' {W}/inspecteur.txt 2>/dev/null && ok "globStatus : 2 fichiers pour le motif {{crm,web}}_*" || ko "globStatus (étape 2)"
grep -q 'HDD_ACCES crm_admin=OK bob=OK eve=REFUSE' {W}/droits.txt 2>/dev/null && ok "crm_admin et bob lisent, eve est refusée" || ko "droits et ACL (étape 3) : $(grep HDD_ACCES {W}/droits.txt 2>/dev/null)"
""", title="Contrôle automatique"),
]
