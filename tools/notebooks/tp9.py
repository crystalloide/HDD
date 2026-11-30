# -*- coding: utf-8 -*-
from zep import md, code, source, heredoc

NAME = "TP9 - Optionnel - Formats compression ACID et Iceberg"
D = "tp/tp9-formats-acid-iceberg/"
SRC = D + "src/main/java/fr/orsys/hdd/tp9/"
W = "/tmp/hdd/tp9"
J = W + "/src/fr/orsys/hdd/tp9/"
Z = "/data/tp9"
URL = "jdbc:hive2://hiveserver2:10000/default"
JDBC = f'/opt/jdk17/bin/java -cp "/opt/zeppelin/interpreter/jdbc/hive-jdbc-4.1.0-standalone.jar:{W}/tp9.jar"'

FORMATS = source(D + "formats.hql")
ACID = source(D + "acid.hql")
ICE = source(D + "iceberg.hql")


def bloc(texte, n):
    """Bloc « -- [n] » d'un script HiveQL, sans le marqueur."""
    debut = texte.index(f"-- [{n}]")
    fin = texte.find(f"-- [{n + 1}]", debut)
    b = texte[debut:fin if fin > 0 else len(texte)]
    return b.split("\n", 1)[1].strip()


def titre(texte, n):
    debut = texte.index(f"-- [{n}]")
    return texte[debut + len(f"-- [{n}]"):texte.index("\n", debut)].strip()


def remplacer(t, avant, apres):
    assert avant in t, avant[:60]
    return t.replace(avant, apres)


def java(fichier, titre_p):
    return code("sh", heredoc(J + fichier, source(SRC + fichier)), title=titre_p)


