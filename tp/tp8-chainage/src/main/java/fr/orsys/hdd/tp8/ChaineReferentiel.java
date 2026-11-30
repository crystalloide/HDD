package fr.orsys.hdd.tp8;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.conf.Configured;
import org.apache.hadoop.fs.FileSystem;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.DoubleWritable;
import org.apache.hadoop.io.IntWritable;
import org.apache.hadoop.io.NullWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.jobcontrol.ControlledJob;
import org.apache.hadoop.mapreduce.lib.jobcontrol.JobControl;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import org.apache.hadoop.mapreduce.lib.output.MultipleOutputs;
import org.apache.hadoop.mapreduce.lib.output.TextOutputFormat;
import org.apache.hadoop.util.Tool;
import org.apache.hadoop.util.ToolRunner;

import fr.orsys.hdd.tp1.CaParVille;
import fr.orsys.hdd.tp1.ClientsMapper;
import fr.orsys.hdd.tp1.ClientsReducer;
import fr.orsys.hdd.tp1.CollecteMapper;

/**
 * Enchaîne les trois jobs du TP1 en un graphe (DAG) piloté par JobControl :
 *
 *                       +--> clients_par_ville  (ClientsMapper / ClientsReducer)
 *   collecte (map seul) +
 *                       +--> ca_par_ville       (CaParVille.CaMapper / SommeReducer)
 *
 *   yarn jar chaine.jar fr.orsys.hdd.tp8.ChaineReferentiel [-D hdd.forcer=true] <brut> <base_sortie>
 *
 * Sorties : <base_sortie>/clean, <base_sortie>/villes, <base_sortie>/ca_villes.
 * Idempotence : une étape dont la sortie contient déjà _SUCCESS n'est pas relancée
 * (sauf -D hdd.forcer=true) ; une sortie incomplète (sans _SUCCESS) est effacée puis refaite.
 */
public class ChaineReferentiel extends Configured implements Tool {

  /** Nom de la sortie nommée des rejets : même valeur que CollecteClients.SORTIE_REJETS (TP1). */
  static final String SORTIE_REJETS = "rejets";

  private FileSystem fs;
  private boolean forcer;
  private final Map<String, String> etats = new LinkedHashMap<>();

  /** Vrai si l'étape est déjà faite (sortie validée par _SUCCESS). */
  private boolean dejaFait(Path sortie) throws Exception {
    if (!forcer && fs.exists(new Path(sortie, "_SUCCESS"))) {
      return true;
    }
    if (fs.exists(sortie)) {
      fs.delete(sortie, true);          // sortie partielle ou forcée : on repart de zéro
    }
    return false;
  }

  private Job collecte(Path brut, Path sortie) throws Exception {
    Job job = Job.getInstance(new Configuration(getConf()), "chaine-1-collecte");
    job.setJarByClass(ChaineReferentiel.class);
    job.setMapperClass(CollecteMapper.class);
    job.setNumReduceTasks(0);
    job.setOutputKeyClass(NullWritable.class);
    job.setOutputValueClass(Text.class);
    MultipleOutputs.addNamedOutput(job, SORTIE_REJETS, TextOutputFormat.class, NullWritable.class, Text.class);
    FileInputFormat.addInputPath(job, brut);
    FileOutputFormat.setOutputPath(job, sortie);
    return job;
  }

  private Job clientsParVille(Path propres, Path sortie) throws Exception {
    Configuration conf = new Configuration(getConf());
    conf.set("mapreduce.output.textoutputformat.separator", ";");
    Job job = Job.getInstance(conf, "chaine-2a-clients-par-ville");
    job.setJarByClass(ChaineReferentiel.class);
    job.setMapperClass(ClientsMapper.class);
    job.setCombinerClass(ClientsReducer.class);
    job.setReducerClass(ClientsReducer.class);
    job.setOutputKeyClass(Text.class);
    job.setOutputValueClass(IntWritable.class);
    FileInputFormat.addInputPath(job, new Path(propres, "part-*"));   // pas les rejets-m-*
    FileOutputFormat.setOutputPath(job, sortie);
    return job;
  }

