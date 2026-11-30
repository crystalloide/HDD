-- =============================================================================
-- TP10 (optionnel) — pour aller plus loin : SQL « en direct » sur la table HBase
-- avec le HBaseStorageHandler (lecture des RegionServers à chaque requête).
--
-- Prérequis : HiveServer2 ET les conteneurs YARN doivent disposer des jars HBase
-- et joindre ZooKeeper. L'image Hive du lab n'est pas préparée pour cela (le TP3
-- passe par un export happybase) : selon l'image, la création de la table ou la
-- requête peut échouer (ClassNotFoundException, délai d'attente ZooKeeper).
-- C'est précisément la contrainte d'exploitation à retenir.
-- =============================================================================
SET hbase.zookeeper.quorum=zookeeper;
SET hbase.zookeeper.property.clientPort=2181;
CREATE DATABASE IF NOT EXISTS tp10;

CREATE EXTERNAL TABLE IF NOT EXISTS tp10.catalogue_hbase (
  id STRING, libelle STRING, categorie STRING, prix STRING, quantite INT, entrepot STRING)
STORED BY 'org.apache.hadoop.hive.hbase.HBaseStorageHandler'
WITH SERDEPROPERTIES (
  'hbase.columns.mapping' = ':key,info:libelle,info:categorie,info:prix,stock:quantite,stock:entrepot')
TBLPROPERTIES ('hbase.table.name' = 'catalogue_bulk');

-- les valeurs ont été écrites en texte (ImportTsv) : lues comme chaînes puis converties ;
-- une valeur écrite en binaire (Bytes.toBytes(long)) exigerait le suffixe #b dans le mapping
SELECT categorie, COUNT(*) AS produits, SUM(quantite) AS stock_total
FROM tp10.catalogue_hbase
GROUP BY categorie
ORDER BY produits DESC;
