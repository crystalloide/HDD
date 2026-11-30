# `Villes.java` — explication ligne à ligne

**Fichier source** : `tp/tp1-mapreduce/src/main/java/fr/orsys/hdd/tp1/Villes.java`  
**En bref** : Règle unique de normalisation des noms de ville (sans accents, espaces nettoyés, majuscules), partagée par tout le lab.

## Rôle du programme

La même règle est appliquée par le mapper de collecte (TP1), l'UDF Pig `NormaliseVille` (TP4) et la version PySpark (TP5), pour que les résultats soient comparables d'un outil à l'autre.

Exemple : `"  saint-étienne "` → `"SAINT-ETIENNE"`.

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp1;` | Déclare le paquetage `fr.orsys.hdd.tp1`. |
| 3 | `import java.text.Normalizer;` | Importe `Normalizer`, qui applique les formes de normalisation Unicode. |
| 4 | `import java.util.Locale;` | Importe `Locale`. |
| 6–11 | `/**`<br>`* Règle de normalisation des villes, commune à tout le lab`<br>`* (mapper de collecte, UDF Pig NormaliseVille, version PySpark) :`<br>`* espaces superflus retirés, accents retirés, majuscules.`<br>`* "  saint-étienne " -> "SAINT-ETIENNE"`<br>`*/` | Javadoc : la règle est commune au mapper de collecte, à l'UDF Pig et au script PySpark ; elle retire espaces superflus et accents et passe en majuscules ; exemple à l'appui. |
| 12 | `public final class Villes {` | Déclare la classe publique et `final` `Villes` (classe utilitaire). |
| 14 | `private Villes() { }` | Constructeur privé : pas d'instanciation. |
| 16 | `public static String normalise(String brute) {` | Méthode publique statique `normalise` : prend la ville brute, renvoie la ville normalisée. |
| 17 | `if (brute == null) {` | Si la valeur est `null`… |
| 18 | `return "";` | … renvoie une chaîne vide (le mapper la rejettera comme `VILLE_ABSENTE`). |
| 19 | `}` | Fin du `if`. |
| 20 | `String sansAccents = Normalizer.normalize(brute, Normalizer.Form.NFD)` | Normalisation Unicode **NFD** (décomposition) : chaque lettre accentuée devient la lettre de base suivie d'un caractère « diacritique » séparé (`é` → `e` + accent aigu combinant)… |
| 21 | `.replaceAll("\\p{M}+", "");` | … puis suppression de tous ces diacritiques : `\\p{M}` désigne la catégorie Unicode « Mark », `+` une suite d'un ou plusieurs. |
| 22 | `return sansAccents.trim().replaceAll("\\s+", " ").toUpperCase(Locale.ROOT);` | Supprime les espaces de début et de fin (`trim`), remplace toute suite de blancs par un seul espace (`\\s+`), puis passe en majuscules avec `Locale.ROOT` (comportement identique quelle que soit la langue du serveur). |
| 23 | `}` | Fin de `normalise`. |
| 24 | `}` | Fin de la classe. |

## À retenir

- Retirer les accents en Java : `Normalizer.normalize(s, NFD)` puis `replaceAll("\\p{M}+", "")`.
- Centraliser une règle métier dans une seule classe garantit la cohérence entre MapReduce, Pig et les autres traitements.
