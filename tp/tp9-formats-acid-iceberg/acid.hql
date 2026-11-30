-- =============================================================================
-- TP9 (optionnel) — partie B : tables transactionnelles (ACID) sous Hive 4
-- Prérequis côté serveur (déjà réglés dans hive-conf/hive-site.xml du lab) :
--   hive.support.concurrency=true
--   hive.txn.manager=org.apache.hadoop.hive.ql.lockmgr.DbTxnManager
--   hive.compactor.worker.threads >= 1   (sinon les compactions restent « initiated »)
--   hive.compactor.check.interval=30s    (passage de l'Initiator du Metastore)
-- ACID complet (UPDATE, DELETE, MERGE) : format ORC obligatoire.
-- =============================================================================

-- [1] table ACID : ORC + propriété transactional ; INSERT OVERWRITE la remet à zéro
CREATE TABLE IF NOT EXISTS tp9.clients_acid (
  id STRING, nom STRING, ville STRING, segment STRING, ca DECIMAL(12,2))
STORED AS ORC
TBLPROPERTIES ('transactional' = 'true');

INSERT OVERWRITE TABLE tp9.clients_acid
SELECT id, max(nom), max(ville), max(segment), CAST(sum(ca) AS DECIMAL(12,2))
FROM tp9.clients_propres
GROUP BY id;

-- [2] modifications ligne à ligne sur des fichiers immuables
-- droit à l'effacement (RGPD, art. 17) : supprimer un client
DELETE FROM tp9.clients_acid WHERE id = 'C000043';
-- déménagement d'un client
UPDATE tp9.clients_acid SET ville = 'NANTES' WHERE id = 'C000001';

-- [3] lot de modifications : mise à jour, suppression, création
DROP TABLE IF EXISTS tp9.maj_clients;
CREATE TABLE tp9.maj_clients (
  id STRING, nom STRING, ville STRING, segment STRING, ca DECIMAL(12,2), op STRING)
STORED AS ORC;
INSERT INTO TABLE tp9.maj_clients VALUES
  ('C000002', 'Client mis a jour', 'LILLE', 'professionnel', 999.99, 'U'),
  ('C000003', NULL, NULL, NULL, NULL, 'D'),
  ('C999001', 'Nouveau client', 'DIJON', 'particulier', 120.00, 'I');

-- [4] MERGE : les trois opérations en une seule transaction
MERGE INTO tp9.clients_acid AS c
USING tp9.maj_clients AS m
ON c.id = m.id
WHEN MATCHED AND m.op = 'D' THEN DELETE
WHEN MATCHED THEN UPDATE SET nom = m.nom, ville = m.ville, segment = m.segment, ca = m.ca
WHEN NOT MATCHED AND m.op = 'I' THEN INSERT VALUES (m.id, m.nom, m.ville, m.segment, m.ca);

-- [5] vérification
SELECT id, nom, ville, segment, ca FROM tp9.clients_acid
WHERE id IN ('C000001', 'C000002', 'C000003', 'C000043', 'C999001')
ORDER BY id;

-- [6] compaction majeure : fusion des répertoires delta_ et delete_delta_ dans un base_
-- En production : ALTER TABLE tp9.clients_acid COMPACT 'major'
-- Dans le lab, cette commande échoue (notebook TP9, B.8) : la compaction est programmée
-- par l'Initiator du Metastore. Seuil de la table abaissé à 0 : tout delta suffit.
ALTER TABLE tp9.clients_acid SET TBLPROPERTIES (
  'compactorthreshold.hive.compactor.delta.pct.threshold' = '0');
-- écriture témoin : l'Initiator n'examine que les tables modifiées depuis son dernier passage
UPDATE tp9.clients_acid SET ca = ca WHERE id = 'C000001';
