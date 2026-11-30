#!/bin/bash
# =============================================================================
# TP10 (optionnel) — chargement massif HBase en deux temps :
#   1. ImportTsv (job MapReduce) lit le CSV et ÉCRIT DES HFILES triés selon les
#      régions de la table (importtsv.bulk.output) : ni WAL ni MemStore ;
#   2. completebulkload rattache ces HFiles aux régions (simple déplacement).
#
#   bash importtsv.sh [table] [entrée HDFS] [répertoire des HFiles]
#
# Le job s'exécute en mode « local » (LocalJobRunner, dans ce conteneur) : il
# évite d'installer les jars HBase sur les NodeManager du lab. Sur un vrai cluster,
# retirer -Dmapreduce.framework.name=local : ImportTsv joint lui-même ses jars
# HBase au job (TableMapReduceUtil.addDependencyJars) et le job part sur YARN.
# =============================================================================
set -uo pipefail
TABLE="${1:-catalogue_bulk}"
ENTREE="${2:-/data/tp10/produits}"
HFILES="${3:-/data/tp10/hfiles}"
NN="hdfs://namenode:8020"
mkdir -p /tmp/hdd/tp10
COLONNES="HBASE_ROW_KEY,info:libelle,info:categorie,info:prix,stock:quantite,stock:entrepot"

hdfs dfs -rm -r -f -skipTrash "$HFILES" > /dev/null 2>&1

echo "=== 1. ImportTsv -> HFiles dans $HFILES"
debut=$(date +%s)
hbase org.apache.hadoop.hbase.mapreduce.ImportTsv \
  -Dmapreduce.framework.name=local \
  -Dmapreduce.task.io.sort.mb=64 \
  "-Dimporttsv.separator=;" \
  "-Dimporttsv.columns=${COLONNES}" \
  "-Dimporttsv.bulk.output=${NN}${HFILES}" \
  "$TABLE" "${NN}${ENTREE}" > /tmp/hdd/tp10/importtsv.log 2>&1
rc=$?
grep -E 'Job job_.* completed|Map input records|Map output records|Bad Lines|Reduce output records|ERROR|Exception' \
  /tmp/hdd/tp10/importtsv.log | grep -v 'WARN' | head -12
echo "IMPORTTSV_RC=$rc IMPORTTSV_DUREE_S=$(( $(date +%s) - debut ))"
[ $rc -ne 0 ] && { echo "ImportTsv en échec : voir /tmp/hdd/tp10/importtsv.log"; exit $rc; }

echo "=== HFiles produits (un sous-répertoire par famille, au moins un fichier par région)"
hdfs dfs -ls -R "$HFILES" | grep -v '_SUCCESS' | awk '{print $5, $8}'

echo "=== 2. completebulkload : rattachement des HFiles aux régions de $TABLE"
hbase completebulkload "${NN}${HFILES}" "$TABLE" > /tmp/hdd/tp10/bulkload.log 2>&1
rc=$?
grep -E 'Trying to load|Loaded|ERROR|Exception' /tmp/hdd/tp10/bulkload.log | grep -v WARN | head -10
echo "BULKLOAD_RC=$rc"
exit $rc
