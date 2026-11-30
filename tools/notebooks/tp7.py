# -*- coding: utf-8 -*-
from zep import md, code, source, heredoc

NAME = "TP7 - Optionnel - Algorithmes MapReduce avances"
SRC = "tp/tp7-mapreduce-avance/src/main/java/fr/orsys/hdd/tp7/"
TP1 = "/opt/tp/tp1-mapreduce/src/main/java"
W = "/tmp/hdd/tp7"
J = W + "/src/fr/orsys/hdd/tp7/"
Z = "/data/tp7"


def remplacer(texte, avant, apres):
    assert avant in texte, avant[:70]
    return texte.replace(avant, apres)


def java(fichier, enonce=None, titre=None):
    corr = source(SRC + fichier)
    return code("sh", heredoc(J + fichier, corr), title=titre or fichier,
                enonce=heredoc(J + fichier, enonce) if enonce else None)


SN = source(SRC + "SommeNombreWritable.java")
SN_ENONCE = remplacer(SN, """  @Override
  public void write(DataOutput out) throws IOException {
    out.writeDouble(somme);
    out.writeLong(nombre);
  }

  @Override
  public void readFields(DataInput in) throws IOException {
    somme = in.readDouble();       // même ordre qu'à l'écriture
    nombre = in.readLong();
  }""", """  @Override
  public void write(DataOutput out) throws IOException {
    // TODO 1 : sérialiser somme (double) puis nombre (long)
  }

  @Override
  public void readFields(DataInput in) throws IOException {
    // TODO 2 : désérialiser dans le MÊME ordre
  }""")

PM = source(SRC + "PanierMoyen.java")
PM_ENONCE = remplacer(PM, """      total.set(0, 0);
      for (SommeNombreWritable v : vals) {
        total.ajouter(v);
      }
      ctx.write(cle, total);""", """      // TODO 3 : additionner les (somme, nombre) partiels SANS diviser, puis émettre (cle, total)
      //          (remettre « total » à zéro d'abord : l'objet est réutilisé d'un appel à l'autre)""")

JOIN = source(SRC + "JointureClientsCommandes.java")
JOIN_ENONCE = remplacer(JOIN, """      for (Text v : valeurs) {                        // l'ordre des valeurs n'est PAS garanti
        String s = v.toString();
        if (s.startsWith("C|")) {
          if (ville == null) {
            ville = s.substring(2);                   // un client peut figurer dans plusieurs canaux
          }
        } else {
          nb++;
          total += Double.parseDouble(s.substring(2));
        }
      }""", """      for (Text v : valeurs) {                        // l'ordre des valeurs n'est PAS garanti
        // TODO 4 : une valeur "C|ville" donne la ville (garder la première) ;
        //          une valeur "V|montant" compte une commande et ajoute son montant
      }""")
JOIN_ENONCE = remplacer(JOIN_ENONCE, """    MultipleInputs.addInputPath(job, new Path(args[0]), TextInputFormat.class, ClientsJoinMapper.class);
    MultipleInputs.addInputPath(job, new Path(args[1]), TextInputFormat.class, CommandesJoinMapper.class);""",
                        """    // TODO 5 : déclarer les deux entrées, chacune avec SON mapper :
    //          args[0] -> ClientsJoinMapper, args[1] -> CommandesJoinMapper (TextInputFormat)
    //          MultipleInputs.addInputPath(job, chemin, formatEntrée, classeMapper)""")

VM = source(SRC + "VilleMontantWritable.java")
VM_ENONCE = remplacer(VM, """    int c = ville.compareTo(o.ville);
    if (c != 0) {
      return c;
    }
    return Double.compare(o.montant, montant);          // décroissant""", """    // TODO 6 : comparer d'abord les villes (ordre croissant),
    //          puis, à ville égale, les montants en ordre DÉcroissant
    return 0;""")

TOP = source(SRC + "TopClientsParVille.java")
TOP_ENONCE = remplacer(TOP, """    job.setPartitionerClass(VillePartitioner.class);             // 1
    // 2 : tri = ordre naturel de VilleMontantWritable (compareTo)
    job.setGroupingComparatorClass(VilleGroupingComparator.class); // 3""", """    // TODO 7 : les réglages du tri secondaire
    //   1. partitionneur sur la ville            (job.setPartitionerClass)
    //   2. tri : ordre naturel de la clé composite (rien à déclarer)
    //   3. regroupement sur la ville             (job.setGroupingComparatorClass)""")

