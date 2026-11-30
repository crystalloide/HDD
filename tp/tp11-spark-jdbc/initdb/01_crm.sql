-- =============================================================================
-- TP11 (optionnel) — base source « crm » du service crm-db (PostgreSQL 15).
-- Exécuté UNE SEULE FOIS par l'image postgres, au premier démarrage du conteneur
-- (répertoire /docker-entrypoint-initdb.d). Données fictives et reproductibles.
--
--   clients : 200 000 clients connus au 20/11/2026 (date du « premier chargement »)
--           +   1 500 clients créés entre le 26 et le 28/11/2026 (chargement incrémental)
-- =============================================================================

CREATE TABLE clients (
  id          BIGINT        PRIMARY KEY,          -- clé numérique : colonne de découpage Spark
  code_client VARCHAR(10)   NOT NULL,
  nom         VARCHAR(60)   NOT NULL,
  ville       VARCHAR(40)   NOT NULL,
  segment     VARCHAR(20)   NOT NULL,
  ca          NUMERIC(12,2) NOT NULL,
  date_maj    TIMESTAMP     NOT NULL              -- colonne de « filigrane » de l'incrémental
);

INSERT INTO clients
SELECT i,
       'K' || lpad(i::text, 7, '0'),
       'Client ' || i,
       (ARRAY['PARIS','LYON','MARSEILLE','TOULOUSE','NICE','NANTES','STRASBOURG','MONTPELLIER',
              'BORDEAUX','LILLE','RENNES','REIMS','TOULON','GRENOBLE','DIJON','ANGERS',
              'NIMES','CLERMONT-FERRAND','LE HAVRE','AIX-EN-PROVENCE','BESANCON','ORLEANS',
              'ROUEN','EVRY-COURCOURONNES'])[1 + (i * 7) % 24],
       (ARRAY['particulier','professionnel','entreprise'])[1 + i % 3],
       round(((i * 7919) % 500000) / 100.0 + 10, 2),
       TIMESTAMP '2026-01-01 08:00:00' + ((i * 37) % 324) * INTERVAL '1 day' + (i % 600) * INTERVAL '1 minute'
FROM generate_series(1, 200000) AS i;

INSERT INTO clients
SELECT i,
       'K' || lpad(i::text, 7, '0'),
       'Nouveau client ' || i,
       (ARRAY['PARIS','LYON','MARSEILLE','BORDEAUX','LILLE','NANTES'])[1 + i % 6],
       (ARRAY['particulier','professionnel','entreprise'])[1 + i % 3],
       round(((i * 7919) % 300000) / 100.0 + 10, 2),
       TIMESTAMP '2026-11-26 09:00:00' + (i % 3000) * INTERVAL '1 minute'
FROM generate_series(200001, 201500) AS i;

CREATE INDEX clients_date_maj ON clients (date_maj);
ANALYZE clients;