  private Job caParVille(Path propres, Path sortie) throws Exception {
    Configuration conf = new Configuration(getConf());
    conf.set("mapreduce.output.textoutputformat.separator", ";");
    Job job = Job.getInstance(conf, "chaine-2b-ca-par-ville");
    job.setJarByClass(ChaineReferentiel.class);
    job.setMapperClass(CaParVille.CaMapper.class);
    job.setCombinerClass(CaParVille.SommeReducer.class);
    job.setReducerClass(CaParVille.SommeReducer.class);
    job.setOutputKeyClass(Text.class);
    job.setOutputValueClass(DoubleWritable.class);
    FileInputFormat.addInputPath(job, new Path(propres, "part-*"));
    FileOutputFormat.setOutputPath(job, sortie);
    return job;
  }

  @Override
  public int run(String[] args) throws Exception {
    if (args.length != 2) {
      System.err.println("Usage : ChaineReferentiel [-D hdd.forcer=true] <brut> <base_sortie>");
      return 2;
    }
    Path brut = new Path(args[0]);
    Path base = new Path(args[1]);
    Path propres = new Path(base, "clean");
    Path villes = new Path(base, "villes");
    Path ca = new Path(base, "ca_villes");
    fs = base.getFileSystem(getConf());
    forcer = getConf().getBoolean("hdd.forcer", false);

    JobControl chaine = new JobControl("chaine-referentiel");
    List<ControlledJob> lances = new ArrayList<>();

    // 1. collecte : racine du graphe
    ControlledJob cCollecte = null;
    if (dejaFait(propres)) {
      etats.put("collecte", "DEJA_FAIT");
    } else {
      cCollecte = new ControlledJob(collecte(brut, propres), null);
      chaine.addJob(cCollecte);
      lances.add(cCollecte);
    }

    // 2a et 2b : dépendent de la collecte, indépendants entre eux (exécutés en parallèle)
    ControlledJob cVilles = null;
    if (dejaFait(villes)) {
      etats.put("clients_par_ville", "DEJA_FAIT");
    } else {
      cVilles = new ControlledJob(clientsParVille(propres, villes), null);
      if (cCollecte != null) {
        cVilles.addDependingJob(cCollecte);
      }
      chaine.addJob(cVilles);
      lances.add(cVilles);
    }
    ControlledJob cCa = null;
    if (dejaFait(ca)) {
      etats.put("ca_par_ville", "DEJA_FAIT");
    } else {
      cCa = new ControlledJob(caParVille(propres, ca), null);
      if (cCollecte != null) {
        cCa.addDependingJob(cCollecte);
      }
      chaine.addJob(cCa);
      lances.add(cCa);
    }

    if (lances.isEmpty()) {
      System.out.println("Rien a faire : toutes les etapes sont deja faites (-D hdd.forcer=true pour tout refaire).");
    } else {
      Thread t = new Thread(chaine, "jobcontrol");     // JobControl est un Runnable
      t.setDaemon(true);
      t.start();
      String avant = "";
      while (!chaine.allFinished()) {
        String maintenant = "en attente=" + chaine.getWaitingJobList().size()
            + " prets=" + chaine.getReadyJobsList().size()
            + " en cours=" + chaine.getRunningJobList().size()
            + " reussis=" + chaine.getSuccessfulJobList().size();
        if (!maintenant.equals(avant)) {
          System.out.println("JOBCONTROL " + maintenant);
          avant = maintenant;
        }
        Thread.sleep(1000);
      }
      chaine.stop();
    }
    if (cCollecte != null) {
      etats.put("collecte", cCollecte.getJobState().toString());
    }
    if (cVilles != null) {
      etats.put("clients_par_ville", cVilles.getJobState().toString());
    }
    if (cCa != null) {
      etats.put("ca_par_ville", cCa.getJobState().toString());
    }
    boolean ok = true;
    for (Map.Entry<String, String> e : etats.entrySet()) {
      System.out.println("HDD_ETAPE " + e.getKey() + "=" + e.getValue());
      ok &= e.getValue().equals("SUCCESS") || e.getValue().equals("DEJA_FAIT");
    }
    for (ControlledJob j : chaine.getFailedJobList()) {
      System.out.println("HDD_ECHEC " + j.getJobName() + " : " + j.getMessage());
    }
    System.out.println("HDD_CHAINE=" + (ok ? "OK" : "ECHEC"));
    return ok ? 0 : 1;
  }

  public static void main(String[] args) throws Exception {
    System.exit(ToolRunner.run(new ChaineReferentiel(), args));
  }
}