COMPILE = f"""cd {W}
rm -rf classes && mkdir -p classes
/opt/jdk17/bin/javac --release 17 -encoding UTF-8 -cp "$(hadoop classpath)" -d classes $(find src -name '*.java') \\
  && /opt/jdk17/bin/jar cf tp7.jar -C classes . && echo "OK : $(ls -l tp7.jar)" && /opt/jdk17/bin/jar tf tp7.jar | grep -c class"""

JAR = W + "/tp7.jar"

P = [
md(f"""
## TP7 (optionnel) — Algorithmes MapReduce avancés : Writable personnalisé, jointure, tri secondaire

**Objectif** : mettre en œuvre les trois patrons d'algorithmes du chapitre 3 que le TP1 n'utilise pas, sur les clients collectés au TP1 et un fichier de **60 000 commandes**.

Programme HDD : *développer des algorithmes parallèles efficaces avec MapReduce*. Support : chapitre 3 (Writable personnalisé, patrons, jointures, tri secondaire). Durée indicative : 1 h 15, en autonomie.

| Étape | Contenu |
|---|---|
| 0. Préparer | clients collectés (`/data/clean/clients`, refait si besoin avec le corrigé du TP1) et commandes |
| 1. Writable personnalisé | `SommeNombreWritable` : panier moyen par mois, combiner correct… et combiner faux |
| 2. Jointure côté reduce | `MultipleInputs` : clients × commandes, compteurs d'orphelins |
| 3. Tri secondaire | clé composite (ville, montant), partitionneur, comparateur de regroupement : top 3 par ville |

**Critères de réussite** : même panier moyen avec et sans combiner (et un écart avec le combiner faux) ; 22 092 clients joints et 1 417 commandes orphelines ; 3 clients par ville, triés par montant décroissant, sur 2 reducers.

Prérequis : profil `zeppelin` (ou `full`). Fichier des commandes : `/opt/data/hdd/commandes/commandes_2026-11.csv` (`id_commande;id_client;date_commande;montant`).
""", title="Présentation du TP"),

code("sh", f"""
mkdir -p {W}
hdfs dfs -mkdir -p {Z}/commandes
hdfs dfs -put -f /opt/data/hdd/commandes/commandes_2026-11.csv {Z}/commandes/
head -3 /opt/data/hdd/commandes/commandes_2026-11.csv
# Clients collectés au TP1 : on les refait avec le CORRIGÉ du TP1 s'ils sont absents
if hdfs dfs -test -e /data/clean/clients/_SUCCESS; then
  echo "clients collectés présents : $(hdfs dfs -cat '/data/clean/clients/part-*' | wc -l) lignes"
else
  echo "clients collectés absents : collecte avec le corrigé du TP1"
  rm -rf {W}/tp1 && mkdir -p {W}/tp1/classes
  /opt/jdk17/bin/javac --release 17 -encoding UTF-8 -cp "$(hadoop classpath)" -d {W}/tp1/classes $(find {TP1} -name '*.java') \\
    && /opt/jdk17/bin/jar cf {W}/tp1/clients.jar -C {W}/tp1/classes .
  hdfs dfs -mkdir -p /data/raw/clients && hdfs dfs -put -f /opt/data/hdd/clients/*.csv /data/raw/clients/
  hdfs dfs -rm -r -f -skipTrash /data/clean/clients
  yarn jar {W}/tp1/clients.jar fr.orsys.hdd.tp1.CollecteClients /data/raw/clients /data/clean/clients 2>&1 | grep -E 'HDD_ETAT|COLLECTE'
fi
""", title="0.1 Préparer les données"),

md("""
### Étape 1 — Un Writable personnalisé : le panier moyen

Une moyenne ne se combine pas : la moyenne de moyennes partielles est fausse dès que les groupes n'ont pas la même taille. On transporte donc la paire **(somme, nombre)**, dont l'addition est associative et commutative ; la division n'a lieu qu'une fois, dans le reducer.

Règles d'un `Writable` : constructeur sans argument (instanciation par réflexion), `write` et `readFields` dans le **même ordre**. Une **clé** doit en plus être `WritableComparable` (étape 3).
""", title="Étape 1"),

java("SommeNombreWritable.java", SN_ENONCE, "1.1 SommeNombreWritable.java"),
java("Resultats.java", None, "1.2 Resultats.java (affichage des compteurs, fourni)"),
java("PanierMoyen.java", PM_ENONCE, "1.3 PanierMoyen.java"),
java("JointureClientsCommandes.java", JOIN_ENONCE, "1.4 JointureClientsCommandes.java (étape 2)"),
java("VilleMontantWritable.java", VM_ENONCE, "1.5 VilleMontantWritable.java (étape 3)"),
java("TopClientsParVille.java", TOP_ENONCE, "1.6 TopClientsParVille.java (étape 3)"),
code("sh", COMPILE, title="1.7 Compiler"),

code("sh", f"""
for mode in juste aucun faux; do
  hdfs dfs -rm -r -f -skipTrash {Z}/panier_$mode
  yarn jar {JAR} fr.orsys.hdd.tp7.PanierMoyen -D hdd.combiner=$mode \\
       -D mapreduce.input.fileinputformat.split.maxsize=262144 \\
       {Z}/commandes {Z}/panier_$mode > {W}/panier_$mode.log 2>&1
  echo "combiner $mode : $(grep -E 'HDD_ETAT|HDD_COMPTEURS' {W}/panier_$mode.log | tr '\\n' ' ')"
done
echo "--- mois ; panier moyen ; nb commandes   (juste | aucun | faux)"
paste -d'|' <(hdfs dfs -cat {Z}/panier_juste/part-r-*) <(hdfs dfs -cat {Z}/panier_aucun/part-r-* | cut -d';' -f2-) \\
            <(hdfs dfs -cat {Z}/panier_faux/part-r-* | cut -d';' -f2-) | head -11
""", title="1.8 Panier moyen : combiner juste, sans combiner, combiner faux"),

md("""
**À observer** : avec le combiner juste, le résultat est identique à celui sans combiner, mais *Reduce input records* passe de 60 000 à quelques dizaines. Avec le combiner « moyenne », le nombre de commandes devient le nombre de morceaux traités (une dizaine) et le panier moyen est légèrement faux : c'est une moyenne de moyennes.

### Étape 2 — Jointure côté reduce avec `MultipleInputs`

Chaque source a son mapper, qui **étiquette** ses enregistrements (`C|ville`, `V|montant`) et émet l'identifiant client en clé : le shuffle réunit les deux côtés d'un même client dans un seul appel à `reduce()`. Les compteurs disent ce que la jointure interne écarte : commandes sans client connu (orphelines), clients sans commande.
""", title="Étape 2"),

code("sh", f"""
hdfs dfs -rm -r -f -skipTrash {Z}/jointure
yarn jar {JAR} fr.orsys.hdd.tp7.JointureClientsCommandes \\
     '/data/clean/clients/part-*' {Z}/commandes {Z}/jointure 2>&1 | tee {W}/jointure.log | grep -E 'HDD_ETAT|JOINTURE|ERROR|Exception'
hdfs dfs -cat {Z}/jointure/part-r-* 2>&1 | head -5
""", title="2.1 Exécuter la jointure",
enonce=f"""
hdfs dfs -rm -r -f -skipTrash {Z}/jointure
# TODO : lancer fr.orsys.hdd.tp7.JointureClientsCommandes avec trois arguments :
#        '/data/clean/clients/part-*'  {Z}/commandes  {Z}/jointure
#        (journal : 2>&1 | tee {W}/jointure.log | grep -E 'HDD_ETAT|JOINTURE')
hdfs dfs -cat {Z}/jointure/part-r-* 2>&1 | head -5
"""),

md("""
### Étape 3 — Tri secondaire : les 3 plus gros clients de chaque ville

Le framework trie les **clés**, jamais les valeurs. Pour recevoir les montants d'une ville déjà triés, on les met dans la clé (`VilleMontantWritable`) et on règle trois choses :

1. le **partitionneur** ne regarde que la ville : toute une ville va au même reducer ;
2. le **tri** suit l'ordre naturel de la clé composite : ville croissante, montant décroissant ;
3. le **comparateur de regroupement** ne regarde que la ville : un seul appel à `reduce()` par ville, qui garde les N premiers.
""", title="Étape 3"),

code("sh", f"""
hdfs dfs -rm -r -f -skipTrash {Z}/top
yarn jar {JAR} fr.orsys.hdd.tp7.TopClientsParVille -D hdd.top=3 -D mapreduce.job.reduces=2 \\
     {Z}/jointure {Z}/top 2>&1 | tee {W}/top.log | grep -E 'HDD_|ERROR|Exception'
hdfs dfs -ls {Z}/top
echo "--- chaque fichier part-r-* contient des villes entières, triées"
hdfs dfs -cat {Z}/top/part-r-00000 2>&1 | head -9
""", title="3.1 Top 3 par ville (2 reducers)"),

md("""
**Questions**

1. Pourquoi `PanierMoyen` doit-il déclarer `setMapOutputValueClass` en plus de `setOutputValueClass` ?
2. Dans la jointure, pourquoi le reducer ne peut-il pas supposer que la valeur `C|…` arrive en premier ? Comment le garantir (tri secondaire) ?
3. Quand préférer une jointure **côté map** (cache distribué) ? Quel est l'équivalent dans Hive et Spark ?
4. Que se passerait-il au tri secondaire avec le partitionneur par défaut (hachage de la clé entière) ?
""", title="Questions"),

md("""
**Réponses**

1. Le type intermédiaire (`SommeNombreWritable`) diffère du type de sortie (`Text`) : sans la déclaration, Hadoop suppose qu'ils sont identiques et échoue au shuffle (*Type mismatch in value from map*).
2. L'ordre des valeurs d'une clé n'est pas garanti. Pour l'imposer : clé composite (id, étiquette) avec C < V, partitionneur et regroupement sur l'id — le reducer peut alors « streamer » les commandes sans les garder en mémoire.
3. Quand une table tient en mémoire (clients, référentiels) : elle est envoyée à chaque map (`job.addCacheFile`) et chargée dans `setup()`, sans shuffle. Hive : *map join* ; Spark : *broadcast join*.
4. Les clés d'une même ville (montants différents) partiraient vers des reducers différents : chaque reducer produirait son propre « top 3 » partiel, faux.
""", title="Réponses", only="corrige"),

md("""
### Contrôle des critères de réussite
""", title="Contrôle"),

code("sh", f"""
ok () {{ printf "  [ OK ] %s\\n" "$1"; }}; ko () {{ printf "  [ KO ] %s\\n" "$1"; }}
A=/opt/data/hdd/attendus_optionnels.json
j=$(hdfs dfs -cat {Z}/panier_juste/part-r-* 2>/dev/null | sort); a=$(hdfs dfs -cat {Z}/panier_aucun/part-r-* 2>/dev/null | sort)
[ -n "$j" ] && [ "$j" = "$a" ] && ok "panier moyen identique avec et sans combiner" || ko "combiner juste (étape 1)"
attendu=$(python3 -c "import json; d=json.load(open('$A'))['tp7']['commandes']['panier_moyen_par_mois']['2026-01']; print('%.2f;%d' % (d['panier_moyen'], d['nb_commandes']))")
echo "$j" | grep -q "^2026-01;$attendu$" && ok "janvier 2026 : $attendu (panier moyen ; commandes)" || ko "panier moyen de janvier ($attendu attendu)"
f=$(hdfs dfs -cat {Z}/panier_faux/part-r-* 2>/dev/null | sort)
[ -n "$f" ] && [ "$f" != "$j" ] && ok "le combiner « moyenne » donne un résultat différent (faux)" || ko "combiner faux (étape 1)"
lit() {{ python3 -c "import json; print(json.load(open('$A'))['tp7']['jointure']['$1'])"; }}
grep -q "joints=$(lit clients_joints) sans_commande=$(lit clients_sans_commande) orphelines=$(lit commandes_orphelines)" {W}/jointure.log 2>/dev/null \\
  && ok "jointure : $(lit clients_joints) clients joints, $(lit commandes_orphelines) commandes orphelines" || ko "jointure (étape 2) : $(grep JOINTURE {W}/jointure.log 2>/dev/null)"
[ "$(hdfs dfs -ls {Z}/top 2>/dev/null | grep -c part-r-)" = 2 ] && ok "tri secondaire sur 2 reducers" || ko "2 reducers (étape 3)"
python3 - <<'EOF'
import json, subprocess
att = json.load(open("/opt/data/hdd/attendus_optionnels.json"))["tp7"]["top3_par_ville"]
lignes = subprocess.run(["hdfs", "dfs", "-cat", "{Z}/top/part-r-*"], capture_output=True, text=True).stdout.splitlines()
top = {{}}
for l in lignes:
    champs = l.split(";")
    if len(champs) == 4:                 # ignore d'éventuels messages du client HDFS
        top.setdefault(champs[0], []).append(float(champs[3]))
ok = len(top) == len(att) and all(top[v] == [x["montant_total"] for x in att[v]] for v in att)
print("  [ OK ]" if ok else "  [ KO ]", f"top 3 de {{len(top)}} villes, montants décroissants conformes" if ok else "top 3 par ville (étape 3)")
EOF
""", title="Contrôle automatique"),
]
