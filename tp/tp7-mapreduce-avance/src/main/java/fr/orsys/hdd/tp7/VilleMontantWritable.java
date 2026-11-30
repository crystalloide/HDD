package fr.orsys.hdd.tp7;

import java.io.DataInput;
import java.io.DataOutput;
import java.io.IOException;

import org.apache.hadoop.io.WritableComparable;

/**
 * Clé composite du tri secondaire : (ville, montant).
 * Ordre naturel : ville croissante, PUIS montant DÉcroissant.
 * Le partitionneur et le comparateur de regroupement ne regardent que la ville.
 */
public class VilleMontantWritable implements WritableComparable<VilleMontantWritable> {

  private String ville = "";
  private double montant;

  public VilleMontantWritable() { }

  public void set(String v, double m) {
    ville = v;
    montant = m;
  }

  public String getVille() {
    return ville;
  }

  public double getMontant() {
    return montant;
  }

  @Override
  public void write(DataOutput out) throws IOException {
    out.writeUTF(ville);
    out.writeDouble(montant);
  }

  @Override
  public void readFields(DataInput in) throws IOException {
    ville = in.readUTF();
    montant = in.readDouble();
  }

  @Override
  public int compareTo(VilleMontantWritable o) {
    int c = ville.compareTo(o.ville);
    if (c != 0) {
      return c;
    }
    return Double.compare(o.montant, montant);          // décroissant
  }

  @Override
  public int hashCode() {
    return ville.hashCode();
  }

  @Override
  public boolean equals(Object o) {
    return o instanceof VilleMontantWritable && compareTo((VilleMontantWritable) o) == 0;
  }

  @Override
  public String toString() {
    return ville + ";" + montant;
  }
}