P = [
md(f"""
## TP9 (optionnel) — Formats analytiques, compression, tables ACID et Apache Iceberg (Hive 4)

**Objectif** : mesurer ce que coûtent et rapportent les formats de stockage, puis modifier des données « ligne à ligne » sur des fichiers immuables : tables **ACID** de Hive, puis table **Iceberg** avec historique et voyage dans le temps — utile au droit à l'effacement (RGPD).

Programme HDD : formats de fichiers, requêtage avec Hive, RGPD. Support : chapitre 1 (formats, compression, RGPD), chapitre 6 (Hive ACID, Iceberg). Durée indicative : 1 h 15, en autonomie.

| Partie | Contenu |
|---|---|
| A. Formats | ≈ 720 000 lignes en texte, texte gzip, ORC Zstandard, Parquet Snappy : volumes et durées |
| B. ACID | `UPDATE`, `DELETE`, `MERGE` sur une table ORC transactionnelle ; deltas et compaction |
| C. Iceberg | instantanés, suppression, voyage dans le temps (`FOR SYSTEM_VERSION AS OF`) |

**Critères de réussite** : les quatre tables ont le même contenu ; ORC et Parquet occupent plusieurs fois moins que le texte ; les modifications ACID sont visibles et une compaction majeure a réécrit la table dans un `base_…` ; la table Iceberg a 3 instantanés et le client supprimé reste visible dans le premier.

Prérequis : socle (HDFS, YARN, Hive) + profil `zeppelin` ; profil `impala` facultatif (C.4). Base Hive : `tp9`. Zone HDFS : `{Z}`.
""", title="Présentation du TP"),

code("sh", f"""
hdfs dfs -rm -r -f -skipTrash {Z} > /dev/null 2>&1
hdfs dfs -mkdir -p {Z}/brut && hdfs dfs -put -f /opt/data/hdd/clients/*.csv {Z}/brut/
hdfs dfs -ls {Z}/brut
mkdir -p {W}
""", title="A.0 Déposer les fichiers bruts"),

code("hive", "DROP DATABASE IF EXISTS tp9 CASCADE", title="A.0 bis Repartir d'une base vide (si le TP a déjà été fait)"),

md("""
### Partie A — Le même contenu dans quatre formats

On construit d'abord une table brute (tout en `STRING`, schéma à la lecture) et une vue typée qui garde les lignes valides, puis un jeu de mesure de ≈ 720 000 lignes (chaque client répété 20 fois) écrit en texte, en texte gzip, en ORC (Zstandard) et en Parquet (Snappy).
""", title="Partie A"),

code("hive", bloc(FORMATS, 1), title="A.1 " + titre(FORMATS, 1)),
code("hive", bloc(FORMATS, 2), title="A.2 " + titre(FORMATS, 2)),
code("hive", bloc(FORMATS, 3), title="A.3 " + titre(FORMATS, 3),
     enonce=remplacer(bloc(FORMATS, 3), "SET hive.exec.compress.output=true;",
                      "-- TODO : activer la compression des sorties (hive.exec.compress.output)")),
code("hive", bloc(FORMATS, 4), title="A.4 " + titre(FORMATS, 4),
     enonce=remplacer(bloc(FORMATS, 4), "TBLPROPERTIES ('orc.compress' = 'ZSTD');",
                      "TBLPROPERTIES ('orc.compress' = 'TODO');   -- TODO : codec Zstandard")),
code("hive", bloc(FORMATS, 5), title="A.5 " + titre(FORMATS, 5),
     enonce=remplacer(bloc(FORMATS, 5), "STORED AS PARQUET\n", "STORED AS TODO        -- TODO : format colonne Parquet\n")),
code("hive", bloc(FORMATS, 6), title="A.6 " + titre(FORMATS, 6)),

code("sh", f"""
echo "format            octets      fichiers"
for d in csv csv_gz orc_zstd parquet_snappy; do
  hdfs dfs -count {Z}/formats/$d | awk -v d=$d '{{printf "%-14s %12d %8d\\n", d, $3, $2}}'
done | tee {W}/tailles.txt
hdfs dfs -ls {Z}/formats/csv_gz | tail -2
""", title="A.7 Volumes sur HDFS"),

java("SqlHive.java", "A.8 SqlHive.java (client JDBC générique, fourni)"),
java("MesureFormats.java", "A.9 MesureFormats.java (fourni)"),
java("VoyageIceberg.java", "A.10 VoyageIceberg.java (utilisé en partie C, fourni)"),
code("sh", f"""
cd {W} && rm -rf classes && mkdir -p classes
/opt/jdk17/bin/javac --release 17 -encoding UTF-8 -d classes $(find src -name '*.java') \\
  && /opt/jdk17/bin/jar cf tp9.jar -C classes . && echo "OK : $(ls -l tp9.jar)"
""", title="A.11 Compiler (JDBC : aucune dépendance de compilation)"),

code("sh", f"""
{JDBC} fr.orsys.hdd.tp9.MesureFormats {URL} hive 2>/dev/null | tee {W}/mesures.txt
""", title="A.12 Mesurer deux requêtes sur les quatre formats"),

md("""
**À interpréter** : ORC et Parquet stockent par colonne (valeurs semblables côte à côte, encodage par dictionnaire, statistiques par bloc) : ils occupent plusieurs fois moins que le texte, et une requête qui ne lit que 2 colonnes sur 8 n'ouvre que ces colonnes. Le gzip réduit le texte mais un fichier `.gz` n'est **pas découpable** : une seule tâche par fichier, quelle que soit sa taille. Sur un aussi petit volume, les durées restent dominées par le lancement des tâches Tez : l'écart grandit avec les données.

### Partie B — Tables transactionnelles (ACID)

Les fichiers HDFS sont immuables. Une table ACID écrit chaque modification dans un nouveau répertoire `delta_…` (ou `delete_delta_…`) ; la lecture fusionne la base et les deltas ; la **compaction** réécrit le tout dans un nouveau `base_…`. Prérequis serveur (déjà réglés dans le lab) : `hive.support.concurrency=true`, `hive.txn.manager=…DbTxnManager`, `hive.compactor.worker.threads ≥ 1` ; format **ORC** obligatoire. En Hive 4, l'**Initiator** (dans le Metastore) programme les compactions et le **worker** (dans HiveServer2) les exécute.
""", title="Partie B"),

code("hive", bloc(ACID, 1), title="B.1 " + titre(ACID, 1),
     enonce=remplacer(bloc(ACID, 1), "TBLPROPERTIES ('transactional' = 'true');",
                      "TBLPROPERTIES ('TODO' = 'true');   -- TODO : propriété qui rend la table transactionnelle")),
code("sh", f"""
LOC=$({JDBC} fr.orsys.hdd.tp9.SqlHive {URL} hive "DESCRIBE FORMATTED tp9.clients_acid" 2>/dev/null | awk -F'\\t' '/^Location:/ {{print $2}}')
echo "$LOC" > {W}/emplacement_acid.txt; echo "emplacement : $LOC"
hdfs dfs -ls "$LOC"
""", title="B.2 Les fichiers avant modification"),
code("hive", bloc(ACID, 2), title="B.3 " + titre(ACID, 2),
     enonce="""-- TODO : supprimer le client C000043 (droit à l'effacement)
-- TODO : passer la ville du client C000001 à 'NANTES'"""),
code("hive", bloc(ACID, 3), title="B.4 " + titre(ACID, 3)),
code("hive", bloc(ACID, 4), title="B.5 " + titre(ACID, 4),
     enonce="""-- TODO : MERGE INTO tp9.clients_acid AS c USING tp9.maj_clients AS m ON c.id = m.id
--   op = 'D'  -> supprimer la ligne ; autre op sur un client existant -> mettre à jour nom, ville, segment, ca ;
--   op = 'I' sur un client absent -> l'insérer"""),
code("hive", bloc(ACID, 5), title="B.6 " + titre(ACID, 5)),
code("sh", f"""
hdfs dfs -ls "$(cat {W}/emplacement_acid.txt)"
""", title="B.7 Les fichiers après modification : base + deltas"),
md("""
**Compaction dans le lab.** En production, on la demande par `ALTER TABLE tp9.clients_acid COMPACT 'major'`. Dans le lab, cette commande échoue avec *Version information not found in metastore* : HiveServer2 inscrit la demande **directement dans la base du Metastore** (il lui faut la connexion JDBC à cette base, comme dans un cluster de production), or celle du lab est une base Derby embarquée, accessible seulement depuis le conteneur `metastore`.

On passe donc par la voie automatique : l'**Initiator** du Metastore examine toutes les 30 s les tables modifiées et programme une compaction majeure quand la taille des deltas dépasse un pourcentage de la base (`hive.compactor.delta.pct.threshold`, 10 % par défaut). On abaisse ce seuil à 0 pour cette seule table, puis on fait une écriture pour qu'il la remarque.
""", title="B.8 Pourquoi pas ALTER TABLE COMPACT"),
code("hive", bloc(ACID, 6), title="B.9 " + titre(ACID, 6)),
code("sh", f"""
SQL () {{ {JDBC} fr.orsys.hdd.tp9.SqlHive {URL} hive "$@" 2>/dev/null | grep -v '^>'; }}
# suivre la compaction : initiated -> working -> ready for cleaning -> succeeded (1 à 3 min)
for i in $(seq 1 32); do
  e=$(SQL "SHOW COMPACTIONS" | awk -F'\\t' '$2=="tp9" && $3=="clients_acid" {{e=$5" "$6}} END {{print e}}')
  echo "$(date +%T)  tp9.clients_acid : ${{e:-pas encore programmée}}"
  case "$e" in *succeeded|*"ready for cleaning"|*failed|*"did not initiate"|*refused) break;; esac
  sleep 15
done
printf 'id\\tbase\\ttable\\tpartition\\ttype\\tetat\\terreur\\n'
SQL "SHOW COMPACTIONS" | awk -F'\\t' '$2=="tp9" && $3=="clients_acid"' | cut -f1-6,13
hdfs dfs -ls "$(cat {W}/emplacement_acid.txt)"
""", title="B.10 Suivre la compaction, puis les fichiers"),

md("""
**À observer** : `SHOW COMPACTIONS` montre la demande de type `MAJOR` passer par `initiated`, `working` (requête Tez lancée par le worker de HiveServer2), `ready for cleaning` puis `succeeded`. Un nouveau répertoire `base_…` contient toute la table ; les anciens deltas disparaissent quand le **Cleaner** du Metastore est passé (relancer `hdfs dfs -ls` si besoin). Rien n'apparaît après 2 minutes : la configuration du lab n'a pas été rechargée (voir le guide formateur).

### Partie C — Apache Iceberg : historique et voyage dans le temps

Une table Iceberg décrit son contenu par des fichiers de métadonnées : chaque écriture produit un **instantané** (*snapshot*). On peut lire la table « telle qu'elle était » : utile pour auditer… et rappel important pour le RGPD : une ligne supprimée reste dans les anciens instantanés tant qu'on ne les **expire** pas.
""", title="Partie C"),

code("hive", bloc(ICE, 1), title="C.1 " + titre(ICE, 1),
     enonce=remplacer(bloc(ICE, 1), "STORED BY ICEBERG\n", "STORED BY TODO       -- TODO : gestionnaire de stockage Iceberg\n")),
code("hive", bloc(ICE, 2), title="C.2 " + titre(ICE, 2)),
code("hive", bloc(ICE, 3), title="C.3 " + titre(ICE, 3)),
code("hive", bloc(ICE, 4), title="C.3 bis Voyage dans le temps à la main (copier l'identifiant du 1er instantané)",
     only="enonce"),
code("sh", f"""
{JDBC} fr.orsys.hdd.tp9.VoyageIceberg {URL} hive tp9.clients_ice C000044 2>/dev/null | tee {W}/iceberg.txt
""", title="C.4 Compter les lignes à chaque instantané"),
code("impala", """
INVALIDATE METADATA tp9.clients_ice;
SELECT segment, COUNT(*) AS clients FROM tp9.clients_ice GROUP BY segment ORDER BY segment;
""", title="C.5 (facultatif, profil impala) La même table lue par Impala"),

md("""
**Pour aller plus loin — Iceberg partagé avec Spark** : la même table se lit depuis Spark 4 avec le catalogue Hive, à condition d'ajouter le module `iceberg-spark-runtime-4.0_2.13` (absent de l'image Spark du lab) :

```
spark-submit --packages org.apache.iceberg:iceberg-spark-runtime-4.0_2.13:1.10.0 \\
  --conf spark.sql.catalog.lac=org.apache.iceberg.spark.SparkCatalog \\
  --conf spark.sql.catalog.lac.type=hive --conf spark.sql.catalog.lac.uri=thrift://metastore:9083 ...
  # puis : SELECT * FROM lac.tp9.clients_ice VERSION AS OF <snapshot_id>
```
""", title="Pour aller plus loin"),

md("""
**Questions**

1. Pourquoi un fichier `.gz` de 10 Go est-il un mauvais fichier d'entrée pour MapReduce ou Tez ? Quelles compressions sont découpables ?
2. Que contient un répertoire `delete_delta_…` ? Pourquoi la lecture d'une table très modifiée ralentit-elle avant compaction ?
3. Après le `DELETE` d'un client dans la table ACID, ses données ont-elles physiquement disparu ? Et dans la table Iceberg ?
4. Quand choisir Iceberg plutôt qu'une table ACID native de Hive ?
""", title="Questions"),

md("""
**Réponses**

1. Gzip n'est pas découpable : une seule tâche lit tout le fichier, sans parallélisme ni localité. Découpables : bzip2 (lent), et surtout les formats conteneurs (ORC, Parquet, Avro, SequenceFile) qui compressent **par bloc** avec Snappy, Zstandard ou LZ4.
2. Les identifiants (transaction d'écriture, fichier, ligne) des lignes supprimées. Chaque lecture fusionne la base avec tous les deltas : plus il y a de deltas, plus il y a de fichiers à ouvrir et de fusions à faire, d'où la compaction mineure (deltas entre eux) puis majeure (base + deltas).
3. Non, pas tant que la compaction majeure et le nettoyage ne sont pas passés. Dans Iceberg, la ligne reste dans les fichiers des instantanés antérieurs : il faut expirer les instantanés (`ALTER TABLE … EXECUTE expire_snapshots(...)`) puis supprimer les fichiers orphelins.
4. Iceberg : format ouvert partagé par plusieurs moteurs (Hive, Spark, Impala, Trino, Flink), évolution de schéma et de partitionnement, voyage dans le temps, Parquet possible. L'ACID natif reste lié à Hive et à ORC.
""", title="Réponses", only="corrige"),

md("""
### Contrôle des critères de réussite
""", title="Contrôle"),

code("sh", f"""
ok () {{ printf "  [ OK ] %s\\n" "$1"; }}; ko () {{ printf "  [ KO ] %s\\n" "$1"; }}
SQL () {{ {JDBC} fr.orsys.hdd.tp9.SqlHive {URL} hive "$@" 2>/dev/null | grep -v '^>'; }}
n=$(SQL "SELECT COUNT(*) FROM tp9.ventes_csv"); echo "  lignes du jeu de mesure : $n"
[ "${{n:-0}}" -gt 700000 ] && ok "jeu de mesure construit (≈ 720 000 lignes)" || ko "jeu de mesure (A.2)"
grep -q 'resultats_identiques=true' {W}/mesures.txt 2>/dev/null && ok "quatre formats, mêmes résultats" || ko "mesures (A.12)"
t=$(awk '$1=="csv"{{print $2}}' {W}/tailles.txt 2>/dev/null); o=$(awk '$1=="orc_zstd"{{print $2}}' {W}/tailles.txt 2>/dev/null)
p=$(awk '$1=="parquet_snappy"{{print $2}}' {W}/tailles.txt 2>/dev/null)
[ -n "$o" ] && [ -n "$p" ] && [ "$((o * 3))" -lt "$t" ] && [ "$((p * 2))" -lt "$t" ] && ok "ORC et Parquet nettement plus compacts que le texte" || ko "volumes (A.7)"
hdfs dfs -ls {Z}/formats/csv_gz 2>/dev/null | grep -q '\\.gz$' && ok "fichiers .gz produits" || ko "compression gzip (A.3)"
a=$(SQL "SELECT id, ville FROM tp9.clients_acid WHERE id IN ('C000001','C000002','C000003','C000043','C999001') ORDER BY id" | tr '\\t' ':' | paste -sd'|')
echo "  état ACID : $a"
[ "$a" = "C000001:NANTES|C000002:LILLE|C999001:DIJON" ] && ok "UPDATE, DELETE et MERGE appliqués" || ko "modifications ACID (B.3 à B.5)"
e=$(SQL "SHOW COMPACTIONS" | awk -F'\\t' '$2=="tp9" && $3=="clients_acid" {{e=$6}} END {{print e}}')
case "$e" in
  succeeded|"ready for cleaning") ok "compaction majeure de clients_acid : $e" ;;
  initiated|working) ko "compaction de clients_acid encore en cours ($e) : relancer le contrôle" ;;
  *) ko "compaction de clients_acid (B.9 et B.10) : ${{e:-aucune}}" ;;
esac
grep -q 'HDD_ICEBERG instantanes=3' {W}/iceberg.txt 2>/dev/null && ok "Iceberg : 3 instantanés" || ko "instantanés Iceberg (C.1 et C.2)"
head -1 {W}/iceberg.txt 2>/dev/null | grep -q 'C000044_present=oui' && grep 'etat_courant' {W}/iceberg.txt >/dev/null \\
  && ok "voyage dans le temps : C000044 visible dans le 1er instantané" || ko "voyage dans le temps (C.4)"
""", title="Contrôle automatique"),
]
