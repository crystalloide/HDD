# -*- coding: utf-8 -*-
from zep import md, code, source, heredoc

NAME = "TP11 - Optionnel - Alimenter HDFS depuis une base avec Spark JDBC"
D = "tp/tp11-spark-jdbc/"
W = "/tmp/hdd/tp11"
Z = "/data/tp11"
PROG = W + "/extraction_jdbc.py"
URL = "jdbc:postgresql://crm-db:5432/crm"
HDFS = "hdfs://namenode:8020"
# pilote PostgreSQL : dans l'image (/opt/jdbc), sinon extrait par le paragraphe 0.1
PG = f"PG_JAR=$(ls /opt/jdbc/postgresql-*.jar {W}/postgresql-pilote.jar 2>/dev/null | head -1)"
SUBMIT = ("spark-submit --master spark://spark-master:7077 --conf spark.cores.max=2 "
          "--conf spark.executor.memory=1g --jars \"$PG_JAR\"")


def remplacer(t, avant, apres):
    assert avant in t, avant[:60]
    return t.replace(avant, apres)


PY = source(D + "extraction_jdbc.py")
PY_E = remplacer(PY, """          .option("partitionColumn", "id")
          .option("lowerBound", str(mini))
          .option("upperBound", str(maxi + 1))
          .option("numPartitions", str(NB_PARTITIONS))""", """          # TODO 1 : lecture parallèle découpée sur la colonne « id » :
          #          partitionColumn, lowerBound (mini), upperBound (maxi + 1), numPartitions (NB_PARTITIONS)""")
PY_E = remplacer(PY_E, """        filigrane = deja.agg(F.date_format(F.max("date_maj"), "yyyy-MM-dd HH:mm:ss").alias("f")).collect()[0]["f"]""",
                 """        # TODO 2 : le filigrane est le plus grand date_maj déjà chargé (chaîne « aaaa-MM-jj HH:mm:ss »)
        filigrane = "2026-01-01 00:00:00\"""")

