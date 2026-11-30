# `ChaineReferentiel.java` — explication ligne à ligne

**Fichier source** : `tp/tp8-chainage/src/main/java/fr/orsys/hdd/tp8/ChaineReferentiel.java`  
**En bref** : Enchaîne les trois jobs du TP1 sous forme de graphe (DAG) piloté par `JobControl`, avec des étapes idempotentes (sortie `_SUCCESS` = étape déjà faite).

## Rôle du programme

Le graphe exécuté :

```
                      +--> clients_par_ville  (ClientsMapper / ClientsReducer)
  collecte (map seul) +
                      +--> ca_par_ville       (CaParVille.CaMapper / SommeReducer)
```

- la **collecte** est la racine du graphe ;
- les deux agrégations dépendent de la collecte mais pas l'une de l'autre : `JobControl` les lance **en parallèle** dès que la collecte a réussi.

**Idempotence** : une étape dont la sortie contient déjà le marqueur `_SUCCESS` n'est pas relancée (sauf avec `-D hdd.forcer=true`) ; une sortie incomplète (sans `_SUCCESS`) est effacée puis refaite. Relancer la chaîne après un échec ne refait donc que ce qui manque.

Les classes du TP1 sont réutilisées telles quelles : le `pom.xml` du TP8 ajoute les sources de `tp1-mapreduce` à la compilation (plugin `build-helper-maven-plugin`).

