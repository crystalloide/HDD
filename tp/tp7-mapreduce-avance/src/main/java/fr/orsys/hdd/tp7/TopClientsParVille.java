package fr.orsys.hdd.tp7;

import java.io.IOException;
import java.util.Locale;

import org.apache.hadoop.conf.Configured;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.NullWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.io.WritableComparable;
import org.apache.hadoop.io.WritableComparator;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Partitioner;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import org.apache.hadoop.util.Tool;
import org.apache.hadoop.util.ToolRunner;

/**
 * Tri secondaire : les N plus gros clients (montant des commandes) de chaque ville.
 *
 *   yarn jar tp7.jar fr.orsys.hdd.tp7.TopClientsParVille [-D hdd.top=3] <jointure> <sortie>
 *
 * Entrée : sortie de JointureClientsCommandes (id;ville;nb_commandes;montant_total).
 * Les trois réglages du tri secondaire :
 *   1. partitionneur       : sur la ville seule  -> toute une ville va au même reducer ;
 *   2. comparateur de tri  : (ville, montant décroissant) = ordre naturel de la clé ;
 *   3. comparateur de regroupement : sur la ville seule -> UN appel de reduce() par ville,
 *      qui reçoit les montants déjà triés : il suffit de garder les N premiers.
 * Sortie : ville;rang;id;montant_total
 */
public class TopClientsParVille extends Configured implements Tool {

  public static class TopMapper extends Mapper<LongWritable, Text, VilleMontantWritable, Text> {
    private final VilleMontantWritable cle = new VilleMontantWritable();
    private final Text client = new Text();

    @Override
    protected void map(LongWritable pos, Text valeur, Context ctx)
        throws IOException, InterruptedException {
      String[] f = valeur.toString().split(";");
      if (f.length != 4) {
        return;
      }
      cle.set(f[1], Double.parseDouble(f[3]));
      client.set(f[0]);
      ctx.write(cle, client);
    }
  }

  /** 1. Partitionneur : la ville seule décide du reducer. */
  public static class VillePartitioner extends Partitioner<VilleMontantWritable, Text> {
    @Override
    public int getPartition(VilleMontantWritable cle, Text valeur, int nbReducers) {
      return (cle.getVille().hashCode() & Integer.MAX_VALUE) % nbReducers;
    }
  }

  /** 3. Regroupement : deux clés de la même ville appartiennent au même groupe. */
  public static class VilleGroupingComparator extends WritableComparator {
    public VilleGroupingComparator() {
      super(VilleMontantWritable.class, true);
    }

    @Override
    @SuppressWarnings("rawtypes")
    public int compare(WritableComparable a, WritableComparable b) {
      return ((VilleMontantWritable) a).getVille().compareTo(((VilleMontantWritable) b).getVille());
    }
  }

  public static class TopReducer extends Reducer<VilleMontantWritable, Text, NullWritable, Text> {
    private final Text sortie = new Text();
    private int top;

    @Override
    protected void setup(Context ctx) {
      top = ctx.getConfiguration().getInt("hdd.top", 3);
    }

    @Override
    protected void reduce(VilleMontantWritable cle, Iterable<Text> clients, Context ctx)
        throws IOException, InterruptedException {
      int rang = 0;
      for (Text client : clients) {
        rang++;
        // la clé est mise à jour à chaque valeur : cle.getMontant() est celui de ce client
        sortie.set(String.format(Locale.ROOT, "%s;%d;%s;%.2f", cle.getVille(), rang, client, cle.getMontant()));
        ctx.write(NullWritable.get(), sortie);
        if (rang == top) {
          break;
        }
      }
    }
  }

  @Override
  public int run(String[] args) throws Exception {
    if (args.length != 2) {
      System.err.println("Usage : TopClientsParVille [-D hdd.top=3] <jointure> <sortie>");
      return 2;
    }
    Job job = Job.getInstance(getConf(), "top-clients-par-ville");
    job.setJarByClass(TopClientsParVille.class);
    job.setMapperClass(TopMapper.class);
    job.setPartitionerClass(VillePartitioner.class);             // 1
    // 2 : tri = ordre naturel de VilleMontantWritable (compareTo)
    job.setGroupingComparatorClass(VilleGroupingComparator.class); // 3
    job.setReducerClass(TopReducer.class);
    job.setMapOutputKeyClass(VilleMontantWritable.class);
    job.setMapOutputValueClass(Text.class);
    job.setOutputKeyClass(NullWritable.class);
    job.setOutputValueClass(Text.class);
    FileInputFormat.addInputPath(job, new Path(args[0]));
    FileOutputFormat.setOutputPath(job, new Path(args[1]));
    boolean ok = job.waitForCompletion(true);
    Resultats.afficher(job);
    return ok ? 0 : 1;
  }

  public static void main(String[] args) throws Exception {
    System.exit(ToolRunner.run(new TopClientsParVille(), args));
  }
}