P = [
md(f"""
## TP11 (optionnel, bonus) — Alimenter la zone brute HDFS depuis une base relationnelle avec Spark JDBC

**Objectif** : transférer une table d'un SGBDR (PostgreSQL) vers HDFS en **Parquet**, en lisant la base **en parallèle**, puis ne ramener ensuite que les **nouveautés** (chargement incrémental par filigrane sur `date_maj`). C'est le remplaçant de Sqoop, retiré en 2021.

Programme HDD : *Transfert de données depuis un système de persistance dans Hadoop*. Support : chapitre 2 (alimenter HDFS, transfert depuis une base relationnelle, capture des changements). Durée indicative : 30 min, en autonomie.

| Étape | Contenu |
|---|---|
| 0. Source | service `crm-db` (PostgreSQL 15) : 201 500 clients, dont 1 500 créés après le premier chargement |
| 1. Chargement complet | `partitionColumn`, `lowerBound`, `upperBound`, `numPartitions` : 4 requêtes simultanées |
| 2. Chargement incrémental | filigrane = plus grand `date_maj` déjà chargé ; ajout d'un lot |
| 3. Exposer | table externe Hive sur le Parquet |

**Critères de réussite** : 200 000 lignes en 4 fichiers Parquet ; l'incrémental ajoute 1 500 lignes, puis 0 au passage suivant ; Hive voit 201 500 clients.

> Version légère du lab (worker Spark à 2 cœurs) : arrêter d'abord l'interpréteur Spark de Zeppelin (menu utilisateur > *Interpreter* > `spark` > *restart*), sinon `spark-submit` reste en attente (*WAITING*).

**Prérequis** : profil `full` (ou `zeppelin`), plus la base source, à démarrer **depuis le terminal de la VM** :

```
docker compose --profile jdbc up -d crm-db
```
""", title="Présentation du TP"),

code("sh", f"""
mkdir -p {W}
{PG}
if [ -z "$PG_JAR" ]; then
  # image construite sans /opt/jdbc : on reprend le pilote dans l'interpréteur JDBC de
  # Zeppelin, qui l'embarque fondu dans zeppelin-jdbc-*.jar (classes org/postgresql/**)
  ZJ=$(ls /opt/zeppelin/interpreter/jdbc/zeppelin-jdbc-*.jar 2>/dev/null | head -1)
  rm -rf {W}/pg && mkdir -p {W}/pg/META-INF/services \
    && ( cd {W}/pg && /opt/jdk17/bin/jar xf "$ZJ" org/postgresql ) \
    && echo org.postgresql.Driver > {W}/pg/META-INF/services/java.sql.Driver \
    && /opt/jdk17/bin/jar cf {W}/postgresql-pilote.jar -C {W}/pg . \
    && echo "pilote extrait de $ZJ"
  {PG}
fi
echo "pilote JDBC PostgreSQL : ${{PG_JAR:-ABSENT}}"
[ -n "$PG_JAR" ] && /opt/jdk17/bin/jar tf "$PG_JAR" | grep -q '^org/postgresql/Driver.class$' && echo "  classe org.postgresql.Driver : présente"
if (exec 3<>/dev/tcp/crm-db/5432) 2>/dev/null; then echo "crm-db:5432 joignable"; else echo "crm-db injoignable : docker compose --profile jdbc up -d crm-db"; fi
hdfs dfs -rm -r -f -skipTrash {Z} > /dev/null 2>&1; hdfs dfs -mkdir -p {Z}
""", title="0.1 Vérifier la source et le pilote"),

md("""
### Étape 1 — Chargement complet, lu en parallèle

Sans option de découpage, Spark lit une table JDBC avec **une seule** requête, donc une seule tâche. Avec `partitionColumn` (numérique, date ou horodatage), `lowerBound`, `upperBound` et `numPartitions`, il génère N requêtes `WHERE id >= a AND id < b` lancées en même temps par les exécuteurs. Les bornes ne filtrent pas : elles ne servent qu'à calculer les tranches (d'où une petite requête préalable `MIN`/`MAX`).

Garde-fous : une colonne indexée et bien répartie, un nombre de partitions que la base supporte (connexions simultanées), `fetchsize` pour éviter les allers-retours ligne à ligne.
""", title="Étape 1"),

code("sh", heredoc(PROG, PY), title="1.1 extraction_jdbc.py", enonce=heredoc(PROG, PY_E)),

code("sh", f"""
{PG}
{SUBMIT} {PROG} complet {URL} crm crm {HDFS}{Z}/raw/crm/clients 2>&1 | grep -E 'TP11_|Error|Exception' | tee {W}/complet.txt
hdfs dfs -ls {Z}/raw/crm/clients/lot=complet | grep -c 'part-.*parquet' | sed 's/^/fichiers Parquet : /'
""", title="1.2 Chargement complet (4 requêtes en parallèle)"),

md("""
Côté base, les 4 requêtes sont visibles dans le journal de PostgreSQL (`log_statement=all`), depuis le terminal de la VM : `docker compose logs crm-db | grep 'WHERE "id"'`.

### Étape 2 — Chargement incrémental par filigrane

Le filigrane (*watermark*) est la plus grande valeur de `date_maj` déjà chargée : la base ne renvoie que les lignes plus récentes, ajoutées dans un nouveau lot. Relancer sans nouveauté ne transfère rien : le traitement est **rejouable**. Limites : les suppressions ne sont pas vues, et une ligne modifiée crée une nouvelle version (dédoublonnage à faire en aval) — pour tout capter, il faut la capture des changements (Debezium + Kafka).
""", title="Étape 2"),

code("sh", f"""
{PG}
for passage in 1 2; do
  echo "=== passage $passage"
  {SUBMIT} {PROG} incremental {URL} crm crm {HDFS}{Z}/raw/crm/clients 2>&1 | grep -E 'TP11_|Error|Exception' | tee {W}/incremental_$passage.txt
done
hdfs dfs -ls {Z}/raw/crm/clients
""", title="2.1 Deux passages incrémentaux"),

md("""
### Étape 3 — Exposer la zone brute en SQL
""", title="Étape 3"),

code("hive", f"""
CREATE DATABASE IF NOT EXISTS tp11;
DROP TABLE IF EXISTS tp11.clients_crm;
CREATE EXTERNAL TABLE tp11.clients_crm (
  id BIGINT, code_client STRING, nom STRING, ville STRING, segment STRING,
  ca DECIMAL(12,2), date_maj TIMESTAMP)
PARTITIONED BY (lot STRING)
STORED AS PARQUET
LOCATION '{Z}/raw/crm/clients';
MSCK REPAIR TABLE tp11.clients_crm;
SELECT lot, COUNT(*) AS clients, MAX(date_maj) AS dernier_maj FROM tp11.clients_crm GROUP BY lot ORDER BY lot;
""", title="3.1 Table externe Hive partitionnée par lot"),

md("""
**Questions**

1. Que se passe-t-il si `lowerBound`/`upperBound` sont faux (par exemple 1 et 1 000 pour des identifiants jusqu'à 200 000) ?
2. Pourquoi ne pas mettre `numPartitions` à 200 ?
3. Quelles modifications de la source le chargement par filigrane ne voit-il pas ?
4. Comment rendre ce transfert quotidien et fiable ?
""", title="Questions"),

md("""
**Réponses**

1. Aucune ligne n'est perdue (les tranches extrêmes sont ouvertes : `id < 251 OR id IS NULL`, `id >= 751`), mais la dernière tranche reçoit presque tout : une tâche géante, pas de parallélisme.
2. 200 connexions simultanées sur la base de production : risque de saturation pour les applications métier. On dimensionne sur ce que la base supporte (souvent 4 à 16), et on extrait hors des heures de pointe ou depuis un réplica.
3. Les suppressions, les modifications qui n'actualisent pas `date_maj`, et les transactions validées tardivement avec un `date_maj` antérieur au filigrane. Remède : capture des changements dans le journal de la base (Debezium vers Kafka, puis HDFS), ou recouvrement du filigrane (relire une marge et dédoublonner).
4. Une tâche Airflow (TP8) par table et par jour, idempotente (écriture dans un lot daté, remplacé en cas de reprise), contrôle des volumes (lignes lues = lignes écrites), alerte en cas d'écart.
""", title="Réponses", only="corrige"),

md("""
### Contrôle des critères de réussite
""", title="Contrôle"),

code("sh", f"""
ok () {{ printf "  [ OK ] %s\\n" "$1"; }}; ko () {{ printf "  [ KO ] %s\\n" "$1"; }}
grep -q 'TP11_EXTRACTION mode=complet lignes=200000' {W}/complet.txt 2>/dev/null && ok "chargement complet : 200 000 lignes" || ko "chargement complet (1.2)"
grep -q 'lues_en_parallele=4' {W}/complet.txt 2>/dev/null && ok "lecture JDBC en 4 partitions" || ko "lecture parallèle (TODO 1)"
n=$(hdfs dfs -ls {Z}/raw/crm/clients/lot=complet 2>/dev/null | grep -c 'part-.*parquet')
[ "$n" = 4 ] && ok "4 fichiers Parquet (un par partition lue)" || ko "fichiers Parquet : $n"
grep -q 'mode=incremental lignes=1500' {W}/incremental_1.txt 2>/dev/null && ok "1er incrémental : 1 500 nouvelles lignes" || ko "1er incrémental (2.1, TODO 2)"
grep -q 'lignes=0' {W}/incremental_2.txt 2>/dev/null && ok "2e incrémental : rien de nouveau (rejouable)" || ko "2e incrémental (2.1)"
grep -q 'TP11_TOTAL lignes=201500 lots=2' {W}/incremental_1.txt 2>/dev/null && ok "zone brute : 201 500 clients en 2 lots" || ko "total de la zone brute"
""", title="Contrôle automatique"),
]
