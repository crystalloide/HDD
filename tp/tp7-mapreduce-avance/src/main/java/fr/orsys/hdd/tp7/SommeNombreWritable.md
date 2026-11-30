# `SommeNombreWritable.java` — explication ligne à ligne

**Fichier source** : `tp/tp7-mapreduce-avance/src/main/java/fr/orsys/hdd/tp7/SommeNombreWritable.java`  
**En bref** : Type de valeur Hadoop composite `(somme, nombre)` : il rend le calcul d'une moyenne compatible avec un combiner.

## Rôle du programme

Une moyenne ne se combine pas : la moyenne de moyennes partielles est fausse dès que les groupes n'ont pas la même taille. En revanche, additionner des couples `(somme, nombre)` est associatif et commutatif ; on ne divise qu'une seule fois, dans le reducer. Cette classe transporte ce couple entre map, combiner et reduce.

Règles d'un `Writable` :
- un **constructeur sans argument** (Hadoop instancie la classe par réflexion avant d'appeler `readFields`) ;
- `write()` et `readFields()` traitent les champs **dans le même ordre**.

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp7;` | Déclare le paquetage `fr.orsys.hdd.tp7`. |
| 3 | `import java.io.DataInput;` | Importe `DataInput`, flux binaire de lecture (désérialisation). |
| 4 | `import java.io.DataOutput;` | Importe `DataOutput`, flux binaire d'écriture (sérialisation). |
| 5 | `import java.io.IOException;` | Importe `IOException`. |
| 6 | `import java.util.Locale;` | Importe `Locale` (format de `toString`). |
| 8 | `import org.apache.hadoop.io.Writable;` | Importe l'interface `Writable` de Hadoop : un objet capable de s'écrire et de se relire en binaire. |
| 10–17 | `/**`<br>`* Valeur composite (somme, nombre) : le type qui rend une moyenne compatible`<br>`* avec un combiner. Additionner des (somme, nombre) partiels est associatif et`<br>`* commutatif ; la division n'a lieu qu'une fois, dans le reducer.`<br>`*`<br>`* Règles d'un Writable : constructeur sans argument (Hadoop instancie la classe`<br>`* par réflexion), write() et readFields() dans le MÊME ordre.`<br>`*/` | Javadoc : pourquoi ce type rend la moyenne compatible avec un combiner, et les deux règles à respecter pour tout `Writable`. |
| 18 | `public class SommeNombreWritable implements Writable {` | Déclare `SommeNombreWritable`, qui implémente `Writable`. Il sert de **valeur** (pas de clé : il n'a pas besoin d'être comparable). |
| 20 | `private double somme;` | Champ : somme des montants. |
| 21 | `private long nombre;` | Champ : nombre de commandes correspondant. |
| 23 | `public SommeNombreWritable() { }` | Constructeur sans argument, **obligatoire** pour Hadoop (instanciation par réflexion). |
| 25 | `public SommeNombreWritable(double somme, long nombre) {` | Constructeur de commodité qui initialise les deux champs… |
| 26 | `set(somme, nombre);` | … en déléguant à `set`. |
| 27 | `}` | Fin du constructeur. |
| 29 | `public void set(double s, long n) {` | Méthode `set` : remplace les deux valeurs (permet de réutiliser le même objet). |
| 30 | `somme = s;` | Affecte la somme. |
| 31 | `nombre = n;` | Affecte le nombre. |
| 32 | `}` | Fin de `set`. |
| 34 | `/** Ajoute une autre valeur partielle (utilisé par le combiner et le reducer). */` | Javadoc : ajoute une valeur partielle, opération utilisée par le combiner et par le reducer. |
| 35 | `public void ajouter(SommeNombreWritable autre) {` | Méthode `ajouter` : additionne une autre valeur à celle-ci. |
| 36 | `somme += autre.somme;` | Additionne les sommes (accès direct au champ privé de l'autre objet : autorisé au sein de la même classe). |
| 37 | `nombre += autre.nombre;` | Additionne les nombres. |
| 38 | `}` | Fin de `ajouter`. |
| 40 | `public double getSomme() {` | Accesseur de la somme… |
| 41 | `return somme;` | … renvoie `somme`. |
| 42 | `}` | Fin de l'accesseur. |
| 44 | `public long getNombre() {` | Accesseur du nombre… |
| 45 | `return nombre;` | … renvoie `nombre`. |
| 46 | `}` | Fin de l'accesseur. |
| 48 | `public double moyenne() {` | Méthode `moyenne` : la division, faite une seule fois à la fin. |
| 49 | `return nombre == 0 ? 0.0 : somme / nombre;` | Renvoie 0 si le nombre est nul (évite une division par zéro), sinon somme / nombre. |
| 50 | `}` | Fin de `moyenne`. |
| 52 | `@Override` | Redéfinition de `write` (interface `Writable`). |
| 53 | `public void write(DataOutput out) throws IOException {` | Sérialisation : appelée par Hadoop pour transmettre l'objet (shuffle, fichiers intermédiaires). |
| 54 | `out.writeDouble(somme);` | Écrit la somme (8 octets). |
| 55 | `out.writeLong(nombre);` | Écrit le nombre (8 octets). |
| 56 | `}` | Fin de `write`. |
| 58 | `@Override` | Redéfinition de `readFields`. |
| 59 | `public void readFields(DataInput in) throws IOException {` | Désérialisation : Hadoop remplit un objet existant (souvent réutilisé) à partir du flux. |
| 60 | `somme = in.readDouble();       // même ordre qu'à l'écriture` | Relit la somme, en premier, comme à l'écriture (le commentaire le rappelle). |
| 61 | `nombre = in.readLong();` | Relit le nombre. |
| 62 | `}` | Fin de `readFields`. |
| 64 | `/** Format texte de la sortie (TextOutputFormat appelle toString()). */` | Javadoc : représentation texte utilisée si l'objet est écrit par `TextOutputFormat` (qui appelle `toString()`). |
| 65 | `@Override` | Redéfinition de `toString` (méthode d'`Object`). |
| 66 | `public String toString() {` | Signature de `toString`. |
| 67 | `return String.format(Locale.ROOT, "%.2f;%d", somme, nombre);` | Renvoie `somme;nombre`, la somme avec 2 décimales et un point décimal quel que soit la langue du système (`Locale.ROOT`). |
| 68 | `}` | Fin de `toString`. |
| 69 | `}` | Fin de la classe. |

## À retenir

- Pour rendre une moyenne « combinable », on transporte `(somme, nombre)` et on ne divise qu'à la fin.
- Un `Writable` doit avoir un constructeur sans argument et lire ses champs dans l'ordre où il les a écrits.
- Méthodes `set`/`ajouter` mutables : on réutilise les objets au lieu d'en créer un par enregistrement.
