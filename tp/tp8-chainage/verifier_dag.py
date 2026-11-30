# -*- coding: utf-8 -*-
"""
TP8 (optionnel) — vérifie la STRUCTURE d'un DAG Airflow sans installer Airflow
(le lab ne l'embarque pas) : lecture du fichier Python par le module ast.

    python3 verifier_dag.py dags/referentiel_clients.py

Affiche les tâches (task_id, commande), les dépendances (>>) puis contrôle le
graphe attendu :  collecte >> [clients_par_ville, ca_par_ville] >> controle
Avec Airflow installé, la vérification complète est :  airflow dags test <dag_id> <date>
"""
import ast
import sys

ATTENDU = {("collecte", "clients_par_ville"), ("collecte", "ca_par_ville"),
           ("clients_par_ville", "controle"), ("ca_par_ville", "controle")}


def main(chemin):
    arbre = ast.parse(open(chemin, encoding="utf-8").read(), filename=chemin)
    variables, dag_id, options = {}, None, {}
    for noeud in ast.walk(arbre):
        if isinstance(noeud, ast.Call) and getattr(noeud.func, "id", "") == "DAG":
            for k in noeud.keywords:
                if k.arg == "dag_id":
                    dag_id = ast.literal_eval(k.value)
                elif k.arg in ("schedule", "catchup", "max_active_runs"):
                    options[k.arg] = ast.unparse(k.value)
        if isinstance(noeud, ast.Assign) and isinstance(noeud.value, ast.Call):
            nom_op = getattr(noeud.value.func, "id", "")
            if nom_op.endswith("Operator"):
                kw = {k.arg: k.value for k in noeud.value.keywords}
                variables[noeud.targets[0].id] = (ast.literal_eval(kw["task_id"]), nom_op,
                                                   ast.unparse(kw.get("bash_command", ast.Constant(""))))

    def noms(n):
        if isinstance(n, ast.Name):
            return [variables[n.id][0]]
        if isinstance(n, (ast.List, ast.Tuple)):
            return [x for e in n.elts for x in noms(e)]
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.RShift):
            return noms(n.right)
        return []

    aretes = set()

    def parcourir(n):
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.RShift):
            parcourir(n.left)
            gauche = noms(n.left) if not isinstance(n.left, ast.BinOp) else noms(n.left.right)
            for a in gauche:
                for b in noms(n.right):
                    aretes.add((a, b))

    for noeud in ast.walk(arbre):
        if isinstance(noeud, ast.Expr):
            parcourir(noeud.value)

    print(f"DAG {dag_id}  {options}")
    for var, (tid, op, cmd) in variables.items():
        print(f"  tâche {tid:<18} {op:<13} {cmd}")
    for a, b in sorted(aretes):
        print(f"  dépendance {a} >> {b}")
    ok = aretes == ATTENDU
    print(f"  [ {'OK' if ok else 'KO'} ] graphe attendu : collecte >> [clients_par_ville, ca_par_ville] >> controle")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "dags/referentiel_clients.py"))
