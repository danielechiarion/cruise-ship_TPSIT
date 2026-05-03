# Thingsboard usage

## On new device

### Create the docker compose

```yaml
services:
  postgres:
    restart: always
    image: "postgres:16"
    ports:
      - "5432:5432"
    environment:
      POSTGRES_DB: thingsboard
      POSTGRES_PASSWORD: postgres
    volumes:
      - postgres-data:/var/lib/postgresql/data
  thingsboard-ce:
    restart: always
    image: "thingsboard/tb-node:4.3.1.1"
    ports:
      - "8080:8080"
      - "7070:7070"
      - "1883:1883"
      - "8883:8883"
      - "5683-5688:5683-5688/udp"
    logging:
      driver: "json-file"
      options:
        max-size: "100m"
        max-file: "10"
    environment:
      TB_SERVICE_ID: tb-ce-node
      SPRING_DATASOURCE_URL: jdbc:postgresql://postgres:5432/thingsboard
    depends_on:
      - postgres

volumes:
  postgres-data:
    name: tb-postgres-data
    driver: local
```

### Initialize database schema & system assets

Before you start ThingsBoard, initialize the database schema and load built-in assets by running:

```bash
docker compose run --rm -e INSTALL_TB=true -e LOAD_DEMO=true thingsboard-ce
```

### Start the platform & tail logs

Bring up all containers in detached mode, then follow the ThingsBoard logs (use PowerShell for the command below):

```bash
docker compose up -d; docker compose logs -f thingsboard-ce
```

## Volume backup

I'll provide a backup approach instead:

**Two methods to back up `thingsboard-cruise-ship`:**

**Method 1: Tar archive (recommended for portability)**
```bash
docker run --rm -v thingsboard-cruise-ship:/volume -v ~/docker-backups:/backup \
  alpine tar czf /backup/thingsboard-cruise-ship-$(date +%Y%m%d).tar.gz -C /volume .
```
This creates a compressed archive in `~/docker-backups/`. Restore with `docker run --rm -v <volume>:/volume -v ~/docker-backups:/backup alpine tar xzf /backup/<file>.tar.gz -C /volume`.

**Method 2: Volume clone (for quick restore)**
```bash
docker volume create thingsboard-cruise-ship-backup
docker run --rm -v thingsboard-cruise-ship:/source -v thingsboard-cruise-ship-backup:/dest \
  alpine cp -r /source/* /dest/
```
Creates an identical volume you can mount to any container.

**Method 3: Direct filesystem backup (if running locally)**
```bash
sudo tar czf ~/thingsboard-cruise-ship-backup.tar.gz \
  /var/lib/docker/volumes/thingsboard-cruise-ship/_data
```

Method 1 is portable across machines. Method 2 is fastest for local recovery. Method 3 requires sudo but is direct filesystem access.

Let me know if you have any questions!
