#!/bin/bash
# =============================================================================
# TP10 (optionnel) — fabrique un catalogue de 100 000 produits pour le chargement
# massif, à partir des 120 produits du TP3 (libellés, catégories, entrepôts repris
# en boucle, prix et stocks variés). Sortie SANS ligne d'en-tête : ImportTsv
# importerait sinon une ligne de clé « id ».
#
#   bash generer_produits.sh [/opt/data/hdd/catalogue/produits.csv] [100000] > produits_100k.csv
# Format : id;libelle;categorie;prix;quantite;entrepot   (id = P + 6 chiffres)
# =============================================================================
SOURCE="${1:-/opt/data/hdd/catalogue/produits.csv}"
NB="${2:-100000}"
awk -F';' -v nb="$NB" '
  BEGIN { n = 0 }
  NR > 1 { lib[n] = $2; cat[n] = $3; ent[n] = $6; n++ }
  END {
    for (i = 1; i <= nb; i++) {
      k = (i - 1) % n
      prix = 5 + ((i * 7919) % 99500) / 100.0
      qte = (i * 31) % 500
      printf "P%06d;%s;%s;%.2f;%d;%s\n", i, lib[k], cat[k], prix, qte, ent[k]
    }
  }' "$SOURCE"
