# -*- coding: utf-8 -*-
"""
TP8 (optionnel) — la chaîne « référentiel clients » du TP1 modélisée en DAG Airflow 3.

    collecte  >>  [clients_par_ville, ca_par_ville]  >>  controle

Chaque tâche appelle executer_etape.sh, qui est IDEMPOTENT : une tâche relancée
(reprise automatique, « Clear » dans l'interface, rattrapage) ne refait pas ce qui
est déjà validé par _SUCCESS et efface une sortie incomplète avant de la refaire.

Une exécution = une date logique (ds) = un répertoire de sortie : /data/tp8/<ds>.
Relancer le 2026-11-29 ne touche pas aux résultats du 2026-11-28.

Prérequis côté Airflow : un worker qui dispose du client Hadoop (hdfs, yarn) et de
la configuration du cluster, et le jar de la chaîne. Le lab n'embarque pas Airflow :
la structure du DAG se vérifie avec  python3 verifier_dag.py  et les tâches se
jouent à la main avec executer_etape.sh (voir le notebook du TP8).
"""
import pendulum

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

SCRIPT = "/opt/tp/tp8-chainage/executer_etape.sh"
ENV = {
    "JAR": "/opt/hdd/jars/chaine.jar",
    "BRUT": "/data/tp8/brut",
    "BASE": "/data/tp8/{{ ds }}",          # champ « templaté » : une sortie par exécution
}

with DAG(
    dag_id="hdd_referentiel_clients",
    description="Collecte des clients puis agrégats par ville (TP1 enchaîné)",
    schedule="@daily",
    start_date=pendulum.datetime(2026, 11, 1, tz="Europe/Paris"),
    catchup=False,                          # pas de rattrapage des jours passés
    max_active_runs=1,
    default_args={
        "retries": 2,                       # reprise automatique : possible car idempotent
        "retry_delay": pendulum.duration(minutes=5),
    },
    tags=["hdd", "tp8"],
) as dag:

    collecte = BashOperator(
        task_id="collecte",
        bash_command=f"bash {SCRIPT} collecte",
        env=ENV,
        append_env=True,
    )

    clients_par_ville = BashOperator(
        task_id="clients_par_ville",
        bash_command=f"bash {SCRIPT} clients_par_ville",
        env=ENV,
        append_env=True,
    )

    ca_par_ville = BashOperator(
        task_id="ca_par_ville",
        bash_command=f"bash {SCRIPT} ca_par_ville",
        env=ENV,
        append_env=True,
    )

    controle = BashOperator(
        task_id="controle",
        bash_command=f"bash {SCRIPT} controle",
        env=ENV,
        append_env=True,
    )

    collecte >> [clients_par_ville, ca_par_ville] >> controle
