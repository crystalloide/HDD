package fr.orsys.hdd.tp7;

import java.io.DataInput;
import java.io.DataOutput;
import java.io.IOException;
import java.util.Locale;

import org.apache.hadoop.io.Writable;

/**
 * Valeur composite (somme, nombre) : le type qui rend une moyenne compatible
 * avec un combiner. Additionner des (somme, nombre) partiels est associatif et
 * commutatif ; la division n'a lieu qu'une fois, dans le reducer.
 *
 * Règles d'un Writable : constructeur sans argument (Hadoop instancie la classe
 * par réflexion), write() et readFields() dans le MÊME ordre.
 */
public class SommeNombreWritable implements Writable {

  private double somme;
  private long nombre;

  public SommeNombreWritable() { }

  public SommeNombreWritable(double somme, long nombre) {
    set(somme, nombre);
  }

  public void set(double s, long n) {
    somme = s;
    nombre = n;
  }

  /** Ajoute une autre valeur partielle (utilisé par le combiner et le reducer). */
  public void ajouter(SommeNombreWritable autre) {
    somme += autre.somme;
    nombre += autre.nombre;
  }

  public double getSomme() {
    return somme;
  }

  public long getNombre() {
    return nombre;
  }

  public double moyenne() {
    return nombre == 0 ? 0.0 : somme / nombre;
  }

  @Override
  public void write(DataOutput out) throws IOException {
    out.writeDouble(somme);
    out.writeLong(nombre);
  }

  @Override
  public void readFields(DataInput in) throws IOException {
    somme = in.readDouble();       // même ordre qu'à l'écriture
    nombre = in.readLong();
  }

  /** Format texte de la sortie (TextOutputFormat appelle toString()). */
  @Override
  public String toString() {
    return String.format(Locale.ROOT, "%.2f;%d", somme, nombre);
  }
}
