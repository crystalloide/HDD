# -*- coding: utf-8 -*-
from zep import md, code, source

NAME = "TP10 - Optionnel - HBase chargement massif et SQL"
D = "/opt/tp/tp10-hbase-bulkload"
W = "/tmp/hdd/tp10"
Z = "/data/tp10"

P = [
md(f"""
## TP10 (optionnel) — Intégrer HBase à Hadoop : chargement massif (ImportTsv, bulk load) et SQL direct

**Objectif** : charger **100 000 produits** dans HBase sans passer par l'API d'écriture (ni WAL ni MemStore) : un job MapReduce écrit directement des **HFiles** triés selon les régions, puis on les rattache à la table. C'est la méthode des chargements initiaux et des reprises d'historique.

Programme HDD : *Application de Hadoop database au sein d'un workflow*, *Utilisation des projets Hive/Pig et HCatalog*. Support : chapitre 4 (HBase dans un workflow, chargement massif, Hive et HBase, interroger HBase en SQL). Durée indicative : 45 min, en autonomie, **après le TP3**.

| Étape | Contenu |
|---|---|
| 1. Pré-découper | table `catalogue_bulk` créée avec 4 régions (`SPLITS`) |
| 2. ImportTsv | job MapReduce : CSV → HFiles (un jeu par région), sans toucher aux RegionServers |
| 3. completebulkload | rattachement instantané des HFiles aux régions |
| 4. Pour aller plus loin | table Hive « en direct » sur HBase (`HBaseStorageHandler`) |

**Critères de réussite** : 4 régions ; ImportTsv sans ligne rejetée ; 100 000 lignes lisibles après le rattachement, réparties dans les 4 régions.

Prérequis : profils `zeppelin` + `hbase` (ou `full`). Scripts : `{D}`.
""", title="Présentation du TP"),

code("sh", f"""
mkdir -p {W}
bash {D}/generer_produits.sh /opt/data/hdd/catalogue/produits.csv 100000 > {W}/produits_100k.csv
wc -l {W}/produits_100k.csv; head -3 {W}/produits_100k.csv
hdfs dfs -rm -r -f -skipTrash {Z} > /dev/null 2>&1
hdfs dfs -mkdir -p {Z}/produits && hdfs dfs -put -f {W}/produits_100k.csv {Z}/produits/
hdfs dfs -ls {Z}/produits
""", title="0.1 Fabriquer et déposer 100 000 produits"),

md("""
### Étape 1 — Pré-découper la table

Une table neuve n'a qu'**une** région : un chargement massif frapperait un seul RegionServer, puis la région serait coupée en plein travail. On fixe donc les bornes d'avance, d'après la distribution connue des clés (`P000001` à `P100000`). ImportTsv lancera **un reducer par région**.
""", title="Étape 1"),

code("sh", f"""
cat {D}/creer_table.hbase
hbase shell -n < {D}/creer_table.hbase 2>&1 | grep -vE 'SLF4J|WARN|^$' | tail -12
""", title="1.1 Créer la table pré-découpée (4 régions)"),

md(f"""
### Étape 2 — ImportTsv : du CSV aux HFiles

`ImportTsv` est un job MapReduce fourni avec HBase. Avec `importtsv.bulk.output`, il n'écrit **pas** dans la table : il lit les régions de la table, trie les cellules et produit des HFiles prêts à l'emploi, un jeu par région (`TotalOrderPartitioner`). Paramètres : séparateur, correspondance colonne par colonne (`HBASE_ROW_KEY,info:libelle,…`).

Dans le lab, le job tourne en mode **local** (dans le conteneur Zeppelin) : cela évite d'installer les jars HBase sur les NodeManager. Sur un cluster, on retire `-Dmapreduce.framework.name=local` et le job part sur YARN.
""", title="Étape 2"),

code("sh", f"""
grep '^COLONNES=' {D}/importtsv.sh
sed -n '/^hbase org/,/ENTREE}}"/p' {D}/importtsv.sh
""", title="2.1 Lire la commande ImportTsv"),

code("sh", f"""
bash {D}/importtsv.sh catalogue_bulk {Z}/produits {Z}/hfiles 2>&1 | tee {W}/chargement.txt
""", title="2.2 ImportTsv puis completebulkload"),

md("""
### Étape 3 — Vérifier le rattachement

`completebulkload` ne recopie rien : il **déplace** les HFiles dans les répertoires des régions (`/hbase/data/default/catalogue_bulk/...`). Les lignes sont lisibles immédiatement ; le répertoire de sortie d'ImportTsv est vidé.
""", title="Étape 3"),

code("hbase", """
count 'catalogue_bulk', INTERVAL => 25000, CACHE => 10000
get 'catalogue_bulk', 'P050001'
list_regions 'catalogue_bulk'
""", title="3.1 Compter et lire dans le shell"),

code("sh", f"""
echo "--- HFiles restés dans la sortie d'ImportTsv (attendu : aucun)"
hdfs dfs -ls -R {Z}/hfiles 2>/dev/null | grep -v '^d' | grep -vc _SUCCESS
echo "--- HFiles désormais dans les régions de la table"
hdfs dfs -ls -R /hbase/data/default/catalogue_bulk 2>/dev/null | grep -E '/(info|stock)/[0-9a-f]{{20,}}' | awk '{{print $5, $8}}'
""", title="3.2 Où sont passés les HFiles ?"),

md("""
### Pour aller plus loin — SQL direct sur HBase avec le `HBaseStorageHandler`

Une table externe Hive peut **lire les RegionServers à chaque requête** (pas de copie, données toujours à jour). Contrepartie : HiveServer2 et les conteneurs YARN doivent disposer des jars HBase et joindre ZooKeeper. L'image Hive du lab n'est pas préparée pour cela (le TP3 passe par un export) : selon l'image, la commande ci-dessous peut échouer (`ClassNotFoundException`, délai ZooKeeper). C'est la contrainte d'exploitation à retenir ; sur Cloudera, les jars et la configuration sont fournis.
""", title="Pour aller plus loin"),

code("hive", source("tp/tp10-hbase-bulkload/hive_hbase.hql").split("-- =====", 2)[2].split("\n", 1)[1].strip(),
     title="4.1 (facultatif) Table Hive sur HBase"),

md("""
**Questions**

1. Pourquoi un chargement massif par l'API (`Put`) est-il plus lent et plus risqué pour les RegionServers qu'un bulk load ?
2. Que se passerait-il si la table n'était pas pré-découpée ?
3. Les écritures d'un bulk load passent-elles par le WAL ? Quelle conséquence pour la réplication HBase entre clusters ?
4. Quelles sont les trois façons d'interroger HBase en SQL, et laquelle choisir pour des tableaux de bord ?
""", title="Questions"),

md("""
**Réponses**

1. Chaque `Put` traverse le WAL, la MemStore, provoque des flushes puis des compactions : charge CPU, disque et mémoire sur les RegionServers, qui servent aussi les lectures. Le bulk load fait tout le travail dans un job à part et livre des fichiers finis.
2. Une seule région, donc un seul reducer et un seul RegionServer ; la région grossirait et serait coupée pendant ou après le chargement (*split storm*).
3. Non : les HFiles sont rattachés sans WAL. La réplication HBase, qui s'appuie sur le WAL, ne les voit pas, sauf à activer la réplication des bulk loads (`hbase.replication.bulkload.enabled`).
4. Export batch vers des fichiers + table Hive/Impala (TP3, le plus simple et le plus rapide à lire) ; table fédérée `HBaseStorageHandler` (données fraîches, mais chaque requête balaie HBase) ; Apache Phoenix (SQL natif, index secondaires). Pour des tableaux de bord : export périodique en Parquet, ou Phoenix si la fraîcheur est indispensable.
""", title="Réponses", only="corrige"),

md("""
### Contrôle des critères de réussite
""", title="Contrôle"),

code("python", f"""
import happybase, re
def ok(m): print("  [ OK ]", m)
def ko(m): print("  [ KO ]", m)
txt = open("{W}/chargement.txt", encoding="utf-8", errors="replace").read() if __import__("os").path.exists("{W}/chargement.txt") else ""
(ok if "IMPORTTSV_RC=0" in txt else ko)("ImportTsv terminé sans erreur")
m = re.search(r"Bad Lines=(\\d+)", txt)
if m:
    (ok if m.group(1) == "0" else ko)(f"lignes rejetées par ImportTsv : {{m.group(1)}}")
(ok if "BULKLOAD_RC=0" in txt else ko)("completebulkload terminé sans erreur")
conn = happybase.Connection("hbase-thrift", 9090, timeout=60000)
t = conn.table("catalogue_bulk")
regions = t.regions()
(ok if len(regions) == 4 else ko)(f"{{len(regions)}} régions (4 attendues)")
n = sum(1 for _ in t.scan(filter="FirstKeyOnlyFilter() AND KeyOnlyFilter()", batch_size=5000))
(ok if n == 100000 else ko)(f"{{n}} lignes lisibles (100 000 attendues)")
r = t.row(b"P100000")
(ok if r.get(b"info:libelle") and r.get(b"stock:quantite") is not None else ko)(f"P100000 : {{ {{k.decode(): v.decode() for k, v in r.items()}} }}")
""", title="Contrôle automatique"),
]
