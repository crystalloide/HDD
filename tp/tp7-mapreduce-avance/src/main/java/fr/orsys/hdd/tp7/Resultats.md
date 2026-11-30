# `Resultats.java` — explication ligne à ligne

**Fichier source** : `tp/tp7-mapreduce-avance/src/main/java/fr/orsys/hdd/tp7/Resultats.java`  
**En bref** : Copie, dans le paquetage `tp7`, de la classe utilitaire du TP1 : affiche l'identifiant, l'état et les compteurs principaux d'un job sous forme de lignes `HDD_…` faciles à filtrer.

## Rôle du programme

Appelée par tous les drivers du TP7 (`PanierMoyen`, `JointureClientsCommandes`, `TopClientsParVille`) après `waitForCompletion`. Les lignes commencent par `HDD_` : les notebooks Zeppelin les extraient pour comparer les exécutions (par exemple combiner juste, faux ou absent dans `PanierMoyen`).

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp7;` | Déclare le paquetage `fr.orsys.hdd.tp7`. |
| 3 | `import java.io.IOException;` | Importe `IOException`, que peut lever la lecture de l'état ou des compteurs. |
| 5 | `import org.apache.hadoop.mapreduce.Counters;` | Importe `Counters`. |
| 6 | `import org.apache.hadoop.mapreduce.Job;` | Importe `Job`. |
| 7 | `import org.apache.hadoop.mapreduce.TaskCounter;` | Importe `TaskCounter`, l'énumération des compteurs intégrés à MapReduce (enregistrements lus/écrits par phase). |
| 9 | `/** Affiche l'identifiant du job et les compteurs utiles au TP (lignes greppables). */` | Javadoc : rôle de la classe et format « greppable ». |
| 10 | `final class Resultats {` | Déclare la classe `Resultats` : `final` (pas d'héritage) et sans `public` (visible seulement dans le paquetage `tp7`). |
| 12 | `private Resultats() { }` | Constructeur privé : la classe ne s'instancie pas, elle ne contient qu'une méthode statique. |
| 14 | `static void afficher(Job job) throws IOException, InterruptedException {` | Méthode statique `afficher`, de visibilité paquetage, qui reçoit le job terminé. |
| 15 | `System.out.println("HDD_JOB_ID=" + job.getJobID());` | Affiche l'identifiant du job (`job_…`), utile pour le retrouver dans YARN ou le JobHistory. |
| 16 | `System.out.println("HDD_ETAT=" + job.getJobState());` | Affiche l'état final (`SUCCEEDED`, `FAILED`, `KILLED`…). |
| 17 | `Counters c = job.getCounters();` | Récupère les compteurs. |
| 18 | `if (c == null) {` | S'ils sont indisponibles… |
| 19 | `return;` | … on s'arrête là. |
| 20 | `}` | Fin du `if`. |
| 21 | `System.out.printf("HDD_COMPTEURS map_in=%d map_out=%d combine_in=%d combine_out=%d reduce_in=%d reduce_out=%d%n",` | Affiche sur une seule ligne six compteurs nommés (`%d` = entier long, `%n` = fin de ligne)… |
| 22 | `c.findCounter(TaskCounter.MAP_INPUT_RECORDS).getValue(),` | … enregistrements lus par les maps… |
| 23 | `c.findCounter(TaskCounter.MAP_OUTPUT_RECORDS).getValue(),` | … enregistrements émis par les maps… |
| 24 | `c.findCounter(TaskCounter.COMBINE_INPUT_RECORDS).getValue(),` | … enregistrements entrés dans le combiner (0 sans combiner)… |
| 25 | `c.findCounter(TaskCounter.COMBINE_OUTPUT_RECORDS).getValue(),` | … enregistrements sortis du combiner… |
| 26 | `c.findCounter(TaskCounter.REDUCE_INPUT_RECORDS).getValue(),` | … enregistrements reçus par les reducers… |
| 27 | `c.findCounter(TaskCounter.REDUCE_OUTPUT_RECORDS).getValue());` | … enregistrements écrits par les reducers. |
| 28 | `}` | Fin de `afficher`. |
| 29 | `}` | Fin de la classe. |

## À retenir

- Les compteurs `TaskCounter` permettent de **mesurer** l'effet d'un combiner : comparer `combine_in`/`combine_out` et `reduce_in`.
- Un préfixe fixe (`HDD_`) rend la sortie exploitable automatiquement.
