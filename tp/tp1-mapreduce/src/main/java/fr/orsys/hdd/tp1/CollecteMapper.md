# `CollecteMapper.java` — explication ligne à ligne

**Fichier source** : `tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/CollecteMapper.java`  
**En bref** : Mapper de collecte : contrôle chaque ligne client, la normalise, et envoie les lignes invalides vers la sortie nommée `rejets` avec leur motif.

## Rôle du programme

Entrée : `id;nom;ville;ca;segment;canal;date_inscription` (une ligne par client et par canal).
Sortie : la même ligne nettoyée (ville normalisée, CA à 2 décimales, segment et canal en minuscules).

Contrôles successifs, dans l'ordre : ligne vide → ignorée ; nombre de champs ≠ 7 → `FORMAT` ; en-tête → ignorée ; identifiant non conforme à `C` + 6 chiffres → `ID_INVALIDE` ; ville vide → `VILLE_ABSENTE` ; CA non numérique ou négatif → `CA_INVALIDE` ; date non conforme à `AAAA-MM-JJ` → `DATE_INVALIDE`.

Chaque étape est tracée par des **compteurs**, consultables dans la console et dans le JobHistory.

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp1;` | Déclare le paquetage `fr.orsys.hdd.tp1`. |
| 3 | `import java.io.IOException;` | Importe `IOException`. |
| 4 | `import java.util.Locale;` | Importe `Locale`, pour formater les nombres et changer la casse indépendamment de la langue du système. |
| 5 | `import java.util.regex.Pattern;` | Importe `Pattern`, expression régulière compilée. |
| 7 | `import org.apache.hadoop.io.LongWritable;` | Importe `LongWritable` (clé d'entrée : position de la ligne). |
| 8 | `import org.apache.hadoop.io.NullWritable;` | Importe `NullWritable` (clé de sortie vide). |
| 9 | `import org.apache.hadoop.io.Text;` | Importe `Text`. |
| 10 | `import org.apache.hadoop.mapreduce.Mapper;` | Importe la classe de base `Mapper`. |
| 11 | `import org.apache.hadoop.mapreduce.lib.input.FileSplit;` | Importe `FileSplit`, la portion de fichier traitée par la tâche ; elle donne accès au chemin du fichier. |
| 12 | `import org.apache.hadoop.mapreduce.lib.output.MultipleOutputs;` | Importe `MultipleOutputs`. |
| 14–23 | `/**`<br>`* Collecte des informations clientèles : contrôle et normalisation de chaque`<br>`* ligne des fichiers sources (CRM, web, magasins).`<br>`*`<br>`* Entrée  : id;nom;ville;ca;segment;canal;date_inscription (une ligne par client et par canal)`<br>`* Sortie  : la même ligne, nettoyée (ville normalisée, CA à 2 décimales)`<br>`* Rejets  : fichiers "rejets-m-*" dans le même répertoire, au format motif;fichier;ligne d'origine`<br>`*`<br>`* Job « map seul » : aucune agrégation, donc pas de reducer.`<br>`*/` | Javadoc : objet de la collecte, formats d'entrée, de sortie et de rejet, et rappel que le job est « map seul ». |
| 24 | `public class CollecteMapper extends Mapper<LongWritable, Text, NullWritable, Text> {` | Déclare `CollecteMapper`, sous-classe de `Mapper<LongWritable, Text, NullWritable, Text>` : entrée (position, ligne), sortie (rien, ligne nettoyée). |
| 26 | `/** Compteurs du job, visibles dans la console et dans l'historique (JobHistory). */` | Javadoc de l'énumération des compteurs. |
| 27 | `public enum Collecte { LIGNES_LUES, LIGNES_VALIDES, ENTETES, LIGNES_VIDES, REJETS }` | Énumération publique `Collecte` : chaque constante devient un compteur Hadoop (groupe = nom de l'enum). Elle est publique pour que le driver relise les valeurs. |
| 29 | `private static final Pattern ID = Pattern.compile("C\\d{6}");` | Expression régulière précompilée de l'identifiant : `C` suivi d'exactement 6 chiffres (`\\d{6}` : le `\\` du code Java donne un seul `\` dans la regex). Compiler une fois, en `static`, évite de recompiler à chaque ligne. |
| 30 | `private static final Pattern DATE = Pattern.compile("\\d{4}-\\d{2}-\\d{2}");` | Expression régulière de la date : 4 chiffres, tiret, 2 chiffres, tiret, 2 chiffres (`AAAA-MM-JJ`). Le format est vérifié, pas la validité calendaire. |
| 32 | `private MultipleOutputs<NullWritable, Text> sorties;` | Champ qui contiendra le gestionnaire de sorties multiples. |
| 33 | `private String fichier;` | Nom du fichier d'entrée traité par la tâche (pour l'indiquer dans les rejets). |
| 34 | `private final Text sortie = new Text();` | Objet `Text` réutilisé pour la ligne de sortie. |
| 36 | `@Override` | Redéfinition de `setup`. |
| 37 | `protected void setup(Context context) {` | Appelée une fois au début de la tâche. |
| 38 | `sorties = new MultipleOutputs<>(context);` | Crée le gestionnaire `MultipleOutputs` à partir du contexte (types déduits par l'opérateur diamant `<>`). |
| 39 | `fichier = ((FileSplit) context.getInputSplit()).getPath().getName();` | Récupère la portion d'entrée de la tâche, la convertit en `FileSplit` (vrai avec `TextInputFormat`), puis lit le nom du fichier (`getName()` : sans le répertoire). |
| 40 | `}` | Fin de `setup`. |
| 42 | `@Override` | Redéfinition de `map`. |
| 43 | `protected void map(LongWritable position, Text valeur, Context context)` | Appelée pour chaque ligne. |
| 44 | `throws IOException, InterruptedException {` | Exceptions possibles à l'écriture. |
| 45 | `context.getCounter(Collecte.LIGNES_LUES).increment(1);` | Incrémente le compteur des lignes lues. |
| 46 | `String ligne = valeur.toString();` | Convertit la valeur `Text` en `String`. |
| 47 | `if (ligne.trim().isEmpty()) {` | Si la ligne ne contient que des blancs… |
| 48 | `context.getCounter(Collecte.LIGNES_VIDES).increment(1);` | … on compte une ligne vide… |
| 49 | `return;` | … et on passe à la suivante (elle n'est ni valide ni rejetée). |
| 50 | `}` | Fin du `if`. |
| 51 | `String[] f = ligne.split(";", -1);          // -1 : garde les champs vides en fin de ligne` | Découpe sur `;`. La limite `-1` conserve les champs vides en fin de ligne (sans elle, `"a;b;;"` donnerait 2 champs au lieu de 4 et le contrôle suivant serait faussé). |
| 52 | `if (f.length != 7) {` | La ligne doit contenir exactement 7 champs… |
| 53 | `rejeter("FORMAT", ligne, context);` | … sinon elle est rejetée avec le motif `FORMAT`… |
| 54 | `return;` | … et le traitement de la ligne s'arrête. |
| 55 | `}` | Fin du `if`. |
| 56 | `if (f[0].trim().equals("id")) {              // ligne d'en-tête de chaque fichier` | Si le premier champ vaut `id`, c'est la ligne d'en-tête de l'un des fichiers… |
| 57 | `context.getCounter(Collecte.ENTETES).increment(1);` | … on la compte comme en-tête… |
| 58 | `return;` | … et on l'ignore. |
| 59 | `}` | Fin du `if`. |
| 60 | `String id = f[0].trim();` | Identifiant sans espaces superflus. |
| 61 | `if (!ID.matcher(id).matches()) {` | Si l'identifiant ne correspond pas **entièrement** au motif (`matches()`)… |
| 62 | `rejeter("ID_INVALIDE", ligne, context);` | … rejet `ID_INVALIDE`… |
| 63 | `return;` | … et arrêt. |
| 64 | `}` | Fin du `if`. |
| 65 | `String ville = Villes.normalise(f[2]);` | Normalise la ville avec la règle commune du lab (`Villes.normalise` : sans accents, majuscules, espaces nettoyés). |
| 66 | `if (ville.isEmpty()) {` | Si la ville est vide après normalisation… |
| 67 | `rejeter("VILLE_ABSENTE", ligne, context);` | … rejet `VILLE_ABSENTE`… |
| 68 | `return;` | … et arrêt. |
| 69 | `}` | Fin du `if`. |
| 70 | `double ca;` | Déclare la variable `ca` (elle sera initialisée dans le `try`). |
| 71 | `try {` | Bloc `try` pour la conversion. |
| 72 | `ca = Double.parseDouble(f[3].trim());` | Convertit le 4e champ en `double`. |
| 73 | `} catch (NumberFormatException e) {` | En cas de texte non numérique… |
| 74 | `rejeter("CA_INVALIDE", ligne, context);` | … rejet `CA_INVALIDE`… |
| 75 | `return;` | … et arrêt. |
| 76 | `}` | Fin du `try`/`catch`. |
| 77 | `if (ca < 0) {` | Un CA négatif est aussi invalide… |
| 78 | `rejeter("CA_INVALIDE", ligne, context);` | … rejet `CA_INVALIDE`… |
| 79 | `return;` | … et arrêt. |
| 80 | `}` | Fin du `if`. |
| 81 | `String date = f[6].trim();` | Date d'inscription (7e champ) sans espaces. |
| 82 | `if (!DATE.matcher(date).matches()) {` | Si elle ne respecte pas le motif `AAAA-MM-JJ`… |
| 83 | `rejeter("DATE_INVALIDE", ligne, context);` | … rejet `DATE_INVALIDE`… |
| 84 | `return;` | … et arrêt. |
| 85 | `}` | Fin du `if`. |
| 86 | `sortie.set(String.join(";", id, f[1].trim(), ville,` | Reconstruit la ligne nettoyée avec `String.join(";", …)` : identifiant, nom sans espaces superflus, ville normalisée… |
| 87 | `String.format(Locale.ROOT, "%.2f", ca),` | … CA formaté avec 2 décimales. `Locale.ROOT` garantit un point décimal (avec une locale française, on obtiendrait une virgule)… |
| 88 | `f[4].trim().toLowerCase(Locale.ROOT), f[5].trim().toLowerCase(Locale.ROOT), date));` | … segment et canal en minuscules (`Locale.ROOT` évite les surprises de casse propres à certaines langues), puis la date. |
| 89 | `context.write(NullWritable.get(), sortie);` | Écrit la ligne nettoyée dans la sortie principale (`part-m-*`), avec une clé vide. |
| 90 | `context.getCounter(Collecte.LIGNES_VALIDES).increment(1);` | Incrémente le compteur des lignes valides. |
| 91 | `}` | Fin de `map`. |
| 93 | `private void rejeter(String motif, String ligne, Context context)` | Méthode privée `rejeter` : centralise le traitement d'une ligne rejetée. |
| 94 | `throws IOException, InterruptedException {` | Exceptions possibles à l'écriture. |
| 95 | `context.getCounter(Collecte.REJETS).increment(1);` | Incrémente le compteur global des rejets. |
| 96 | `context.getCounter("Rejets par motif", motif).increment(1);` | Incrémente un compteur dynamique : groupe `Rejets par motif`, nom = motif. On obtient ainsi le détail par motif sans le déclarer à l'avance. |
| 97 | `sorties.write(CollecteClients.SORTIE_REJETS, NullWritable.get(),` | Écrit dans la sortie nommée `rejets` (1er argument), avec une clé vide… |
| 98 | `new Text(motif + ";" + fichier + ";" + ligne), CollecteClients.SORTIE_REJETS);` | … une valeur `motif;fichier;ligne d'origine`, et `rejets` comme chemin de base (4e argument) : les fichiers s'appelleront `rejets-m-00000`, … dans le répertoire de sortie. |
| 99 | `}` | Fin de `rejeter`. |
| 101 | `@Override` | Redéfinition de `cleanup`. |
| 102 | `protected void cleanup(Context context) throws IOException, InterruptedException {` | Appelée une fois à la fin de la tâche. |
| 103 | `sorties.close();` | Ferme `MultipleOutputs`. **Indispensable** : sans cette fermeture, les fichiers de rejets peuvent rester vides ou incomplets. |
| 104 | `}` | Fin de `cleanup`. |
| 105 | `}` | Fin de la classe. |

## À retenir

- Cycle de vie d'une tâche : `setup` (une fois) → `map` (par ligne) → `cleanup` (une fois).
- `split(";", -1)` pour ne pas perdre les champs vides de fin de ligne.
- Expressions régulières compilées une seule fois (`static final Pattern`).
- Compteurs déclarés par une `enum` et compteurs dynamiques (`getCounter(groupe, nom)`).
- `MultipleOutputs` : ouvrir dans `setup`, écrire par nom, **fermer dans `cleanup`**.
- `Locale.ROOT` pour un formatage indépendant de la langue du serveur.
