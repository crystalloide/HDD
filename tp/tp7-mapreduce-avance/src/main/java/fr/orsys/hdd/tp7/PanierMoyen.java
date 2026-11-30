package fr.orsys.hdd.tp7;

import java.io.IOException;
import java.util.Locale;

import org.apache.hadoop.conf.Configured;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import org.apache.hadoop.util.Tool;
import org.apache.hadoop.util.ToolRunner;

/**
 * Panier moyen par mois, à partir des commandes (id_commande;id_client;date_commande;montant).
 *
 *   yarn jar tp7.jar fr.orsys.hdd.tp7.PanierMoyen [-D hdd.combiner=juste|faux|aucun] <entrée> <sortie>
 *
 * Map      : (position, ligne) -> (mois, (montant, 1))
 * Combiner : additionne les (somme, nombre) partiels  [hdd.combiner=juste, défaut]
 *            ou calcule une moyenne partielle          [hdd.combiner=faux : à NE PAS faire]
 * Reduce   : additionne puis divise une seule fois -> mois;panier_moyen;nb_commandes
 */
public class PanierMoyen extends Configured implements Tool {

  public static class CommandeMapper extends Mapper<LongWritable, Text, Text, SommeNombreWritable> {
    private final Text mois = new Text();
    private final SommeNombreWritable un = new SommeNombreWritable();

    @Override
    protected void map(LongWritable pos, Text valeur, Context ctx)
        throws IOException, InterruptedException {
      String[] f = valeur.toString().split(";");
      if (f.length != 4 || f[0].equals("id_commande")) {      // en-tête ou ligne mal formée
        return;
      }
      double montant;
      try {
        montant = Double.parseDouble(f[3]);
      } catch (NumberFormatException e) {
        ctx.getCounter("PanierMoyen", "MONTANT_ILLISIBLE").increment(1);
        return;
      }
      mois.set(f[2].substring(0, 7));                          // aaaa-mm
      un.set(montant, 1);
      ctx.write(mois, un);
    }
  }

  /** Combiner correct : il additionne, il ne divise pas. */
  public static class SommeCombiner
      extends Reducer<Text, SommeNombreWritable, Text, SommeNombreWritable> {
    private final SommeNombreWritable total = new SommeNombreWritable();

    @Override
    protected void reduce(Text cle, Iterable<SommeNombreWritable> vals, Context ctx)
        throws IOException, InterruptedException {
      total.set(0, 0);
      for (SommeNombreWritable v : vals) {
        total.ajouter(v);
      }
      ctx.write(cle, total);
    }
  }

  /**
   * Combiner FAUX, pour la démonstration : il remplace chaque groupe partiel par
   * sa moyenne (comptée pour 1). Le reducer calcule alors une moyenne de moyennes.
   */
  public static class MoyenneNaiveCombiner
      extends Reducer<Text, SommeNombreWritable, Text, SommeNombreWritable> {
    private final SommeNombreWritable moyenne = new SommeNombreWritable();

    @Override
    protected void reduce(Text cle, Iterable<SommeNombreWritable> vals, Context ctx)
        throws IOException, InterruptedException {
      SommeNombreWritable total = new SommeNombreWritable();
      for (SommeNombreWritable v : vals) {
        total.ajouter(v);
      }
      moyenne.set(total.moyenne(), 1);
      ctx.write(cle, moyenne);
    }
  }

  public static class MoyenneReducer extends Reducer<Text, SommeNombreWritable, Text, Text> {
    private final Text resultat = new Text();

    @Override
    protected void reduce(Text mois, Iterable<SommeNombreWritable> vals, Context ctx)
        throws IOException, InterruptedException {
      SommeNombreWritable total = new SommeNombreWritable();
      for (SommeNombreWritable v : vals) {
        total.ajouter(v);
      }
      resultat.set(String.format(Locale.ROOT, "%.2f;%d", total.moyenne(), total.getNombre()));
      ctx.write(mois, resultat);
    }
  }

  @Override
  public int run(String[] args) throws Exception {
    if (args.length != 2) {
      System.err.println("Usage : PanierMoyen [-D hdd.combiner=juste|faux|aucun] <entrée> <sortie>");
      return 2;
    }
    getConf().setIfUnset("mapreduce.output.textoutputformat.separator", ";");
    String combiner = getConf().get("hdd.combiner", "juste");
    Job job = Job.getInstance(getConf(), "panier-moyen-" + combiner);
    job.setJarByClass(PanierMoyen.class);
    job.setMapperClass(CommandeMapper.class);
    if (combiner.equals("juste")) {
      job.setCombinerClass(SommeCombiner.class);
    } else if (combiner.equals("faux")) {
      job.setCombinerClass(MoyenneNaiveCombiner.class);
    }
    job.setReducerClass(MoyenneReducer.class);
    job.setMapOutputKeyClass(Text.class);
    job.setMapOutputValueClass(SommeNombreWritable.class);   // type intermédiaire != type de sortie
    job.setOutputKeyClass(Text.class);
    job.setOutputValueClass(Text.class);
    FileInputFormat.addInputPath(job, new Path(args[0]));
    FileOutputFormat.setOutputPath(job, new Path(args[1]));
    boolean ok = job.waitForCompletion(true);
    Resultats.afficher(job);
    System.out.println("HDD_COMBINER=" + combiner);
    return ok ? 0 : 1;
  }

  public static void main(String[] args) throws Exception {
    System.exit(ToolRunner.run(new PanierMoyen(), args));
  }
}
