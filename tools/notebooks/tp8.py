# -*- coding: utf-8 -*-
from zep import md, code, source, heredoc

NAME = "TP8 - Optionnel - Chainage de jobs et DAG Airflow"
SRC = "tp/tp8-chainage/"
TP1 = "/opt/tp/tp1-mapreduce/src/main/java"
W = "/tmp/hdd/tp8"
Z = "/data/tp8"
JAVA = W + "/src/fr/orsys/hdd/tp8/ChaineReferentiel.java"
DAG = W + "/dags/referentiel_clients.py"
ETAPE = "/opt/tp/tp8-chainage/executer_etape.sh"


def remplacer(texte, avant, apres):
    assert avant in texte, avant[:70]
    return texte.replace(avant, apres)


CH = source(SRC + "src/main/java/fr/orsys/hdd/tp8/ChaineReferentiel.java")
CH_ENONCE = remplacer(CH, """    if (!forcer && fs.exists(new Path(sortie, "_SUCCESS"))) {
      return true;
    }""", """    // TODO 1 : l'étape est faite si (et seulement si) <sortie>/_SUCCESS existe
    //          (et que l'on ne force pas : variable « forcer »)""")
CH_ENONCE = remplacer(CH_ENONCE, """      cVilles = new ControlledJob(clientsParVille(propres, villes), null);
      if (cCollecte != null) {
        cVilles.addDependingJob(cCollecte);
      }""", """      cVilles = new ControlledJob(clientsParVille(propres, villes), null);
      // TODO 2 : clients_par_ville dépend de la collecte (si elle est lancée) : addDependingJob""")
CH_ENONCE = remplacer(CH_ENONCE, """      cCa = new ControlledJob(caParVille(propres, ca), null);
      if (cCollecte != null) {
        cCa.addDependingJob(cCollecte);
      }
      chaine.addJob(cCa);""", """      cCa = new ControlledJob(caParVille(propres, ca), null);
      // TODO 3 : même dépendance que clients_par_ville, puis confier le job au JobControl (addJob)""")

DAG_C = source(SRC + "dags/referentiel_clients.py")
DAG_E = remplacer(DAG_C, """    collecte >> [clients_par_ville, ca_par_ville] >> controle""",
                  """    # TODO : déclarer les dépendances avec >>
    #   collecte avant clients_par_ville et ca_par_ville (exécutées en parallèle),
    #   controle après les deux""")
DAG_E = remplacer(DAG_E, """        "retries": 2,                       # reprise automatique : possible car idempotent""",
                  """        "retries": 0,                       # TODO : 2 reprises automatiques (sûr ? pourquoi ?)""")

COMPILE = f"""cd {W}
rm -rf classes && mkdir -p classes
# classes du TP1 (corrigé) + ChaineReferentiel dans un même jar
/opt/jdk17/bin/javac --release 17 -encoding UTF-8 -cp "$(hadoop classpath)" -d classes \\
    $(find {TP1} src -name '*.java') \\
  && /opt/jdk17/bin/jar cf chaine.jar -C classes . && echo "OK : $(ls -l chaine.jar)" """

RUN = f"yarn jar {W}/chaine.jar fr.orsys.hdd.tp8.ChaineReferentiel"

