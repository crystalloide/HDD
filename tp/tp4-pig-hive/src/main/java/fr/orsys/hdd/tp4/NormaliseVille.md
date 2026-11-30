# `NormaliseVille.java` — explication ligne à ligne

**Fichier source** : `tp/tp4-pig-hive/src/main/java/fr/orsys/hdd/tp4/NormaliseVille.java`  
**En bref** : UDF Pig (fonction Java appelée depuis un script Pig Latin) qui normalise un nom de ville.

## Rôle du programme

Une **UDF** (User Defined Function) étend Pig Latin avec du code Java. Celle-ci applique la règle de normalisation commune au lab (même règle que `Villes` du TP1 et que la version PySpark du TP5) : accents retirés, espaces nettoyés, majuscules. Différence avec `Villes.normalise` : une chaîne vide ou absente renvoie `null`, ce qui permet de filtrer en Pig avec `IS NOT NULL`.

Utilisation dans `referentiel_clients.pig` :

```pig
REGISTER '/tmp/hdd/tp4/udfs.jar';
DEFINE NormaliseVille fr.orsys.hdd.tp4.NormaliseVille();
b = FOREACH a GENERATE NormaliseVille(ville);
```

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp4;` | Déclare le paquetage `fr.orsys.hdd.tp4` ; le nom complet de la classe est utilisé dans l'instruction Pig `DEFINE`. |
| 3 | `import java.io.IOException;` | Importe `IOException`, déclarée par `exec` (contrat de `EvalFunc`). |
| 4 | `import java.text.Normalizer;` | Importe `Normalizer` (normalisation Unicode). |
| 5 | `import java.util.Locale;` | Importe `Locale`. |
| 7 | `import org.apache.pig.EvalFunc;` | Importe `EvalFunc`, classe de base des fonctions d'évaluation Pig (une valeur calculée par tuple). |
| 8 | `import org.apache.pig.data.Tuple;` | Importe `Tuple`, la structure qui transporte les arguments passés à la fonction. |
| 10–20 | `/**`<br>`* UDF Pig (Pig appelle Java) : normalise un nom de ville.`<br>`* "  saint-étienne " -> "SAINT-ETIENNE" ; chaîne vide ou absente -> null.`<br>`*`<br>`* Utilisation dans un script :`<br>`*   REGISTER '/tmp/hdd/tp4/udfs.jar';`<br>`*   DEFINE NormaliseVille fr.orsys.hdd.tp4.NormaliseVille();`<br>`*   b = FOREACH a GENERATE NormaliseVille(ville);`<br>`*`<br>`* Même règle que le mapper de collecte du TP1 et que la version PySpark du TP5.`<br>`*/` | Javadoc : rôle de l'UDF, exemple de transformation (`"  saint-étienne "` → `"SAINT-ETIENNE"`, vide → `null`), déclaration dans un script Pig, et rappel de la règle commune au lab. |
| 21 | `public class NormaliseVille extends EvalFunc<String> {` | Déclare `NormaliseVille`, sous-classe de `EvalFunc<String>` : le paramètre de type indique que la fonction renvoie une chaîne (type Pig `chararray`). |
| 23 | `@Override` | Redéfinition de `exec`. |
| 24 | `public String exec(Tuple in) throws IOException {` | `exec` est appelée par Pig pour chaque enregistrement ; le tuple `in` contient les arguments écrits dans le script (ici, un seul : la ville). |
| 25 | `if (in == null \|\| in.size() == 0 \|\| in.get(0) == null) {` | Cas limites : tuple absent, tuple sans argument, ou premier argument `null` (champ vide dans le fichier)… |
| 26 | `return null;` | … la fonction renvoie `null` (valeur nulle Pig). |
| 27 | `}` | Fin du `if`. |
| 28 | `String v = Normalizer.normalize(in.get(0).toString(), Normalizer.Form.NFD)` | Récupère le premier argument, le convertit en chaîne et applique la décomposition Unicode NFD (lettres accentuées → lettre de base + diacritique)… |
| 29 | `.replaceAll("\\p{M}+", "")` | … supprime les diacritiques (catégorie Unicode « Mark », `\\p{M}`)… |
| 30 | `.trim()` | … retire les espaces de début et de fin… |
| 31 | `.replaceAll("\\s+", " ")` | … remplace toute suite de blancs par un seul espace… |
| 32 | `.toUpperCase(Locale.ROOT);` | … et passe en majuscules avec `Locale.ROOT`. Les appels sont enchaînés car chacun renvoie une nouvelle chaîne. |
| 33 | `return v.isEmpty() ? null : v;` | Renvoie `null` si le résultat est vide, sinon la ville normalisée. |
| 34 | `}` | Fin de `exec`. |
| 35 | `}` | Fin de la classe. |

## À retenir

- Une UDF Pig d'évaluation hérite de `EvalFunc<T>` et implémente `exec(Tuple)`.
- Les arguments arrivent dans un `Tuple` : toujours prévoir les cas `null`.
- Renvoyer `null` est la façon idiomatique de signaler « pas de valeur » en Pig.
- Côté script : `REGISTER` (le jar) puis `DEFINE` (un alias pour la fonction).
