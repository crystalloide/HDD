package fr.orsys.hdd.tp7;

import java.io.IOException;
import java.util.Locale;

import org.apache.hadoop.conf.Configured;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.NullWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Counters;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.MultipleInputs;
import org.apache.hadoop.mapreduce.lib.input.TextInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import org.apache.hadoop.util.Tool;
import org.apache.hadoop.util.ToolRunner;

/**
 * Jointure côté reduce entre les clients collectés au TP1 et les commandes.
 *
 *   yarn jar tp7.jar fr.orsys.hdd.tp7.JointureClientsCommandes <clients> <commandes> <sortie>
 *
 * MultipleInputs : un mapper par source, chacun ÉTIQUETTE ses enregistrements.
 *   clients   (id;nom;ville;ca;segment;canal;date)     -> (id, "C|ville")
 *   commandes (id_commande;id_client;date;montant)     -> (id_client, "V|montant")
 * Reduce (par identifiant client) : sépare les deux côtés et émet
 *   id;ville;nb_commandes;montant_total   (jointure interne)
 * Compteurs : commandes sans client connu (orphelines), clients sans commande.
 */
public class JointureClientsCommandes extends Configured implements Tool {

  public enum Jointure { CLIENTS_LUS, COMMANDES_LUES, CLIENTS_JOINTS, CLIENTS_SANS_COMMANDE, COMMANDES_ORPHELINES }

  public static class ClientsJoinMapper extends Mapper<LongWritable, Text, Text, Text> {
    private final Text id = new Text();
    private final Text etiquette = new Text();

    @Override
    protected void map(LongWritable pos, Text valeur, Context ctx)
        throws IOException, InterruptedException {
      String[] f = valeur.toString().split(";", -1);
      if (f.length != 7) {
        return;
      }
      id.set(f[0]);
      etiquette.set("C|" + f[2]);
      ctx.write(id, etiquette);
      ctx.getCounter(Jointure.CLIENTS_LUS).increment(1);
    }
  }

  public static class CommandesJoinMapper extends Mapper<LongWritable, Text, Text, Text> {
    private final Text id = new Text();
    private final Text etiquette = new Text();

    @Override
    protected void map(LongWritable pos, Text valeur, Context ctx)
        throws IOException, InterruptedException {
      String[] f = valeur.toString().split(";", -1);
      if (f.length != 4 || f[0].equals("id_commande")) {
        return;
      }
      id.set(f[1]);
      etiquette.set("V|" + f[3]);
      ctx.write(id, etiquette);
      ctx.getCounter(Jointure.COMMANDES_LUES).increment(1);
    }
  }

  public static class JointureReducer extends Reducer<Text, Text, NullWritable, Text> {
    private final Text sortie = new Text();

    @Override
    protected void reduce(Text id, Iterable<Text> valeurs, Context ctx)
        throws IOException, InterruptedException {
      String ville = null;
      long nb = 0;
      double total = 0;
      for (Text v : valeurs) {                        // l'ordre des valeurs n'est PAS garanti
        String s = v.toString();
        if (s.startsWith("C|")) {
          if (ville == null) {
            ville = s.substring(2);                   // un client peut figurer dans plusieurs canaux
          }
        } else {
          nb++;
          total += Double.parseDouble(s.substring(2));
        }
      }
      if (ville == null) {
        ctx.getCounter(Jointure.COMMANDES_ORPHELINES).increment(nb);
        return;
      }
      if (nb == 0) {
        ctx.getCounter(Jointure.CLIENTS_SANS_COMMANDE).increment(1);
        return;
      }
      ctx.getCounter(Jointure.CLIENTS_JOINTS).increment(1);
      sortie.set(String.format(Locale.ROOT, "%s;%s;%d;%.2f", id, ville, nb, total));
      ctx.write(NullWritable.get(), sortie);
    }
  }

  @Override
  public int run(String[] args) throws Exception {
    if (args.length != 3) {
      System.err.println("Usage : JointureClientsCommandes <clients> <commandes> <sortie>");
      return 2;
    }
    Job job = Job.getInstance(getConf(), "jointure-clients-commandes");
    job.setJarByClass(JointureClientsCommandes.class);
    MultipleInputs.addInputPath(job, new Path(args[0]), TextInputFormat.class, ClientsJoinMapper.class);
    MultipleInputs.addInputPath(job, new Path(args[1]), TextInputFormat.class, CommandesJoinMapper.class);
    job.setReducerClass(JointureReducer.class);
    job.setMapOutputKeyClass(Text.class);
    job.setMapOutputValueClass(Text.class);
    job.setOutputKeyClass(NullWritable.class);
    job.setOutputValueClass(Text.class);
    FileOutputFormat.setOutputPath(job, new Path(args[2]));
    boolean ok = job.waitForCompletion(true);
    Resultats.afficher(job);
    Counters c = job.getCounters();
    if (c != null) {
      System.out.printf("JOINTURE clients_lus=%d commandes_lues=%d joints=%d sans_commande=%d orphelines=%d%n",
          c.findCounter(Jointure.CLIENTS_LUS).getValue(),
          c.findCounter(Jointure.COMMANDES_LUES).getValue(),
          c.findCounter(Jointure.CLIENTS_JOINTS).getValue(),
          c.findCounter(Jointure.CLIENTS_SANS_COMMANDE).getValue(),
          c.findCounter(Jointure.COMMANDES_ORPHELINES).getValue());
    }
    return ok ? 0 : 1;
  }

  public static void main(String[] args) throws Exception {
    System.exit(ToolRunner.run(new JointureClientsCommandes(), args));
  }
}