P = [
md(f"""
## TP8 (optionnel) — Chaîner des traitements : JobControl, puis DAG Apache Airflow

**Objectif** : transformer les trois jobs du TP1 (collecte → clients par ville, CA par ville) en une **chaîne fiable** : dépendances explicites, exécution parallèle de ce qui peut l'être, et **idempotence** (relancer ne refait pas ce qui est déjà validé).

Programme HDD : *graphe des tâches à base de MapReduce*. Support : chapitre 3 (graphe de jobs, JobControl, orchestration Airflow). Durée indicative : 45 min, en autonomie.

```
                      +--> clients_par_ville --+
   collecte (map) ----+                        +--> controle
                      +--> ca_par_ville -------+
```

| Étape | Contenu |
|---|---|
| 1. JobControl | `ChaineReferentiel` : `ControlledJob`, `addDependingJob`, reprise sur `_SUCCESS` |
| 2. Jouer l'ordonnanceur | `executer_etape.sh` : une étape = une commande idempotente |
| 3. DAG Airflow 3 | `dags/referentiel_clients.py` : opérateurs, dépendances `>>`, reprises, une sortie par date |

**Critères de réussite** : 1re exécution : 3 jobs `SUCCESS` (les deux agrégats en parallèle) ; 2e : tout `DEJA_FAIT` ; après suppression d'un `_SUCCESS`, seule l'étape concernée est refaite ; le DAG a la structure attendue.

Le lab n'embarque pas Airflow (une plateforme de plus, plusieurs Go) : le DAG est écrit et vérifié ici ; ses tâches sont exactement les commandes de l'étape 2.
""", title="Présentation du TP"),

code("sh", f"""
mkdir -p {W}
hdfs dfs -rm -r -f -skipTrash {Z} > /dev/null 2>&1
hdfs dfs -mkdir -p {Z}/brut && hdfs dfs -put -f /opt/data/hdd/clients/*.csv {Z}/brut/
hdfs dfs -ls {Z}/brut
""", title="0.1 Déposer les fichiers bruts"),

md("""
### Étape 1 — Un graphe de jobs avec JobControl

`ControlledJob` enveloppe un `Job` ; `addDependingJob` déclare qu'il attend un autre job ; `JobControl` (un `Runnable`) soumet chaque job dès que ses dépendances sont réussies — les deux agrégats partent donc **en même temps**. Si un job échoue, ceux qui en dépendent passent en `DEPENDENT_FAILED`.

Idempotence : une étape dont la sortie contient `_SUCCESS` n'est pas relancée ; une sortie **sans** `_SUCCESS` (job interrompu) est effacée puis refaite.
""", title="Étape 1"),

code("sh", heredoc(JAVA, CH), title="1.1 ChaineReferentiel.java", enonce=heredoc(JAVA, CH_ENONCE)),
code("sh", COMPILE, title="1.2 Compiler (avec les classes du TP1)"),

code("sh", f"""
{RUN} {Z}/brut {Z}/jobcontrol 2>&1 | tee {W}/run1.log | grep -E 'JOBCONTROL|HDD_|ERROR|Exception'
""", title="1.3 Première exécution : tout le graphe"),

code("sh", f"""
{RUN} {Z}/brut {Z}/jobcontrol 2>&1 | tee {W}/run2.log | grep -E 'JOBCONTROL|HDD_|Rien|ERROR|Exception'
""", title="1.4 Deuxième exécution : rien à refaire"),

code("sh", f"""
# simule une étape interrompue : la sortie existe mais n'est pas validée
hdfs dfs -rm {Z}/jobcontrol/ca_villes/_SUCCESS
{RUN} {Z}/brut {Z}/jobcontrol 2>&1 | tee {W}/run3.log | grep -E 'JOBCONTROL|HDD_|ERROR|Exception'
hdfs dfs -cat {Z}/jobcontrol/villes/part-r-* | head -3; hdfs dfs -cat {Z}/jobcontrol/ca_villes/part-r-* | head -3
""", title="1.5 Reprise après une étape incomplète"),

md(f"""
### Étape 2 — Jouer l'ordonnanceur

Un ordonnanceur (Airflow, Oozie hier) ne connaît pas MapReduce : il lance des **commandes** et regarde leur code retour. `{ETAPE}` est la commande de chaque tâche : `collecte`, `clients_par_ville`, `ca_par_ville`, `controle`. Elle vérifie son entrée amont, saute ce qui est déjà validé et efface une sortie partielle.

Une exécution = une date (ici `BASE={Z}/2026-11-29`) : relancer un jour ne touche pas aux résultats des autres jours.
""", title="Étape 2"),

code("sh", f"""
sed -n '2,20p' {ETAPE}
""", title="2.1 Lire la commande de tâche"),

code("sh", f"""
export JAR={W}/chaine.jar BRUT={Z}/brut BASE={Z}/2026-11-29
echo "--- le contrôle AVANT ses dépendances : échec attendu"
bash {ETAPE} controle; echo "code retour : $?"
echo "--- dans l'ordre du DAG (les deux agrégats pourraient tourner en parallèle)"
for e in collecte clients_par_ville ca_par_ville controle; do bash {ETAPE} $e || break; done 2>&1 | tee {W}/ordonnanceur.log
echo "--- relance complète (reprise après incident)"
for e in collecte clients_par_ville ca_par_ville controle; do bash {ETAPE} $e || break; done 2>&1 | tee {W}/relance.log
""", title="2.2 Lancer les tâches à la main, deux fois"),

md("""
### Étape 3 — Le même graphe en DAG Airflow 3

Un fichier Python déclare le DAG : identifiant, planification (`@daily`), date de départ, pas de rattrapage (`catchup=False`), reprises automatiques (`retries`), puis une tâche `BashOperator` par étape et les dépendances avec `>>`. Le champ `env` est un modèle Jinja : `{{ ds }}` vaut la date logique de l'exécution, d'où une sortie par jour.

Compléter les dépendances et les reprises, puis vérifier la structure (lecture du fichier par le module `ast`, sans Airflow).
""", title="Étape 3"),

code("sh", heredoc(DAG, DAG_C), title="3.1 dags/referentiel_clients.py", enonce=heredoc(DAG, DAG_E)),

code("sh", f"""
python3 /opt/tp/tp8-chainage/verifier_dag.py {DAG} | tee {W}/dag.log
grep -o '"retries": [0-9]*' {DAG}
""", title="3.2 Vérifier la structure du DAG"),

md("""
**Questions**

1. Pourquoi les reprises automatiques (`retries`) ne sont-elles sûres que si chaque tâche est idempotente ?
2. Que se passe-t-il, avec JobControl, si la collecte échoue ? Et avec Airflow ?
3. `_SUCCESS` suffit-il comme critère « déjà fait » si les fichiers bruts changent pendant la journée ?
4. Quels avantages Airflow apporte-t-il par rapport à JobControl ? Qu'est-ce qui remplace Oozie aujourd'hui ?
""", title="Questions"),

md("""
**Réponses**

1. Une reprise relance la commande entière : sans idempotence, elle doublerait des données (ajout) ou échouerait (`FileAlreadyExistsException`). Ici, une sortie validée est sautée et une sortie partielle effacée avant d'être refaite.
2. JobControl : la collecte passe `FAILED`, les deux agrégats `DEPENDENT_FAILED`, le programme sort en erreur. Airflow : la tâche est relancée `retries` fois, puis marquée `failed` ; les tâches aval passent `upstream_failed` ; on corrige puis on fait *Clear* sur la tâche, qui repart de là.
3. Non : `_SUCCESS` prouve qu'un job s'est terminé, pas qu'il a lu la bonne version des entrées. On partitionne par date (une sortie par exécution) et l'on ajoute au besoin un manifeste ou un capteur (*sensor*) sur l'arrivée des fichiers.
4. Planification, historique des exécutions, reprises, alertes, rattrapage, interface et API, tâches de toute nature (Spark, Hive, SQL, Kafka, cloud), pas seulement MapReduce. Apache Oozie a été retiré (Attic, 2025) : Airflow est la référence, Cloudera intégrant Airflow dans ses services de données.
""", title="Réponses", only="corrige"),

md("""
### Contrôle des critères de réussite
""", title="Contrôle"),

code("sh", f"""
ok () {{ printf "  [ OK ] %s\\n" "$1"; }}; ko () {{ printf "  [ KO ] %s\\n" "$1"; }}
[ "$(grep -c '=SUCCESS' {W}/run1.log 2>/dev/null)" = 3 ] && ok "1re exécution : 3 jobs SUCCESS" || ko "1re exécution (étape 1.3)"
grep -q 'prets=0 en cours=2' {W}/run1.log 2>/dev/null && ok "les deux agrégats ont tourné en parallèle" || ko "parallélisme des agrégats non observé (étape 1.3)"
[ "$(grep -c '=DEJA_FAIT' {W}/run2.log 2>/dev/null)" = 3 ] && ok "2e exécution : 3 étapes DEJA_FAIT" || ko "idempotence (étape 1.4)"
grep -q 'ca_par_ville=SUCCESS' {W}/run3.log 2>/dev/null && [ "$(grep -c '=DEJA_FAIT' {W}/run3.log)" = 2 ] \\
  && ok "reprise : seule ca_par_ville refaite" || ko "reprise après étape incomplète (étape 1.5)"
grep -q 'OK : ' {W}/ordonnanceur.log 2>/dev/null && [ "$(grep -c DEJA_FAIT {W}/relance.log)" = 3 ] \\
  && ok "tâches manuelles : chaîne complète, puis relance sans travail refait" || ko "ordonnanceur manuel (étape 2.2)"
grep -q '\\[ OK \\] graphe attendu' {W}/dag.log 2>/dev/null && ok "DAG : collecte >> [clients_par_ville, ca_par_ville] >> controle" || ko "dépendances du DAG (étape 3)"
grep -q '"retries": 2' {DAG} 2>/dev/null && ok "DAG : 2 reprises automatiques" || ko "retries du DAG (étape 3)"
""", title="Contrôle automatique"),
]