Lancement : `yarn jar chaine.jar fr.orsys.hdd.tp8.ChaineReferentiel [-D hdd.forcer=true] <brut> <base_sortie>` — sorties dans `<base_sortie>/clean`, `<base_sortie>/villes` et `<base_sortie>/ca_villes`.

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp8;` | Déclare le paquetage `fr.orsys.hdd.tp8`. |
| 3 | `import java.util.ArrayList;` | Importe `ArrayList`. |
| 4 | `import java.util.LinkedHashMap;` | Importe `LinkedHashMap`, une `Map` qui conserve l'ordre d'insertion (pour un affichage stable des étapes). |
| 5 | `import java.util.List;` | Importe `List`. |
| 6 | `import java.util.Map;` | Importe `Map`. |
| 8 | `import org.apache.hadoop.conf.Configuration;` | Importe `Configuration`. |
| 9 | `import org.apache.hadoop.conf.Configured;` | Importe `Configured`. |
| 10 | `import org.apache.hadoop.fs.FileSystem;` | Importe `FileSystem` (tests d'existence et suppression des sorties). |
| 11 | `import org.apache.hadoop.fs.Path;` | Importe `Path`. |
| 12 | `import org.apache.hadoop.io.DoubleWritable;` | Importe `DoubleWritable` (sortie du job CA par ville). |
| 13 | `import org.apache.hadoop.io.IntWritable;` | Importe `IntWritable` (sortie du job clients par ville). |
| 14 | `import org.apache.hadoop.io.NullWritable;` | Importe `NullWritable` (clé de sortie de la collecte). |
| 15 | `import org.apache.hadoop.io.Text;` | Importe `Text`. |
| 16 | `import org.apache.hadoop.mapreduce.Job;` | Importe `Job`. |
| 17 | `import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;` | Importe `FileInputFormat`. |
| 18 | `import org.apache.hadoop.mapreduce.lib.jobcontrol.ControlledJob;` | Importe `ControlledJob`, un job enveloppé avec sa liste de dépendances et son état. |
| 19 | `import org.apache.hadoop.mapreduce.lib.jobcontrol.JobControl;` | Importe `JobControl`, l'ordonnanceur qui soumet les `ControlledJob` dans l'ordre imposé par leurs dépendances. |
| 20 | `import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;` | Importe `FileOutputFormat`. |
| 21 | `import org.apache.hadoop.mapreduce.lib.output.MultipleOutputs;` | Importe `MultipleOutputs` (sortie nommée des rejets de la collecte). |
| 22 | `import org.apache.hadoop.mapreduce.lib.output.TextOutputFormat;` | Importe `TextOutputFormat`. |
| 23 | `import org.apache.hadoop.util.Tool;` | Importe `Tool`. |
| 24 | `import org.apache.hadoop.util.ToolRunner;` | Importe `ToolRunner`. |
| 26 | `import fr.orsys.hdd.tp1.CaParVille;` | Importe `CaParVille` du TP1 (ses classes internes `CaMapper` et `SommeReducer`). |
| 27 | `import fr.orsys.hdd.tp1.ClientsMapper;` | Importe `ClientsMapper` du TP1. |
| 28 | `import fr.orsys.hdd.tp1.ClientsReducer;` | Importe `ClientsReducer` du TP1. |
| 29 | `import fr.orsys.hdd.tp1.CollecteMapper;` | Importe `CollecteMapper` du TP1. |
| 31–43 | `/**`<br>`* Enchaîne les trois jobs du TP1 en un graphe (DAG) piloté par JobControl :`<br>`*`<br>`*                       +--> clients_par_ville  (ClientsMapper / ClientsReducer)`<br>`*   collecte (map seul) +`<br>`*                       +--> ca_par_ville       (CaParVille.CaMapper / SommeReducer)`<br>`*`<br>`*   yarn jar chaine.jar fr.orsys.hdd.tp8.ChaineReferentiel [-D hdd.forcer=true] <brut> <base_sortie>`<br>`*`<br>`* Sorties : <base_sortie>/clean, <base_sortie>/villes, <base_sortie>/ca_villes.`<br>`* Idempotence : une étape dont la sortie contient déjà _SUCCESS n'est pas relancée`<br>`* (sauf -D hdd.forcer=true) ; une sortie incomplète (sans _SUCCESS) est effacée puis refaite.`<br>`*/` | Javadoc : schéma du graphe des trois jobs, ligne de lancement, répertoires de sortie, et règles d'idempotence (`_SUCCESS`, option `hdd.forcer`, effacement des sorties incomplètes). |
| 44 | `public class ChaineReferentiel extends Configured implements Tool {` | Déclare le driver `ChaineReferentiel` (`extends Configured implements Tool`). |
| 46 | `/** Nom de la sortie nommée des rejets : même valeur que CollecteClients.SORTIE_REJETS (TP1). */` | Javadoc : nom de la sortie nommée des rejets, identique à celui du TP1. |
| 47 | `static final String SORTIE_REJETS = "rejets";` | Constante `SORTIE_REJETS` = `"rejets"` (doit correspondre à la valeur utilisée par `CollecteMapper`). |
| 49 | `private FileSystem fs;` | Champ : système de fichiers des sorties, initialisé dans `run`. |
| 50 | `private boolean forcer;` | Champ : option « tout refaire ». |
| 51 | `private final Map<String, String> etats = new LinkedHashMap<>();` | Champ : état final de chaque étape (`DEJA_FAIT`, `SUCCESS`, `FAILED`…), dans l'ordre d'insertion. |
| 53 | `/** Vrai si l'étape est déjà faite (sortie validée par _SUCCESS). */` | Javadoc de `dejaFait` : vrai si l'étape est déjà faite (sortie validée par `_SUCCESS`). |
| 54 | `private boolean dejaFait(Path sortie) throws Exception {` | Méthode privée qui décide si une étape doit être (re)lancée. |
| 55 | `if (!forcer && fs.exists(new Path(sortie, "_SUCCESS"))) {` | Si on ne force pas et que le fichier `<sortie>/_SUCCESS` existe (Hadoop l'écrit à la fin d'un job réussi)… |
| 56 | `return true;` | … l'étape est considérée comme faite. |
| 57 | `}` | Fin du `if`. |
| 58 | `if (fs.exists(sortie)) {` | Sinon, si le répertoire de sortie existe quand même (sortie partielle, ou option `forcer`)… |
| 59 | `fs.delete(sortie, true);          // sortie partielle ou forcée : on repart de zéro` | … on le supprime récursivement (`true`) pour repartir de zéro : un job MapReduce refuse un répertoire de sortie existant. |
| 60 | `}` | Fin du `if`. |
| 61 | `return false;` | L'étape est à faire. |
| 62 | `}` | Fin de `dejaFait`. |
| 64 | `private Job collecte(Path brut, Path sortie) throws Exception {` | Méthode qui construit (sans le lancer) le job de **collecte**. |
| 65 | `Job job = Job.getInstance(new Configuration(getConf()), "chaine-1-collecte");` | Crée le job sur une **copie** de la configuration (`new Configuration(getConf())`), pour que les réglages d'un job ne déteignent pas sur les autres. |
| 66 | `job.setJarByClass(ChaineReferentiel.class);` | Désigne le jar (celui de `ChaineReferentiel`, qui contient aussi les classes du TP1). |
| 67 | `job.setMapperClass(CollecteMapper.class);` | Mapper de collecte du TP1. |
| 68 | `job.setNumReduceTasks(0);` | Job « map seul ». |
| 69 | `job.setOutputKeyClass(NullWritable.class);` | Clé de sortie vide. |
| 70 | `job.setOutputValueClass(Text.class);` | Valeur de sortie : la ligne nettoyée. |
| 71 | `MultipleOutputs.addNamedOutput(job, SORTIE_REJETS, TextOutputFormat.class, NullWritable.class, Text.class);` | Déclare la sortie nommée `rejets` (comme `CollecteClients` au TP1). |
| 72 | `FileInputFormat.addInputPath(job, brut);` | Chemin d'entrée : les fichiers bruts. |
| 73 | `FileOutputFormat.setOutputPath(job, sortie);` | Répertoire de sortie : `<base>/clean`. |
| 74 | `return job;` | Renvoie le job configuré. |
| 75 | `}` | Fin de `collecte`. |
| 77 | `private Job clientsParVille(Path propres, Path sortie) throws Exception {` | Méthode qui construit le job **clients par ville**. |
| 78 | `Configuration conf = new Configuration(getConf());` | Copie de la configuration… |
| 79 | `conf.set("mapreduce.output.textoutputformat.separator", ";");` | … avec le séparateur clé/valeur `;` pour la sortie texte. |
| 80 | `Job job = Job.getInstance(conf, "chaine-2a-clients-par-ville");` | Crée le job `chaine-2a-clients-par-ville`. |
| 81 | `job.setJarByClass(ChaineReferentiel.class);` | Désigne le jar. |
| 82 | `job.setMapperClass(ClientsMapper.class);` | Mapper du TP1. |
| 83 | `job.setCombinerClass(ClientsReducer.class);` | Combiner = le reducer du TP1 (somme). |
| 84 | `job.setReducerClass(ClientsReducer.class);` | Reducer du TP1. |
| 85 | `job.setOutputKeyClass(Text.class);` | Type des clés de sortie. |
| 86 | `job.setOutputValueClass(IntWritable.class);` | Type des valeurs de sortie. |
| 87 | `FileInputFormat.addInputPath(job, new Path(propres, "part-*"));   // pas les rejets-m-*` | Entrée : uniquement les fichiers `part-*` de la collecte, pas les `rejets-m-*` (le commentaire le précise). |
| 88 | `FileOutputFormat.setOutputPath(job, sortie);` | Répertoire de sortie : `<base>/villes`. |
| 89 | `return job;` | Renvoie le job. |
| 90 | `}` | Fin de `clientsParVille`. |
| 92 | `private Job caParVille(Path propres, Path sortie) throws Exception {` | Méthode qui construit le job **CA par ville**. |
| 93 | `Configuration conf = new Configuration(getConf());` | Copie de la configuration… |
| 94 | `conf.set("mapreduce.output.textoutputformat.separator", ";");` | … avec le séparateur `;`. |
| 95 | `Job job = Job.getInstance(conf, "chaine-2b-ca-par-ville");` | Crée le job `chaine-2b-ca-par-ville`. |
| 96 | `job.setJarByClass(ChaineReferentiel.class);` | Désigne le jar. |
| 97 | `job.setMapperClass(CaParVille.CaMapper.class);` | Mapper interne `CaMapper` de la classe `CaParVille` du TP1 (syntaxe `Englobante.Interne.class`). |
| 98 | `job.setCombinerClass(CaParVille.SommeReducer.class);` | Combiner : `SommeReducer` du TP1. |
| 99 | `job.setReducerClass(CaParVille.SommeReducer.class);` | Reducer : `SommeReducer`. |
| 100 | `job.setOutputKeyClass(Text.class);` | Type des clés de sortie. |
| 101 | `job.setOutputValueClass(DoubleWritable.class);` | Type des valeurs de sortie. |
| 102 | `FileInputFormat.addInputPath(job, new Path(propres, "part-*"));` | Entrée : les fichiers `part-*` de la collecte. |
| 103 | `FileOutputFormat.setOutputPath(job, sortie);` | Répertoire de sortie : `<base>/ca_villes`. |
| 104 | `return job;` | Renvoie le job. |
| 105 | `}` | Fin de `caParVille`. |
| 107 | `@Override` | Redéfinition de `run`. |
| 108 | `public int run(String[] args) throws Exception {` | Méthode principale du driver. |
| 109 | `if (args.length != 2) {` | Deux arguments attendus : fichiers bruts et répertoire de base des sorties… |
| 110 | `System.err.println("Usage : ChaineReferentiel [-D hdd.forcer=true] <brut> <base_sortie>");` | … sinon affiche l'usage… |
| 111 | `return 2;` | … et renvoie 2. |
| 112 | `}` | Fin du `if`. |
| 113 | `Path brut = new Path(args[0]);` | Chemin des fichiers bruts. |
| 114 | `Path base = new Path(args[1]);` | Répertoire de base des sorties. |
| 115 | `Path propres = new Path(base, "clean");` | Sortie de la collecte : `<base>/clean`. |
| 116 | `Path villes = new Path(base, "villes");` | Sortie des clients par ville : `<base>/villes`. |
| 117 | `Path ca = new Path(base, "ca_villes");` | Sortie du CA par ville : `<base>/ca_villes`. |
| 118 | `fs = base.getFileSystem(getConf());` | Récupère le système de fichiers des sorties. |
| 119 | `forcer = getConf().getBoolean("hdd.forcer", false);` | Lit l'option `hdd.forcer` (faux par défaut). |
| 121 | `JobControl chaine = new JobControl("chaine-referentiel");` | Crée l'ordonnanceur `JobControl`, nommé `chaine-referentiel`. |
| 122 | `List<ControlledJob> lances = new ArrayList<>();` | Liste des étapes réellement lancées. |
| 124 | `// 1. collecte : racine du graphe` | Commentaire : étape 1, racine du graphe. |
| 125 | `ControlledJob cCollecte = null;` | Référence vers l'étape de collecte ; reste `null` si elle est déjà faite. |
| 126 | `if (dejaFait(propres)) {` | Si la collecte est déjà faite… |
| 127 | `etats.put("collecte", "DEJA_FAIT");` | … on note `DEJA_FAIT`. |
| 128 | `} else {` | Sinon… |
| 129 | `cCollecte = new ControlledJob(collecte(brut, propres), null);` | … on enveloppe le job dans un `ControlledJob` sans dépendance (`null`)… |
| 130 | `chaine.addJob(cCollecte);` | … on l'ajoute à l'ordonnanceur… |
| 131 | `lances.add(cCollecte);` | … et à la liste des étapes lancées. |
| 132 | `}` | Fin du `if`/`else`. |
| 134 | `// 2a et 2b : dépendent de la collecte, indépendants entre eux (exécutés en parallèle)` | Commentaire : étapes 2a et 2b, dépendantes de la collecte mais indépendantes entre elles, donc exécutées en parallèle. |
| 135 | `ControlledJob cVilles = null;` | Référence vers l'étape « clients par ville ». |
| 136 | `if (dejaFait(villes)) {` | Si elle est déjà faite… |
| 137 | `etats.put("clients_par_ville", "DEJA_FAIT");` | … on note `DEJA_FAIT`. |
| 138 | `} else {` | Sinon… |
| 139 | `cVilles = new ControlledJob(clientsParVille(propres, villes), null);` | … on crée le `ControlledJob`… |
| 140 | `if (cCollecte != null) {` | … et, si la collecte est relancée dans cette exécution… |
| 141 | `cVilles.addDependingJob(cCollecte);` | … on déclare la dépendance : ce job attendra la réussite de la collecte. |
| 142 | `}` | Fin du `if`. |
| 143 | `chaine.addJob(cVilles);` | Ajout à l'ordonnanceur. |
| 144 | `lances.add(cVilles);` | Ajout à la liste des étapes lancées. |
| 145 | `}` | Fin du `if`/`else`. |
| 146 | `ControlledJob cCa = null;` | Référence vers l'étape « CA par ville ». |
| 147 | `if (dejaFait(ca)) {` | Si elle est déjà faite… |
| 148 | `etats.put("ca_par_ville", "DEJA_FAIT");` | … on note `DEJA_FAIT`. |
| 149 | `} else {` | Sinon… |
| 150 | `cCa = new ControlledJob(caParVille(propres, ca), null);` | … on crée le `ControlledJob`… |
| 151 | `if (cCollecte != null) {` | … et, si la collecte est relancée… |
| 152 | `cCa.addDependingJob(cCollecte);` | … on déclare la même dépendance. |
| 153 | `}` | Fin du `if`. |
| 154 | `chaine.addJob(cCa);` | Ajout à l'ordonnanceur. |
| 155 | `lances.add(cCa);` | Ajout à la liste des étapes lancées. |
| 156 | `}` | Fin du `if`/`else`. |
| 158 | `if (lances.isEmpty()) {` | Si aucune étape n'est à lancer… |
| 159 | `System.out.println("Rien a faire : toutes les etapes sont deja faites (-D hdd.forcer=true pour tout refaire).");` | … on l'indique (et comment tout refaire). |
| 160 | `} else {` | Sinon… |
| 161 | `Thread t = new Thread(chaine, "jobcontrol");     // JobControl est un Runnable` | … on exécute `JobControl` dans un thread dédié (il implémente `Runnable`, comme le rappelle le commentaire). |
| 162 | `t.setDaemon(true);` | Thread « démon » : il n'empêchera pas la JVM de s'arrêter à la fin du programme. |
| 163 | `t.start();` | Démarre l'ordonnanceur : il soumet à YARN les jobs dont les dépendances sont satisfaites. |
| 164 | `String avant = "";` | Dernier état affiché (pour n'afficher que les changements). |
| 165 | `while (!chaine.allFinished()) {` | Tant que tous les jobs ne sont pas terminés (réussis ou en échec)… |
| 166 | `String maintenant = "en attente=" + chaine.getWaitingJobList().size()` | … construit un résumé : jobs en attente de leurs dépendances… |
| 167 | `+ " prets=" + chaine.getReadyJobsList().size()` | … prêts à être soumis… |
| 168 | `+ " en cours=" + chaine.getRunningJobList().size()` | … en cours d'exécution… |
| 169 | `+ " reussis=" + chaine.getSuccessfulJobList().size();` | … et réussis. |
| 170 | `if (!maintenant.equals(avant)) {` | Si le résumé a changé depuis le dernier affichage… |
| 171 | `System.out.println("JOBCONTROL " + maintenant);` | … on l'affiche (`JOBCONTROL …`)… |
| 172 | `avant = maintenant;` | … et on le mémorise. |
| 173 | `}` | Fin du `if`. |
| 174 | `Thread.sleep(1000);` | Attend une seconde avant de réinterroger l'ordonnanceur. |
| 175 | `}` | Fin de la boucle. |
| 176 | `chaine.stop();` | Arrête la boucle interne de `JobControl`. |
| 177 | `}` | Fin du `if`/`else`. |
| 178 | `if (cCollecte != null) {` | Si la collecte a été lancée… |
| 179 | `etats.put("collecte", cCollecte.getJobState().toString());` | … on enregistre son état final (`SUCCESS`, `FAILED`…). |
| 180 | `}` | Fin du `if`. |
| 181 | `if (cVilles != null) {` | Idem pour « clients par ville »… |
| 182 | `etats.put("clients_par_ville", cVilles.getJobState().toString());` | … son état (`DEPENDENT_FAILED` si la collecte a échoué). |
| 183 | `}` | Fin du `if`. |
| 184 | `if (cCa != null) {` | Idem pour « CA par ville »… |
| 185 | `etats.put("ca_par_ville", cCa.getJobState().toString());` | … son état. |
| 186 | `}` | Fin du `if`. |
| 187 | `boolean ok = true;` | Résultat global, vrai au départ. |
| 188 | `for (Map.Entry<String, String> e : etats.entrySet()) {` | Parcourt les étapes dans l'ordre d'insertion. |
| 189 | `System.out.println("HDD_ETAPE " + e.getKey() + "=" + e.getValue());` | Affiche `HDD_ETAPE nom=état`. |
| 190 | `ok &= e.getValue().equals("SUCCESS") \|\| e.getValue().equals("DEJA_FAIT");` | `ok &= …` : `ok` reste vrai seulement si chaque étape est `SUCCESS` ou `DEJA_FAIT`. |
| 191 | `}` | Fin de la boucle. |
| 192 | `for (ControlledJob j : chaine.getFailedJobList()) {` | Parcourt les jobs en échec… |
| 193 | `System.out.println("HDD_ECHEC " + j.getJobName() + " : " + j.getMessage());` | … et affiche leur nom et le message d'erreur. |
| 194 | `}` | Fin de la boucle. |
| 195 | `System.out.println("HDD_CHAINE=" + (ok ? "OK" : "ECHEC"));` | Affiche le bilan global `HDD_CHAINE=OK` ou `ECHEC`. |
| 196 | `return ok ? 0 : 1;` | Code de sortie : 0 si tout est bon, 1 sinon (utile pour un ordonnanceur externe comme Airflow). |
| 197 | `}` | Fin de `run`. |
| 199 | `public static void main(String[] args) throws Exception {` | Point d'entrée Java. |
| 200 | `System.exit(ToolRunner.run(new ChaineReferentiel(), args));` | Délègue à `ToolRunner` et transmet le code de sortie. |
| 201 | `}` | Fin de `main`. |
| 202 | `}` | Fin de la classe. |

## À retenir

- `JobControl` + `ControlledJob.addDependingJob` décrivent un **graphe de jobs** ; les jobs indépendants s'exécutent en parallèle.
- `JobControl` est un `Runnable` : on le lance dans un thread et on surveille `allFinished()`.
- Le marqueur `_SUCCESS` rend chaque étape **idempotente** ; une sortie sans `_SUCCESS` est supprimée et refaite.
- Chaque job reçoit une **copie** de la configuration.
- Le code de sortie (0/1) permet d'intégrer la chaîne dans un ordonnanceur (DAG Airflow du même TP).
