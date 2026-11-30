# `AtelierAccessTypeSelfTest.java` — explication ligne à ligne

**Fichier source** : `impala/patch/AtelierAccessTypeSelfTest.java`  
**En bref** : Auto-test exécuté pendant le build de l'image impalad : vérifie `AtelierAccessType` contre la vraie classe `Table` de l'image, puis (option `--shim`) que `MetastoreShim` patché lui délègue bien.

## Rôle du programme

Le script `build-patch.sh` lance ce programme deux fois :
1. après la compilation d'`AtelierAccessType`, sans argument : il teste les règles de calcul du type d'accès sur des tables fabriquées à la main ;
2. après la construction du jar patché, avec `--shim` : il appelle en plus, par réflexion, les deux méthodes réécrites de `MetastoreShim`.

Le moindre échec termine le programme avec le code retour 1, ce qui fait échouer le build (`set -e`) : aucune image n'est produite avec un correctif défectueux.

La classe est dans le paquetage par défaut (pas de ligne `package`) : c'est un simple outil de build.

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1–7 | `/*`<br>`* Atelier : auto-test exécuté pendant le build de l'image impalad, contre la`<br>`* VRAIE classe Table (client metastore CDP) embarquée par l'image officielle.`<br>`* Puis vérification que MetastoreShim patché délègue bien à AtelierAccessType`<br>`* (appel des méthodes par réflexion, sans initialiser le reste d'Impala).`<br>`* Échec = build en échec.`<br>`*/` | Commentaire d'en-tête : rôle du programme (auto-test contre la **vraie** classe `Table` du client metastore CDP présente dans l'image, puis vérification de la délégation de `MetastoreShim` par réflexion) et règle « échec = build en échec ». |
| 8 | `import java.lang.reflect.Method;` | Importe `java.lang.reflect.Method`, qui représente une méthode obtenue par réflexion et permet de l'invoquer. |
| 9 | `import java.util.HashMap;` | Importe `HashMap`, implémentation de `Map` utilisée pour les paramètres de table. |
| 10 | `import java.util.Map;` | Importe l'interface `Map`. |
| 12 | `import org.apache.hadoop.hive.metastore.api.Table;` | Importe la classe Thrift `Table` du metastore (celle du jar Impala de l'image, grâce au classpath). |
| 13 | `import org.apache.impala.compat.AtelierAccessType;` | Importe la classe testée `AtelierAccessType`. |
| 15 | `public class AtelierAccessTypeSelfTest {` | Déclare la classe publique `AtelierAccessTypeSelfTest` (point d'entrée `main`). |
| 16 | `private static int failures = 0;` | Compteur statique des vérifications en échec, initialisé à 0. |
| 18 | `private static Table table(String type, String objCapabilities) {` | Méthode utilitaire privée `table` : fabrique une `Table` de type donné, avec éventuellement un paramètre `OBJCAPABILITIES`. |
| 19 | `Table t = new Table();` | Crée une table Thrift vide. |
| 20 | `t.setTableName("t");` | Lui donne un nom (`t`)… |
| 21 | `t.setDbName("d");` | … et une base (`d`) : valeurs factices, sans importance pour le test. |
| 22 | `t.setTableType(type);` | Fixe le type de table (`EXTERNAL_TABLE`, `MANAGED_TABLE`, `VIRTUAL_VIEW`…). |
| 23 | `Map<String, String> params = new HashMap<>();` | Crée la `Map` des paramètres de table (opérateur diamant `<>` : types déduits de la déclaration). |
| 24 | `if (objCapabilities != null) params.put("OBJCAPABILITIES", objCapabilities);` | Si une valeur est fournie, ajoute le paramètre `OBJCAPABILITIES`. |
| 25 | `t.setParameters(params);` | Rattache les paramètres à la table. |
| 26 | `return t;` | Renvoie la table construite. Le champ `accessType` n'a pas été positionné : il vaut 0, comme avec un metastore Apache Hive 4. |
| 27 | `}` | Fin de la méthode `table`. |
| 29 | `private static void check(String label, Object actual, Object expected) {` | Méthode utilitaire `check` : compare une valeur obtenue (`actual`) à la valeur attendue (`expected`) et affiche le résultat. |
| 30 | `boolean ok = expected.equals(actual);` | `equals` compare les valeurs (les `boolean` et `String` passés sont des objets grâce à l'auto-boxing). |
| 31 | `System.out.println((ok ? "  [OK] " : "  [KO] ") + label + " : " + actual` | Affiche `[OK]` ou `[KO]` (opérateur ternaire), le libellé du test et la valeur obtenue… |
| 32 | `+ (ok ? "" : " (attendu " + expected + ")"));` | … suivie, en cas d'échec seulement, de la valeur attendue. |
| 33 | `if (!ok) failures++;` | En cas d'échec, incrémente le compteur `failures`. |
| 34 | `}` | Fin de la méthode `check`. |
| 36 | `public static void main(String[] args) throws Exception {` | Point d'entrée du programme. `throws Exception` : les exceptions de réflexion (`ClassNotFoundException`, `NoSuchMethodException`…) remontent et font échouer le programme. |
| 37 | `final byte read = 2 \| 4 \| 8;   // Analyzer.ensureTableSupported` | Masque des capacités de **lecture** utilisé par Impala (`Analyzer.ensureTableSupported`) : `2 \| 4 \| 8` = READONLY ou WRITEONLY ou READWRITE = 14. Le OU bit à bit d'entiers constants tient dans un `byte`. |
| 38 | `final byte write = 4 \| 8;      // Analyzer.ensureTableWriteSupported` | Masque des capacités d'**écriture** (`Analyzer.ensureTableWriteSupported`) : `4 \| 8` = WRITEONLY ou READWRITE = 12. |
| 40 | `System.out.println("Auto-test AtelierAccessType (classe Table : "` | Affiche un titre… |
| 41 | `+ Table.class.getProtectionDomain().getCodeSource().getLocation() + ")");` | … qui inclut l'emplacement (jar) d'où la classe `Table` a été chargée : `getProtectionDomain().getCodeSource().getLocation()`. Cela prouve que le test porte sur la classe de l'image et non sur une autre version. |
| 43 | `Table ext = table("EXTERNAL_TABLE", null);` | Cas 1 : table externe sans `accessType`. |
| 44 | `check("table externe, accessType absent -> lecture", AtelierAccessType.hasTableCapability(ext, read), true);` | Elle doit être lisible (`true` attendu). |
| 45 | `check("table externe, accessType absent -> écriture", AtelierAccessType.hasTableCapability(ext, write), true);` | Elle doit être modifiable (`true` attendu). |
| 46 | `check("table externe -> libellé", AtelierAccessType.getTableAccessType(ext), "READWRITE");` | Son libellé doit être `"READWRITE"`. |
| 48 | `Table managed = table("MANAGED_TABLE", null);` | Cas 2 : table gérée… |
| 49 | `managed.getParameters().put("transactional", "true");` | … rendue transactionnelle (ACID) en ajoutant le paramètre `transactional=true` dans la `Map` déjà attachée. |
| 50 | `check("table gérée ACID -> lecture", AtelierAccessType.hasTableCapability(managed, read), true);` | Elle doit être lisible. |
| 52 | `Table view = table("VIRTUAL_VIEW", null);` | Cas 3 : vue logique. |
| 53 | `check("vue -> lecture", AtelierAccessType.hasTableCapability(view, read), true);` | Elle doit être lisible… |
| 54 | `check("vue -> écriture refusée", AtelierAccessType.hasTableCapability(view, write), false);` | … mais pas modifiable (`false` attendu). |
| 56 | `Table forcedNone = table("EXTERNAL_TABLE", null);` | Cas 4 : table externe… |
| 57 | `forcedNone.setAccessType((byte) 1);` | … pour laquelle on simule un metastore qui renseigne `accessType = 1` (NONE). Le transtypage `(byte)` est nécessaire car `1` est un `int`. |
| 58 | `check("accessType NONE fourni par le metastore -> respecté", AtelierAccessType.hasTableCapability(forcedNone, read), false);` | La valeur du metastore doit être respectée : lecture refusée (`false`). |
| 60 | `Table forcedRo = table("EXTERNAL_TABLE", null);` | Cas 5 : table externe… |
| 61 | `forcedRo.setAccessType((byte) 2);` | … avec `accessType = 2` (READONLY) fourni par le metastore. |
| 62 | `check("accessType READONLY fourni -> écriture refusée", AtelierAccessType.hasTableCapability(forcedRo, write), false);` | L'écriture doit être refusée. |
| 64 | `check("OBJCAPABILITIES EXTREAD,EXTWRITE -> READWRITE",` | Cas 6 : `OBJCAPABILITIES` exige `EXTREAD, extwrite` (espace et minuscules volontaires pour tester la normalisation)… |
| 65 | `AtelierAccessType.getTableAccessType(table("EXTERNAL_TABLE", "EXTREAD, extwrite")), "READWRITE");` | … le libellé attendu est `"READWRITE"`. |
| 66 | `check("OBJCAPABILITIES inconnue -> NONE",` | Cas 7 : capacité exigée inconnue d'Impala (`SPARKWRITE`)… |
| 67 | `AtelierAccessType.getTableAccessType(table("MANAGED_TABLE", "SPARKWRITE")), "NONE");` | … le libellé attendu est `"NONE"`. |
| 68 | `check("capacité NONE demandée -> toujours refusée",` | Cas 8 : demander la capacité NONE (masque 1)… |
| 69 | `AtelierAccessType.hasTableCapability(ext, (byte) 1), false);` | … doit toujours renvoyer `false`. |
| 71 | `// MetastoreShim patché : appel direct des deux méthodes statiques` | Commentaire : la suite teste le `MetastoreShim` patché. |
| 72 | `if (args.length > 0 && "--shim".equals(args[0])) {` | Ne s'exécute que si le premier argument vaut `--shim` (second appel par `build-patch.sh`). Écrire `"--shim".equals(args[0])` évite tout `NullPointerException`. |
| 73 | `Class<?> shim = Class.forName("org.apache.impala.compat.MetastoreShim", false,` | Charge la classe `MetastoreShim` par son nom. Le deuxième argument `false` demande de **ne pas initialiser** la classe (ses blocs `static` ne s'exécutent pas encore)… |
| 74 | `AtelierAccessTypeSelfTest.class.getClassLoader());` | … avec le même chargeur de classes que le test (le classpath contient le jar patché). |
| 75 | `Method has = shim.getMethod("hasTableCapability", Table.class, byte.class);` | Récupère par réflexion la méthode publique `hasTableCapability(Table, byte)` ; `byte.class` désigne le type primitif. |
| 76 | `Method label = shim.getMethod("getTableAccessType", Table.class);` | Récupère la méthode `getTableAccessType(Table)`. |
| 77 | `try {` | Bloc `try` : l'invocation peut échouer si `MetastoreShim` a besoin du reste d'Impala pour s'initialiser. |
| 78 | `check("MetastoreShim.hasTableCapability patché", has.invoke(null, ext, read), true);` | Appelle la méthode statique (`invoke(null, …)` : pas d'instance) sur la table externe avec le masque de lecture ; `true` attendu. |
| 79 | `check("MetastoreShim.getTableAccessType patché", label.invoke(null, ext), "READWRITE");` | Appelle `getTableAccessType` ; `"READWRITE"` attendu. |
| 80 | `} catch (java.lang.reflect.InvocationTargetException e) {` | Intercepte `InvocationTargetException` : la méthode appelée (ou l'initialisation de la classe) a levé une exception. |
| 81–82 | `// L'initialisation statique de MetastoreShim peut exiger tout Impala :`<br>`// dans ce cas, la vérification par javap (build-patch.sh) fait foi.` | Commentaire : si l'initialisation statique de `MetastoreShim` exige tout Impala, on s'appuie sur la vérification du bytecode par `javap` faite dans `build-patch.sh`. |
| 83 | `System.out.println("  [--] appel direct de MetastoreShim impossible hors d'Impala ("` | Affiche un avertissement `[--]` (ni OK ni KO)… |
| 84 | `+ e.getCause() + ") : vérification par javap");` | … avec la cause réelle (`e.getCause()`) ; le test n'est pas compté en échec. |
| 85 | `} catch (ExceptionInInitializerError \| NoClassDefFoundError e) {` | Multi-catch (Java 7+) : intercepte aussi `ExceptionInInitializerError` (exception dans un bloc `static`) ou `NoClassDefFoundError` (classe dépendante absente). |
| 86 | `System.out.println("  [--] appel direct de MetastoreShim impossible hors d'Impala ("` | Même avertissement… |
| 87 | `+ e + ") : vérification par javap");` | … avec l'erreur elle-même. |
| 88 | `}` | Fin du bloc `try`/`catch`. |
| 89 | `}` | Fin du `if` `--shim`. |
| 91 | `if (failures > 0) {` | S'il y a eu au moins un échec… |
| 92 | `System.out.println("ÉCHEC : " + failures + " vérification(s) en erreur");` | … affiche le nombre de vérifications en erreur… |
| 93 | `System.exit(1);` | … et quitte avec le code retour 1, ce qui fait échouer le build. |
| 94 | `}` | Fin du `if`. |
| 95 | `System.out.println("Auto-test réussi");` | Sinon, affiche le succès (code retour 0 implicite). |
| 96 | `}` | Fin de la méthode `main`. |
| 97 | `}` | Fin de la classe. |

## À retenir

- Le test est lancé **pendant le build** de l'image : un code retour non nul interrompt tout.
- Il s'exécute contre la vraie classe `Table` de l'image, pas contre une copie.
- La réflexion (`Class.forName(…, false, …)`, `getMethod`, `invoke`) permet d'appeler `MetastoreShim` sans dépendre de lui à la compilation.
