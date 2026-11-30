-- =============================================================================
-- TP9 (optionnel) — partie C : table Apache Iceberg sous Hive 4
-- Chaque écriture crée un instantané (snapshot) : historique, voyage dans le temps.
-- =============================================================================

-- [1] table Iceberg (format v2 : suppressions ligne à ligne) alimentée depuis la table ACID
DROP TABLE IF EXISTS tp9.clients_ice;
CREATE TABLE tp9.clients_ice (
  id STRING, nom STRING, ville STRING, segment STRING, ca DECIMAL(12,2))
STORED BY ICEBERG
STORED AS PARQUET
TBLPROPERTIES ('format-version' = '2');

INSERT INTO tp9.clients_ice
SELECT id, nom, ville, segment, ca FROM tp9.clients_acid;

-- [2] deux écritures de plus : une suppression (RGPD) et une création
DELETE FROM tp9.clients_ice WHERE id = 'C000044';
INSERT INTO tp9.clients_ice VALUES ('C999002', 'Client Iceberg', 'NICE', 'entreprise', 4500.00);

-- [3] historique des instantanés (table de métadonnées)
SELECT snapshot_id, committed_at, operation
FROM tp9.clients_ice.snapshots
ORDER BY committed_at;

-- [4] voyage dans le temps : remplacer <snapshot_id> par l'identifiant du PREMIER instantané
SELECT COUNT(*) AS lignes FROM tp9.clients_ice FOR SYSTEM_VERSION AS OF <snapshot_id>;
SELECT COUNT(*) AS lignes FROM tp9.clients_ice WHERE id = 'C000044';
