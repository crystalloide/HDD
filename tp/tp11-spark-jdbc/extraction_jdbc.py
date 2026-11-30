# -*- coding: utf-8 -*-
"""
TP11 (optionnel) — alimenter la zone brute HDFS depuis une base relationnelle avec Spark JDBC.

    spark-submit --master spark://spark-master:7077 --conf spark.cores.max=2 \\
        --jars /opt/jdbc/postgresql-42.7.7.jar \\
        extraction_jdbc.py complet|incremental <url_jdbc> <utilisateur> <mot_de_passe> <sortie_hdfs>

  complet     : lit tous les clients connus à la date du premier chargement (filigrane
                initial), en 4 lectures parallèles découpées sur la clé « id », et écrit
                du Parquet (mode overwrite) dans <sortie>/lot=complet ;
  incremental : relit le plus grand date_maj déjà chargé (le « filigrane »), ne demande à
                la base que les lignes plus récentes et les ajoute dans <sortie>/lot=increment-<horodatage>.

Les lignes « TP11_... » sont lues par les paragraphes de contrôle du notebook.
"""
import sys
import time

from pyspark.sql import SparkSession, functions as F

FILIGRANE_INITIAL = "2026-11-20 23:59:59"     # date du premier chargement (scénario du TP)
NB_PARTITIONS = 4


def bornes(spark, lecteur, requete):
    """min et max de la clé de découpage, demandés à la base (une seule petite requête)."""
    r = (lecteur().option("dbtable", f"(SELECT MIN(id) AS mini, MAX(id) AS maxi, COUNT(*) AS n FROM ({requete}) q) b")
         .load().collect()[0])
    return r[0], r[1], r[2]                   # par position : la casse des noms dépend de la base


def main():
    if len(sys.argv) != 6 or sys.argv[1] not in ("complet", "incremental"):
        print(__doc__)
        sys.exit(2)
    mode, url, utilisateur, mot_de_passe, sortie = sys.argv[1:]
    spark = SparkSession.builder.appName(f"tp11-extraction-{mode}").getOrCreate()

    def lecteur():
        l = (spark.read.format("jdbc")
             .option("url", url).option("user", utilisateur).option("password", mot_de_passe)
             .option("fetchsize", "10000"))
        if url.startswith("jdbc:postgresql:"):
            # classe du pilote fournie par --jars : on la nomme plutôt que de compter sur
            # l'enregistrement automatique auprès de DriverManager (« No suitable driver »)
            l = l.option("driver", "org.postgresql.Driver")
        return l

    if mode == "complet":
        filigrane = FILIGRANE_INITIAL
        requete = f"SELECT * FROM clients WHERE date_maj <= CAST('{FILIGRANE_INITIAL}' AS TIMESTAMP)"
        lot = "complet"
    else:
        try:
            deja = spark.read.parquet(sortie)
        except Exception:                                   # AnalysisException : chemin absent
            print(f"TP11_ERREUR rien dans {sortie} : lancer d'abord le mode complet")
            spark.stop()
            sys.exit(1)
        filigrane = deja.agg(F.date_format(F.max("date_maj"), "yyyy-MM-dd HH:mm:ss").alias("f")).collect()[0]["f"]
        requete = f"SELECT * FROM clients WHERE date_maj > CAST('{filigrane}' AS TIMESTAMP)"
        lot = "increment-" + time.strftime("%Y%m%d%H%M%S")
    print(f"TP11_FILIGRANE mode={mode} valeur={filigrane}")

    mini, maxi, attendu = bornes(spark, lecteur, requete)
    if attendu == 0:
        print("TP11_EXTRACTION mode=%s lignes=0 (rien de nouveau depuis le filigrane)" % mode)
        spark.stop()
        return

    # Lecture parallèle : Spark génère NB_PARTITIONS requêtes « WHERE id >= a AND id < b »
    df = (lecteur()
          .option("dbtable", f"({requete}) AS c")
          .option("partitionColumn", "id")
          .option("lowerBound", str(mini))
          .option("upperBound", str(maxi + 1))
          .option("numPartitions", str(NB_PARTITIONS))
          .load()
          .withColumn("lot", F.lit(lot)))
    print(f"TP11_PARTITIONS lues_en_parallele={df.rdd.getNumPartitions()} bornes={mini}..{maxi}")

    debut = time.time()
    (df.write.mode("overwrite" if mode == "complet" else "append")
       .partitionBy("lot").parquet(sortie))
    duree = time.time() - debut

    total = spark.read.parquet(sortie)
    par_lot = {r["lot"]: r["count"] for r in total.groupBy("lot").count().collect()}
    print(f"TP11_EXTRACTION mode={mode} lignes={attendu} duree_s={duree:.1f} lot={lot}")
    print(f"TP11_TOTAL lignes={total.count()} lots={len(par_lot)} " +
          " ".join(f"{k}={v}" for k, v in sorted(par_lot.items())))
    spark.stop()


if __name__ == "__main__":
    main()
