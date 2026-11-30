# `PatchMetastoreShim.java` — explication ligne à ligne

**Fichier source** : `impala/patch/PatchMetastoreShim.java`  
**En bref** : Outil de build qui réécrit, avec Javassist, le corps de deux méthodes de `MetastoreShim` pour qu'elles délèguent à `AtelierAccessType`.

## Rôle du programme

Plutôt que de recompiler Impala, on modifie directement le **bytecode** de la classe `org.apache.impala.compat.MetastoreShim` contenue dans le jar `impala-frontend`. La bibliothèque **Javassist** permet de charger une classe compilée, de remplacer le corps d'une méthode par du code source Java (compilé à la volée) et d'écrire le nouveau `.class`.

Seules les deux méthodes qui lisent `Table.accessType` sont touchées ; le reste de la classe est inchangé. `build-patch.sh` ajoute ensuite le `.class` produit au jar, puis vérifie avec `javap` que les appels à `AtelierAccessType` sont bien présents.

Lancement : `java -cp <javassist>:<helper>:<jars Impala> PatchMetastoreShim <dossier_sortie>`.

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1–7 | `/*`<br>`* Atelier : remplace, dans org.apache.impala.compat.MetastoreShim (jar`<br>`* impala-frontend), le corps des deux seules méthodes qui lisent`<br>`* Table.accessType, pour qu'elles délèguent à AtelierAccessType.`<br>`* Le reste de la classe est inchangé (Javassist ne recompile que ces corps).`<br>`* Usage : java -cp <javassist>:<helper>:<jars Impala> PatchMetastoreShim <dossier_sortie>`<br>`*/` | Commentaire d'en-tête : rôle (remplacer le corps de `hasTableCapability` et `getTableAccessType` dans `MetastoreShim`), portée (le reste de la classe n'est pas recompilé) et ligne de commande d'utilisation. |
| 8 | `import javassist.ClassPool;` | Importe `ClassPool`, le « dépôt » de classes de Javassist : il retrouve les `.class` dans le classpath. |
| 9 | `import javassist.CtClass;` | Importe `CtClass` (« compile-time class ») : représentation modifiable d'une classe compilée. |
| 10 | `import javassist.CtMethod;` | Importe `CtMethod` : représentation modifiable d'une méthode. |
| 12 | `public class PatchMetastoreShim {` | Déclare la classe publique `PatchMetastoreShim` (paquetage par défaut). |
| 13 | `public static void main(String[] args) throws Exception {` | Point d'entrée ; `throws Exception` laisse remonter les erreurs Javassist (`NotFoundException`, `CannotCompileException`…) et fait échouer le build. |
| 14 | `if (args.length != 1) {` | Vérifie qu'un et un seul argument (le dossier de sortie) est fourni. |
| 15 | `System.err.println("usage : PatchMetastoreShim <dossier_sortie>");` | Sinon, affiche l'usage sur la sortie d'erreur… |
| 16 | `System.exit(2);` | … et quitte avec le code 2 (erreur d'utilisation). |
| 17 | `}` | Fin du `if`. |
| 18 | `ClassPool pool = ClassPool.getDefault();` | Récupère le `ClassPool` par défaut, qui cherche les classes dans le classpath de la JVM courante (jars Impala, classe d'aide, Javassist). |
| 19 | `CtClass shim = pool.get("org.apache.impala.compat.MetastoreShim");` | Charge la représentation modifiable de `MetastoreShim` (lue dans le jar `impala-frontend`). |
| 20 | `CtClass table = pool.get("org.apache.hadoop.hive.metastore.api.Table");` | Charge la représentation de `Table`, nécessaire pour décrire la signature des méthodes recherchées. |
| 22 | `CtMethod has = shim.getDeclaredMethod("hasTableCapability",` | Recherche la méthode `hasTableCapability` déclarée dans `MetastoreShim`… |
| 23 | `new CtClass[] {table, CtClass.byteType});` | … dont les paramètres sont exactement `(Table, byte)` ; `CtClass.byteType` représente le type primitif `byte`. |
| 24 | `has.setBody("{ return org.apache.impala.compat.AtelierAccessType"` | Remplace son corps par un nouveau code source. `$1` et `$2` sont la syntaxe Javassist pour le 1er et le 2e paramètre de la méthode… |
| 25 | `+ ".hasTableCapability($1, $2); }");` | … le corps devient : `return AtelierAccessType.hasTableCapability($1, $2);` (nom de classe complet, car Javassist ne connaît pas les imports). |
| 27 | `CtMethod label = shim.getDeclaredMethod("getTableAccessType", new CtClass[] {table});` | Recherche la méthode `getTableAccessType(Table)`. |
| 28 | `label.setBody("{ return org.apache.impala.compat.AtelierAccessType"` | Remplace son corps… |
| 29 | `+ ".getTableAccessType($1); }");` | … par `return AtelierAccessType.getTableAccessType($1);`. |
| 31 | `shim.writeFile(args[0]);` | Écrit le `.class` modifié dans le dossier de sortie (`args[0]`), dans l'arborescence du paquetage : `org/apache/impala/compat/MetastoreShim.class`. |
| 32 | `System.out.println("MetastoreShim patché : hasTableCapability, getTableAccessType -> AtelierAccessType");` | Affiche un message de confirmation. |
| 33 | `}` | Fin de la méthode `main`. |
| 34 | `}` | Fin de la classe. |

## À retenir

- Javassist modifie le **bytecode** sans le code source d'origine : on ne remplace que les corps de méthode visés.
- `$1`, `$2`… désignent les paramètres dans le code injecté ; il faut utiliser des noms de classes complets.
- Le résultat est contrôlé ensuite par `build-patch.sh` (`javap -c`, versions de bytecode, auto-test `--shim`).
