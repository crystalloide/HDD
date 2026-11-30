# `CreerCatalogue.java` — explication ligne à ligne

**Fichier source** : `tp/tp3-hbase/src/main/java/fr/orsys/hdd/tp3/CreerCatalogue.java`  
**En bref** : Crée la table HBase `catalogue` en Java (API à builders), équivalent de la commande du shell HBase.

## Rôle du programme

Variante Java de `creer_catalogue.hbase` :

```
create 'catalogue', {NAME => 'info', VERSIONS => 3}, 'stock'
```

Le programme est **idempotent** : si la table existe déjà, il ne fait rien. Il utilise l'API à builders (`TableDescriptorBuilder`, `ColumnFamilyDescriptorBuilder`) des versions 2.x et 3.x de HBase.

Lancement : `java -cp "$(hbase classpath):catalogue.jar" fr.orsys.hdd.tp3.CreerCatalogue`

## Explication ligne à ligne

> Les lignes vides sont omises. Les numéros correspondent au fichier `.java` d'origine.

| Ligne | Code | Explication |
|---:|---|---|
| 1 | `package fr.orsys.hdd.tp3;` | Déclare le paquetage `fr.orsys.hdd.tp3`. |
| 3 | `import java.io.IOException;` | Importe `IOException`, levée par les opérations HBase. |
| 5 | `import org.apache.hadoop.conf.Configuration;` | Importe `Configuration` (configuration Hadoop/HBase). |
| 6 | `import org.apache.hadoop.hbase.HBaseConfiguration;` | Importe `HBaseConfiguration`, qui charge `hbase-default.xml` et `hbase-site.xml` (adresse du quorum ZooKeeper, etc.). |
| 7 | `import org.apache.hadoop.hbase.client.Admin;` | Importe `Admin`, l'interface d'administration (création, suppression, description de tables). |
| 8 | `import org.apache.hadoop.hbase.client.ColumnFamilyDescriptorBuilder;` | Importe `ColumnFamilyDescriptorBuilder`, constructeur de la description d'une famille de colonnes. |
| 9 | `import org.apache.hadoop.hbase.client.Connection;` | Importe `Connection`, connexion « lourde » au cluster, à partager et à fermer. |
| 10 | `import org.apache.hadoop.hbase.client.ConnectionFactory;` | Importe `ConnectionFactory`, qui crée les connexions. |
| 11 | `import org.apache.hadoop.hbase.client.TableDescriptor;` | Importe `TableDescriptor`, description immuable d'une table. |
| 12 | `import org.apache.hadoop.hbase.client.TableDescriptorBuilder;` | Importe `TableDescriptorBuilder`, constructeur de cette description. |
| 14–19 | `/**`<br>`* Variante Java de la création de table (API à builders, HBase 2.x et 3.x) :`<br>`* équivalent de  create 'catalogue', {NAME => 'info', VERSIONS => 3}, 'stock'`<br>`*`<br>`*   java -cp "$(hbase classpath):catalogue.jar" fr.orsys.hdd.tp3.CreerCatalogue`<br>`*/` | Javadoc : variante Java de la commande `create` du shell, API compatible HBase 2.x et 3.x, et ligne de lancement (le classpath HBase est fourni par `hbase classpath`). |
| 20 | `public class CreerCatalogue {` | Déclare la classe `CreerCatalogue`. |
| 22 | `public static void main(String[] args) throws IOException {` | Point d'entrée ; les `IOException` remontent. |
| 23 | `Configuration conf = HBaseConfiguration.create();` | Crée la configuration HBase à partir des fichiers trouvés dans le classpath. |
| 24 | `try (Connection cnx = ConnectionFactory.createConnection(conf);` | `try`-avec-ressources : ouvre la connexion au cluster… |
| 25 | `Admin admin = cnx.getAdmin()) {` | … et obtient l'objet `Admin`. Les deux seront fermés automatiquement à la fin du bloc, même en cas d'erreur. |
| 26 | `if (admin.tableExists(Catalogue.TABLE)) {` | Si la table existe déjà… |
| 27 | `System.out.println("La table " + Catalogue.TABLE + " existe déjà : rien à faire.");` | … affiche un message… |
| 28 | `return;` | … et s'arrête (les ressources sont tout de même fermées). C'est ce qui rend le programme idempotent. |
| 29 | `}` | Fin du `if`. |
| 30 | `TableDescriptor td = TableDescriptorBuilder.newBuilder(Catalogue.TABLE)` | Commence la description de la table `catalogue`… |
| 31 | `.setColumnFamily(ColumnFamilyDescriptorBuilder.newBuilder(Catalogue.INFO)` | … ajoute la famille `info`, construite avec son propre builder… |
| 32 | `.setMaxVersions(3).build())` | … qui conserve **3 versions** par cellule (`setMaxVersions(3)`), puis `build()` produit la description de la famille. |
| 33 | `.setColumnFamily(ColumnFamilyDescriptorBuilder.of("stock"))` | Ajoute la famille `stock` avec les réglages par défaut (`of("stock")` : 1 version). |
| 34 | `.build();` | `build()` produit la description finale (immuable) de la table. |
| 35 | `admin.createTable(td);` | Crée la table sur le cluster. |
| 36 | `System.out.println("Table " + Catalogue.TABLE + " créée.");` | Confirme la création. |
| 37 | `}` | Fin du `try` : fermeture de `admin` puis de `cnx`. |
| 38 | `}` | Fin de `main`. |
| 39 | `}` | Fin de la classe. |

## À retenir

- Patron HBase : `HBaseConfiguration.create()` → `ConnectionFactory.createConnection()` → `getAdmin()` / `getTable()`, le tout dans un `try`-avec-ressources.
- Le nombre de versions se règle **par famille** de colonnes.
- Tester `tableExists` rend la création rejouable sans erreur.
