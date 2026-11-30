#!/bin/bash
# =============================================================================
# TP8 (optionnel) — une étape de la chaîne « référentiel clients », IDEMPOTENTE.
# C'est la commande qu'appelle chaque tâche du DAG Airflow (dags/referentiel_clients.py) ;
# dans le lab, on la lance à la main depuis Zeppelin (%sh) pour « jouer l'ordonnanceur ».
#
#   bash executer_etape.sh collecte|clients_par_ville|ca_par_ville|controle
#
# Variables (valeurs par défaut du lab) :
#   JAR  : jar contenant les classes du TP1           (/tmp/hdd/tp8/chaine.jar)
#   BRUT : fichiers bruts des 3 canaux                 (/data/tp8/brut)
#   BASE : racine des sorties de cette exécution       (/data/tp8/manuel)
#          (Airflow passe une date : /data/tp8/<ds>, une sortie par exécution)
#
# Règles d'idempotence :
#   - sortie déjà validée par _SUCCESS -> rien à faire (code retour 0) ;
#   - sortie présente SANS _SUCCESS    -> reste d'un échec : effacée, étape refaite ;
#   - entrée amont non validée         -> échec immédiat (code 1) : l'ordonnanceur relancera.
# =============================================================================
set -uo pipefail

ETAPE="${1:-}"
JAR="${JAR:-/tmp/hdd/tp8/chaine.jar}"
BRUT="${BRUT:-/data/tp8/brut}"
BASE="${BASE:-/data/tp8/manuel}"

journal() { echo "$(date '+%H:%M:%S') [${ETAPE}] $*"; }

fait() { hdfs dfs -test -e "$1/_SUCCESS" 2>/dev/null; }

preparer_sortie() {           # $1 = sortie ; renvoie 1 si l'étape est déjà faite
  if fait "$1"; then
    journal "DEJA_FAIT : $1/_SUCCESS existe, rien à refaire"
    return 1
  fi
  if hdfs dfs -test -e "$1" 2>/dev/null; then
    journal "sortie incomplète (pas de _SUCCESS) : effacée"
    hdfs dfs -rm -r -f -skipTrash "$1" > /dev/null
  fi
  return 0
}

exiger_amont() {              # $1 = entrée qui doit être validée
  if ! fait "$1"; then
    journal "ECHEC : entrée amont non validée ($1/_SUCCESS absent)"
    exit 1
  fi
}

lancer() {                    # $1 = classe, puis arguments
  local classe="$1"; shift
  journal "yarn jar ${JAR##*/} ${classe##*.} $*"
  yarn jar "$JAR" "$classe" "$@" > "/tmp/hdd/tp8/${ETAPE}.log" 2>&1
  local rc=$?
  grep -E 'HDD_ETAT|COLLECTE' "/tmp/hdd/tp8/${ETAPE}.log" | sed "s/^/            /"
  [ $rc -eq 0 ] && journal "TERMINE" || journal "ECHEC (code $rc, journal /tmp/hdd/tp8/${ETAPE}.log)"
  exit $rc
}

mkdir -p /tmp/hdd/tp8
case "$ETAPE" in
  collecte)
    preparer_sortie "$BASE/clean" || exit 0
    lancer fr.orsys.hdd.tp1.CollecteClients "$BRUT" "$BASE/clean"
    ;;
  clients_par_ville)
    exiger_amont "$BASE/clean"
    preparer_sortie "$BASE/villes" || exit 0
    lancer fr.orsys.hdd.tp1.ClientsParVille -D hdd.combiner=true "$BASE/clean/part-*" "$BASE/villes"
    ;;
  ca_par_ville)
    exiger_amont "$BASE/clean"
    preparer_sortie "$BASE/ca_villes" || exit 0
    lancer fr.orsys.hdd.tp1.CaParVille "$BASE/clean/part-*" "$BASE/ca_villes"
    ;;
  controle)
    exiger_amont "$BASE/villes"
    exiger_amont "$BASE/ca_villes"
    nv=$(hdfs dfs -cat "$BASE/villes/part-r-*" | wc -l)
    nc=$(hdfs dfs -cat "$BASE/ca_villes/part-r-*" | wc -l)
    if [ "$nv" -eq "$nc" ] && [ "$nv" -gt 0 ]; then
      journal "OK : $nv villes dans les deux sorties"
    else
      journal "ECHEC : $nv villes (clients) contre $nc villes (CA)"
      exit 1
    fi
    ;;
  *)
    echo "Usage : $0 collecte|clients_par_ville|ca_par_ville|controle" >&2
    exit 2
    ;;
esac
