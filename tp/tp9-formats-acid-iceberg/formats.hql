-- =============================================================================
-- TP9 (optionnel) — partie A : formats de fichiers et compression sous Hive 4
-- Les blocs « -- [n] » correspondent aux paragraphes du notebook.
-- Prérequis : fichiers clients déposés dans /data/tp9/brut (paragraphe A.1).
-- =============================================================================

-- [1] base et table brute : le schéma s'applique à la lecture, tout en STRING
CREATE DATABASE IF NOT EXISTS tp9 COMMENT 'TP9 : formats, compression, ACID, Iceberg';

CREATE EXTERNAL TABLE IF NOT EXISTS tp9.clients_brut (
  id STRING, nom STRING, ville STRING, ca STRING,
  segment STRING, canal STRING, date_inscription STRING)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ';'
STORED AS TEXTFILE
LOCATION '/data/tp9/brut'
TBLPROPERTIES ('skip.header.line.count' = '1');

-- vue typée : lignes valides seulement (identifiant, ville renseignée, CA numérique)
CREATE VIEW IF NOT EXISTS tp9.clients_propres AS
SELECT id, trim(nom) AS nom, upper(trim(ville)) AS ville,
       CAST(ca AS DECIMAL(12,2)) AS ca, lower(trim(segment)) AS segment,
       lower(trim(canal)) AS canal, date_inscription
FROM tp9.clients_brut
WHERE id RLIKE '^C[0-9]{6}$'
  AND trim(ville) <> ''
  AND ca RLIKE '^[0-9]+(\\.[0-9]+)?$';

-- [2] jeu de mesure : chaque ligne valide est dupliquée 20 fois (≈ 720 000 lignes)
CREATE EXTERNAL TABLE IF NOT EXISTS tp9.ventes_csv (
  id_vente STRING, id STRING, nom STRING, ville STRING,
  segment STRING, canal STRING, ca DECIMAL(12,2), lot INT)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ';'
STORED AS TEXTFILE
LOCATION '/data/tp9/formats/csv';

INSERT OVERWRITE TABLE tp9.ventes_csv
SELECT concat(c.id, '-', lpad(CAST(t.i AS STRING), 2, '0')), c.id, c.nom, c.ville,
       c.segment, c.canal, c.ca, t.i
FROM tp9.clients_propres c
LATERAL VIEW posexplode(split(space(19), ' ')) t AS i, x;

-- [3] même contenu, texte compressé en gzip (fichiers .gz : NON découpables)
CREATE EXTERNAL TABLE IF NOT EXISTS tp9.ventes_csv_gz (
  id_vente STRING, id STRING, nom STRING, ville STRING,
  segment STRING, canal STRING, ca DECIMAL(12,2), lot INT)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ';'
STORED AS TEXTFILE
LOCATION '/data/tp9/formats/csv_gz';

SET hive.exec.compress.output=true;
SET mapreduce.output.fileoutputformat.compress.codec=org.apache.hadoop.io.compress.GzipCodec;
INSERT OVERWRITE TABLE tp9.ventes_csv_gz SELECT * FROM tp9.ventes_csv;
SET hive.exec.compress.output=false;

-- [4] format colonne ORC, compression Zstandard
CREATE EXTERNAL TABLE IF NOT EXISTS tp9.ventes_orc (
  id_vente STRING, id STRING, nom STRING, ville STRING,
  segment STRING, canal STRING, ca DECIMAL(12,2), lot INT)
STORED AS ORC
LOCATION '/data/tp9/formats/orc_zstd'
TBLPROPERTIES ('orc.compress' = 'ZSTD');

INSERT OVERWRITE TABLE tp9.ventes_orc SELECT * FROM tp9.ventes_csv;

-- [5] format colonne Parquet, compression Snappy
CREATE EXTERNAL TABLE IF NOT EXISTS tp9.ventes_parquet (
  id_vente STRING, id STRING, nom STRING, ville STRING,
  segment STRING, canal STRING, ca DECIMAL(12,2), lot INT)
STORED AS PARQUET
LOCATION '/data/tp9/formats/parquet_snappy'
TBLPROPERTIES ('parquet.compression' = 'SNAPPY');

INSERT OVERWRITE TABLE tp9.ventes_parquet SELECT * FROM tp9.ventes_csv;

-- [6] contrôle : même nombre de lignes et même CA dans les quatre tables
SELECT 'csv' AS format, COUNT(*) AS lignes, SUM(ca) AS ca_total FROM tp9.ventes_csv
UNION ALL SELECT 'csv_gz', COUNT(*), SUM(ca) FROM tp9.ventes_csv_gz
UNION ALL SELECT 'orc_zstd', COUNT(*), SUM(ca) FROM tp9.ventes_orc
UNION ALL SELECT 'parquet_snappy', COUNT(*), SUM(ca) FROM tp9.ventes_parquet;
