# `AtelierAccessType.java` — explication ligne à ligne

**Fichier source** : `impala/patch/AtelierAccessType.java`  
**En bref** : Classe d'aide qui recalcule le « type d'accès » d'une table Hive quand le metastore Apache Hive 4 ne le fournit pas (correctif IMPALA-10792).

## Rôle du programme

Les images officielles `apache/impala:4.5.2` embarquent le client metastore de Cloudera (CDP Hive 3.1.3000). Ce client lit le champ `Table.accessType`, normalement calculé par le metastore. Un metastore **Apache Hive 4.1.0** ne remplit pas ce champ (valeur 0) : Impala considère alors chaque table comme inaccessible (`access type is: NONE`) et refuse toutes les requêtes.

`AtelierAccessType` reproduit le calcul du metastore pour les capacités déclarées par Impala. Les deux méthodes publiques `hasTableCapability` et `getTableAccessType` remplacent celles de `MetastoreShim` : `PatchMetastoreShim` réécrit leur corps au build (voir `build-patch.sh`).

Rappel des constantes Thrift de `hive_metastoreConstants` (des masques de bits) : `ACCESSTYPE_NONE = 1`, `ACCESSTYPE_READONLY = 2`, `ACCESSTYPE_WRITEONLY = 4`, `ACCESSTYPE_READWRITE = 8`.

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1–22 | `/*`<br>`* Atelier hadoop-hive-lab : correctif IMPALA-10792 pour les images officielles`<br>`* apache/impala:4.5.2 face au metastore Apache Hive 4.1.0.`<br>`*`<br>`* Problème : les images officielles d'Impala sont compilées avec le client`<br>`* metastore de Cloudera (CDP Hive 3.1.3000). Ce client se fie au champ`<br>`* Table.accessType que calcule le metastore (MetastoreDefaultTransformer)`<br>`* d'après les capacités déclarées par Impala. Face à un metastore Apache`<br>`* Hive 4, ce champ n'arrive pas renseigné (0). Toute requête échoue alors :`<br>`*   AnalysisException: Operations not supported. Table x access type is: NONE`<br>`*`<br>`* Correctif : quand le metastore n'a PAS renseigné le type d'accès, on le`<br>`* calcule ici, comme le ferait MetastoreDefaultTransformer (Hive 4.1.0) pour`<br>`* les capacités qu'Impala déclare. C'est aussi ce que fait déjà la variante`<br>`* d'Impala compilée contre Apache Hive (fe/src/compat-apache-hive-3,`<br>`* MetastoreShim.getAccessType). Un type d'accès fourni par le metastore est`<br>`* toujours respecté.`<br>`*`<br>`* Utilisé par MetastoreShim.hasTableCapability et getTableAccessType, dont`<br>`* le corps est remplacé au build par PatchMetastoreShim (voir build-patch.sh).`<br>`* Compilé en bytecode Java 8, comme le reste d'Impala 4.5.2.`<br>`*/` | Commentaire d'en-tête : expose le problème (client metastore CDP + metastore Apache Hive 4 → champ `accessType` absent → `AnalysisException`), le principe du correctif (calculer le type d'accès seulement s'il manque, respecter celui du metastore sinon), l'endroit où la classe est branchée (`MetastoreShim` patché par `PatchMetastoreShim`) et la cible de compilation (bytecode Java 8). |
| 23 | `package org.apache.impala.compat;` | Déclare le paquetage `org.apache.impala.compat`, le même que `MetastoreShim`. La classe sera ajoutée telle quelle dans le jar `impala-frontend` ; le même paquetage permet aussi d'accéder aux membres de visibilité « paquetage ». |
| 25 | `import static org.apache.hadoop.hive.metastore.api.hive_metastoreConstants.ACCESSTYPE_NONE;` | Import statique de la constante `ACCESSTYPE_NONE` (valeur 1 : aucun accès). L'import statique permet d'écrire le nom de la constante sans le préfixer par la classe. |
| 26 | `import static org.apache.hadoop.hive.metastore.api.hive_metastoreConstants.ACCESSTYPE_READONLY;` | Import statique de `ACCESSTYPE_READONLY` (valeur 2 : lecture seule). |
| 27 | `import static org.apache.hadoop.hive.metastore.api.hive_metastoreConstants.ACCESSTYPE_READWRITE;` | Import statique de `ACCESSTYPE_READWRITE` (valeur 8 : lecture et écriture). |
| 28 | `import static org.apache.hadoop.hive.metastore.api.hive_metastoreConstants.ACCESSTYPE_WRITEONLY;` | Import statique de `ACCESSTYPE_WRITEONLY` (valeur 4 : écriture seule). |
| 30 | `import java.util.Arrays;` | Importe `java.util.Arrays`, utilisé pour construire des listes fixes avec `Arrays.asList(...)`. |
| 31 | `import java.util.List;` | Importe l'interface `List`. |
| 32 | `import java.util.Map;` | Importe l'interface `Map` (les paramètres d'une table sont une `Map<String, String>`). |
| 34 | `import org.apache.hadoop.hive.metastore.api.Table;` | Importe `Table`, la classe Thrift qui représente une table du metastore Hive (nom, type, paramètres, descripteur de stockage, `accessType`…). |
| 36 | `public final class AtelierAccessType {` | Déclare la classe publique `AtelierAccessType`. `final` interdit l'héritage : c'est une classe utilitaire qui ne contient que des méthodes statiques. |
| 38 | `/** Capacités déclarées par Impala 4.5.2 (MetastoreShim.setHiveClientCapabilities). */` | Javadoc : la liste suivante reprend les capacités qu'Impala 4.5.2 annonce au metastore (méthode `MetastoreShim.setHiveClientCapabilities`). |
| 39 | `static final List<String> IMPALA_CAPABILITIES = Arrays.asList(` | Déclare la constante `IMPALA_CAPABILITIES` (visibilité paquetage, réutilisable par un test) : une liste non modifiable en taille, créée par `Arrays.asList(`… |
| 40 | `"EXTWRITE", "EXTREAD", "HIVEMANAGEDINSERTREAD", "HIVEMANAGEDINSERTWRITE",` | … capacités d'accès aux tables externes (`EXTWRITE`, `EXTREAD`) et aux tables gérées « insert-only » (`HIVEMANAGEDINSERTREAD`, `HIVEMANAGEDINSERTWRITE`)… |
| 41 | `"HIVEFULLACIDREAD", "HIVEFULLACIDWRITE", "HIVESQL", "HIVEMQT", "HIVEBUCKET2");` | … capacités ACID complètes (`HIVEFULLACIDREAD`, `HIVEFULLACIDWRITE`), vues (`HIVESQL`), vues matérialisées (`HIVEMQT`) et tables bucketées version 2 (`HIVEBUCKET2`). La parenthèse et le point-virgule ferment l'appel et la déclaration. |
| 43 | `/** Capacités de lecture parmi celles d'Impala. */` | Javadoc : la liste suivante isole les capacités de **lecture**. |
| 44 | `private static final List<String> READ_CAPABILITIES = Arrays.asList(` | Déclare la constante privée `READ_CAPABILITIES`… |
| 45 | `"EXTREAD", "HIVEMANAGEDINSERTREAD", "HIVEFULLACIDREAD", "HIVESQL", "HIVEMQT");` | … qui contient les cinq capacités de lecture : `EXTREAD`, `HIVEMANAGEDINSERTREAD`, `HIVEFULLACIDREAD`, `HIVESQL`, `HIVEMQT`. |
| 47 | `/** Paramètre de table portant des capacités exigées (CatalogOpExecutor.CAPABILITIES_KEY). */` | Javadoc : nom du paramètre de table qui liste les capacités qu'un client doit posséder pour accéder à la table (même clé que `CatalogOpExecutor.CAPABILITIES_KEY`). |
| 48 | `private static final String OBJCAPABILITIES = "OBJCAPABILITIES";` | Déclare la constante `OBJCAPABILITIES` (la chaîne `"OBJCAPABILITIES"`), pour éviter de répéter le littéral. |
| 50 | `private AtelierAccessType() {}` | Constructeur privé et vide : empêche d'instancier la classe utilitaire (`new AtelierAccessType()` ne compile pas en dehors de la classe). |
| 52 | `/** Type d'accès effectif : celui du metastore s'il est renseigné, sinon calculé. */` | Javadoc de `effective` : renvoie le type d'accès du metastore s'il existe, sinon le type calculé. |
| 53 | `public static byte effective(Table msTbl) {` | Signature : méthode publique et statique qui prend une `Table` du metastore et renvoie un `byte` (une des constantes `ACCESSTYPE_*`). |
| 54 | `if (msTbl.isSetAccessType() && msTbl.getAccessType() != 0) {` | Teste si le champ Thrift `accessType` est positionné (`isSetAccessType()`) **et** différent de 0. Avec un metastore Apache Hive 4, le champ vaut 0 : la condition est fausse. |
| 55 | `return msTbl.getAccessType();` | Le metastore a fourni un type d'accès : on le renvoie tel quel (il est toujours respecté). |
| 56 | `}` | Fin du `if`. |
| 57 | `return compute(msTbl);` | Sinon, délègue le calcul à la méthode `compute`. |
| 58 | `}` | Fin de la méthode `effective`. |
| 60 | `/** Équivalent de MetastoreDefaultTransformer.transform() pour les capacités d'Impala. */` | Javadoc de `compute` : équivalent, pour les capacités d'Impala, de la méthode `transform()` de `MetastoreDefaultTransformer` côté Hive 4.1.0. |
| 61 | `static byte compute(Table msTbl) {` | Signature : méthode statique de visibilité paquetage qui calcule un type d'accès à partir de la table. |
| 62 | `String tableType = msTbl.getTableType();` | Lit le type de table (`EXTERNAL_TABLE`, `MANAGED_TABLE`, `VIRTUAL_VIEW`, `MATERIALIZED_VIEW`…). |
| 63 | `Map<String, String> params = msTbl.getParameters();` | Lit la `Map` des paramètres de table (propriétés `TBLPROPERTIES`). Elle peut être `null`. |
| 64 | `String objCapabilities = params == null ? null : params.get(OBJCAPABILITIES);` | Opérateur ternaire : si la `Map` est `null`, `objCapabilities` vaut `null` ; sinon on lit le paramètre `OBJCAPABILITIES`. |
| 66 | `if (objCapabilities != null && !objCapabilities.trim().isEmpty()) {` | Premier cas : la table exige explicitement des capacités (paramètre présent et non vide après suppression des espaces de début et de fin par `trim()`). |
| 67 | `List<String> required =` | Déclare la liste `required` des capacités exigées… |
| 68 | `Arrays.asList(objCapabilities.replaceAll("\\s", "").toUpperCase().split(","));` | … obtenue en supprimant tous les blancs (`replaceAll("\\s", "")`, expression régulière : tout caractère d'espacement), en passant en majuscules (`toUpperCase()`), en découpant sur les virgules (`split(",")`) puis en convertissant le tableau en liste (`Arrays.asList`). |
| 69 | `if (IMPALA_CAPABILITIES.containsAll(required)) return ACCESSTYPE_READWRITE;` | Si Impala possède **toutes** les capacités exigées (`containsAll`), la table est accessible en lecture-écriture : on renvoie `ACCESSTYPE_READWRITE`. Le `if` sans accolades ne porte que sur cette instruction. |
| 70 | `boolean bucketed = msTbl.isSetSd() && msTbl.getSd().getNumBuckets() > 0;` | Calcule `bucketed` : vrai si la table a un descripteur de stockage (`isSetSd()`) et un nombre de buckets strictement positif. L'opérateur `&&` court-circuite : `getSd()` n'est pas appelé si le descripteur est absent. |
| 71 | `if ("EXTERNAL_TABLE".equals(tableType) && required.contains("EXTWRITE") && !bucketed) {` | Cas particulier : table externe qui exige `EXTWRITE` et n'est pas bucketée… |
| 72 | `return ACCESSTYPE_READWRITE;` | … elle est quand même accessible en lecture-écriture. |
| 73 | `}` | Fin du `if`. |
| 74 | `for (String capability : required) {` | Boucle « for-each » sur chaque capacité exigée. |
| 75 | `if (READ_CAPABILITIES.contains(capability)) return ACCESSTYPE_READONLY;` | Dès qu'une capacité exigée fait partie des capacités de lecture d'Impala, la table est accessible en lecture seule : on renvoie `ACCESSTYPE_READONLY`. |
| 76 | `}` | Fin de la boucle. |
| 77 | `return ACCESSTYPE_NONE;` | Aucune capacité exigée n'est reconnue : la table est inaccessible (`ACCESSTYPE_NONE`). |
| 78 | `}` | Fin du cas « `OBJCAPABILITIES` renseigné ». |
| 80 | `if (tableType == null) return ACCESSTYPE_NONE;` | Second cas (pas d'`OBJCAPABILITIES`) : sans type de table, on ne peut rien décider, on renvoie `ACCESSTYPE_NONE`. Ce test évite aussi un `NullPointerException` dans le `switch` qui suit (un `switch` sur une chaîne `null` lève une exception). |
| 81 | `switch (tableType) {` | `switch` sur la chaîne `tableType` (possible depuis Java 7). |
| 82 | `case "EXTERNAL_TABLE":     // EXTREAD + EXTWRITE (+ HIVEBUCKET2 si bucketée)` | `case "EXTERNAL_TABLE":` sans instruction : l'exécution « tombe » dans le cas suivant. Le commentaire rappelle les capacités en jeu pour une table externe. |
| 83 | `case "MANAGED_TABLE":      // non ACID, insert-only ou ACID complet : capacités WRITE` | `case "MANAGED_TABLE":` : table gérée (non ACID, insert-only ou ACID complet) ; Impala a les capacités d'écriture correspondantes. |
| 84 | `return ACCESSTYPE_READWRITE;` | Pour ces deux types : renvoie `ACCESSTYPE_READWRITE`. |
| 85 | `case "VIRTUAL_VIEW":       // HIVESQL` | `case "VIRTUAL_VIEW":` (vue logique, capacité `HIVESQL`) ; tombe dans le cas suivant. |
| 86 | `case "MATERIALIZED_VIEW":  // HIVEFULLACIDREAD + HIVEMQT` | `case "MATERIALIZED_VIEW":` (vue matérialisée, capacités `HIVEFULLACIDREAD` + `HIVEMQT`). |
| 87 | `return ACCESSTYPE_READONLY;` | Pour les vues : renvoie `ACCESSTYPE_READONLY` (on ne peut pas écrire dans une vue). |
| 88 | `default:` | `default:` tout autre type de table… |
| 89 | `return ACCESSTYPE_NONE;` | … est déclaré inaccessible (`ACCESSTYPE_NONE`). |
| 90 | `}` | Fin du `switch`. |
| 91 | `}` | Fin de la méthode `compute`. |
| 93 | `/** Remplace MetastoreShim.hasTableCapability (même contrat). */` | Javadoc : cette méthode remplace `MetastoreShim.hasTableCapability` avec le même contrat (mêmes paramètres, même résultat attendu). |
| 94 | `public static boolean hasTableCapability(Table msTbl, byte requiredCapability) {` | Signature : renvoie `true` si la table offre au moins une des capacités du masque `requiredCapability`. |
| 95 | `if (msTbl == null) throw new NullPointerException("msTbl");` | Vérification du paramètre : une table `null` provoque explicitement un `NullPointerException` dont le message est le nom du paramètre. |
| 96 | `return requiredCapability != ACCESSTYPE_NONE` | Renvoie faux si la capacité demandée est `NONE` (demander « aucun accès » n'a pas de sens)… |
| 97 | `&& ((effective(msTbl) & requiredCapability) != 0);` | … et sinon effectue un ET bit à bit entre le type d'accès effectif et le masque demandé : le résultat est vrai si au moins un bit est commun. Exemple : masque lecture `2 \| 4 \| 8 = 14`, type `READWRITE = 8` → `8 & 14 = 8 ≠ 0` → vrai. |
| 98 | `}` | Fin de la méthode `hasTableCapability`. |
| 100 | `/** Remplace MetastoreShim.getTableAccessType (même contrat). */` | Javadoc : cette méthode remplace `MetastoreShim.getTableAccessType` avec le même contrat. |
| 101 | `public static String getTableAccessType(Table msTbl) {` | Signature : renvoie le libellé texte du type d'accès (utilisé dans les messages d'erreur d'Impala). |
| 102 | `if (msTbl == null) throw new NullPointerException("msTbl");` | Même contrôle de nullité que plus haut. |
| 103 | `switch (effective(msTbl)) {` | `switch` sur la valeur `byte` renvoyée par `effective`. Les constantes importées statiquement sont des constantes de compilation, donc utilisables comme étiquettes `case`. |
| 104 | `case ACCESSTYPE_READONLY:` | Cas lecture seule… |
| 105 | `return "READONLY";` | … renvoie `"READONLY"`. |
| 106 | `case ACCESSTYPE_WRITEONLY:` | Cas écriture seule… |
| 107 | `return "WRITEONLY";` | … renvoie `"WRITEONLY"`. |
| 108 | `case ACCESSTYPE_READWRITE:` | Cas lecture-écriture… |
| 109 | `return "READWRITE";` | … renvoie `"READWRITE"`. |
| 110 | `case ACCESSTYPE_NONE:` | Cas « aucun accès »… |
| 111 | `default:` | … regroupé avec `default` (toute valeur inattendue)… |
| 112 | `return "NONE";` | … renvoie `"NONE"`. |
| 113 | `}` | Fin du `switch`. |
| 114 | `}` | Fin de la méthode `getTableAccessType`. |
| 115 | `}` | Fin de la classe `AtelierAccessType`. |

## À retenir

- Le correctif ne s'applique **que** si le metastore n'a pas renseigné `accessType` (valeur 0) ; une valeur fournie est toujours respectée.
- Les types d'accès sont des **masques de bits** : on teste une capacité par un ET bit à bit (`&`).
- Classe utilitaire typique : `final`, constructeur privé, méthodes `static`.
- Compilée en `--release 8` pour rester compatible avec le bytecode du reste d'Impala 4.5.2.
