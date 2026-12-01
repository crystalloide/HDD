### Images partagées (pour une salle sans bon débit internet)

#### 1°) Construire les images une fois :

```bash
docker save $(docker images --format '{{.Repository}}:{{.Tag}}' | grep -E '^hdd-lab|apache/impala|postgres|zookeeper') | gzip > hdd-images.tgz
```

Récupérer ce fichier tgz avec WinSCP ( ex. si l'image Ubuntu tourne sous HyperV)

Récupérer ce fichier ' ex. si Ubuntu dans WSL2 ) : 
```bash
cp -r '/home/user/HDD/hdd-images.tgz' '/mnt/f/Formation/Hadoop HDD - Dévt - 3 jours/05. Images docker/hdd-images.tgz' 
```


#### 2°) Puis distribuer sur le poste stagiaire :

Exemple pour Unbuntu dans WSL2 : 
```bash
cp -r '/mnt/f/Formation/Hadoop HDD - Dévt - 3 jours/05. Images docker/hdd-images.tgz' ~/HDD/
```

```bash
# sur chaque poste :  
gunzip -c hdd-images.tgz | docker load
```


#### Autre exemple pour Ubuntu dans WSL2 : 
```bash
cp -r '/mnt/e/Formation/Hadoop HDD - Dévt - 3 jours/05. Images docker/hdd-images.tgz' ~/HDD/
```
```bash
gunzip -c hdd-images.tgz | docker load
```

#### Ou encore si le zip est sur "E\Formation\Hadoop HDD - Dévt - 3 jours\05. Images docker\hdd-images.tgz" :

```bash
ls '/mnt/e/Formation/Hadoop HDD - Dévt - 3 jours/05. Images docker/hdd-images.tgz'
```
```bash
gunzip -c '/mnt/e/Formation/Hadoop HDD - Dévt - 3 jours/05. Images docker/hdd-images.tgz' | docker load
```
