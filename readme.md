# Student Cafe Preference Graph Clustering

FastAPI + Neo4j Graph Data Science project for analyzing student  cafe preference patterns in Surabaya, Indonesia using fastRP embeddings and K-Means clustering.

---

# Features

* FastAPI REST API for graph data ingestion
* Neo4j 5.x graph database integration
* Docker Compose deployment
* Neo4j Graph Data Science plugin support
* Spatial analysis using WGS-84 coordinates
* fastRP embedding generation
* K-Means clustering pipeline
* Real Surabaya cafe and housing datasets
* Explicit domain-prefixed graph schema
* Graph validation endpoint

---

# Project Structure

```text
student-cafe-preference/
├── core/
│   ├── __init__.py
│   ├── database.py
├── models/
│   ├── __init__.py
│   ├── schemas.py
├── services/
│   ├── __init__.py
│   ├── graph_service.py
├── __init__.py
├── docker-compose.yml
├── Dockerfile
├── main.py
├── requirements.txt
├── .env
└── README.md
```

---

# Dataset Overview

| Dataset          | Count | Description               |
| ---------------- | ----- | ------------------------- |
| Mahasiswa        | 20    | Student profiles          |
| Lokasi Kos       | 15    | Student housing locations |
| Cafe             | 15    | Real cafes in Surabaya    |
| Relasi Kunjungan | 60+   | Student cafe visits       |

## Relationship Weight Formula

```text
relationship_weight =
(0.5 * rating_skor) +
(0.3 * frekuensi_kunjungan) -
(0.2 * jarak_km)
```

| Variable            | Meaning                   | Example |
| ------------------- | ------------------------- | ------- |
| rating_skor         | Student cafe rating       | 1-5     |
| frekuensi_kunjungan | Monthly visits            | 1-20    |
| jarak_km            | Distance from kos to cafe | 0.5-10  |

---

# 🗄️ Graph Schema

## Node Labels

### `:Mahasiswa`
| Property | Type | Description |
|---|---|---|
| `mahasiswa_nama` | String | Student name |
| `semester_tingkat` | Integer | Academic semester |
| `fakultas_nama` | String | Faculty |
| `hobi_list` | List<String> | Hobbies |

### `:Kos`
| Property | Type | Description |
|---|---|---|
| `kos_id` | String | Unique housing ID |
| `lokasi_kos` | Point | WGS-84 coordinates |
| `fasilitas_list` | List<String> | Housing facilities |
| `harga_bulanan` | Integer | Monthly rent (IDR) |

### `:Cafe`
| Property | Type | Description |
|---|---|---|
| `cafe_nama` | String | Cafe name |
| `lokasi_cafe` | Point | WGS-84 coordinates |
| `rating_cafe` | Float | Public/average rating |
| `fasilitas_list` | List<String> | Cafe facilities |

## Relationships

### `(:Mahasiswa)-[:TINGGAL_DI]->(:Kos)`
| Property | Type | Description |
|---|---|---|
| `durasi_tinggal_bulan` | Integer | Stay duration in months |

### `(:Mahasiswa)-[:MENGUNJUNGI]->(:Cafe)`
| Property | Type | Description |
|---|---|---|
| `rating_skor` | Float | Student's personal rating |
| `frekuensi_kunjungan` | Integer | Visit frequency per month |
| `relationship_weight` | Float | Composite score for GDS |

---

# Quick Start

## 1. Clone Repository

```bash
git clone https://github.com/your-username/student-housing-gds.git
cd student-housing-gds
```

## 2. Start Docker Services

```bash
docker compose up -d
```

## 3. Wait for Initialization

```bash
sleep 40
```

Neo4j likes taking a contemplative pause before functioning. Enterprise-grade meditation ritual.

## 4. Verify Containers

```bash
docker ps
```

## 5. Open Services

| Service       | URL                                                      | Credential       |
| ------------- | -------------------------------------------------------- | ---------------- |
| FastAPI       | [http://localhost:8000](http://localhost:8000)           | None             |
| Swagger UI    | [http://localhost:8000/docs](http://localhost:8000/docs) | None             |
| Neo4j Browser | [http://localhost:7474](http://localhost:7474)           | neo4j / password |

## 6. Seed Dataset

```bash
curl -X POST http://localhost:8000/seed
```

Expected response:

```json
{
  "status": "success",
  "message": "Dataset seeded successfully"
}
```

## 7. Verify Statistics

```bash
curl http://localhost:8000/stats
```

---

# 🔌 API Endpoints

| Endpoint     | Method | Description            |
| ------------ | ------ | ---------------------- |
| `/seed`      | POST   | Insert dataset         |
| `/stats`     | GET    | Graph validation       |
| `/mahasiswa` | GET    | List students          |
| `/cafe`      | GET    | List cafes             |
| `/kos`       | GET    | List housing locations |

## POST `/seed`

```bash
curl -X POST http://localhost:8000/seed
```

## GET `/stats`

```bash
curl http://localhost:8000/stats
```

## GET `/mahasiswa`

```bash
curl http://localhost:8000/mahasiswa
```

## GET `/cafe`

```bash
curl http://localhost:8000/cafe
```

## GET `/kos`

```bash
curl http://localhost:8000/kos
```

---

# GDS Pipeline

Open Neo4j Browser:

```text
http://localhost:7474
```

## Step 1. Create Graph Projection

```cypher
CALL gds.graph.project(
'studentCafeGraph',
['Mahasiswa','Cafe'],
{
MENGUNJUNGI:{
properties:['relationship_weight']
}
}
)
```

## Step 2. Generate fastRP Embeddings

```cypher
CALL gds.fastRP.mutate(
'studentCafeGraph',
{
embeddingDimension:64,
relationshipWeightProperty:'relationship_weight',
mutateProperty:'fastrp_embedding'
}
)
```

## Step 3. Run K-Means Clustering

```cypher
CALL gds.kmeans.write(
'studentCafeGraph',
{
nodeLabels:['Mahasiswa'],
nodeProperty:'fastrp_embedding',
k:3,
writeProperty:'cluster_id'
}
)
```

## Step 4. Inspect Clustering Results

```cypher
MATCH (m:Mahasiswa)
RETURN
m.mahasiswa_nama AS mahasiswa_nama,
m.semester_tingkat AS semester_tingkat,
m.cluster_id AS cluster_id
ORDER BY cluster_id
```

## Optional Spatial Validation Query

```cypher
MATCH (k:Kos)<-[:TINGGAL_DI]-(m:Mahasiswa)-[r:MENGUNJUNGI]->(c:Cafe)
RETURN
m.mahasiswa_nama AS mahasiswa_nama,
c.cafe_nama AS cafe_nama,
point.distance(k.lokasi_kos,c.lokasi_cafe)/1000 AS jarak_km,
r.relationship_weight AS relationship_weight
LIMIT 10
```

Humans built graph embeddings to mathematically classify caffeine migration patterns of students. Somewhere a philosopher is crying.

---

# Validation

## `/stats` Endpoint Example

```json
{
  "jumlah_mahasiswa": 20,
  "jumlah_kos": 15,
  "jumlah_cafe": 15,
  "jumlah_relasi_kunjungan": 60,
  "jumlah_relasi_tinggal": 20,
  "gds_projection_exists": true
}
```

## Requirements Checklist

* 20 `:Mahasiswa` nodes exist
* 15 `:Kos` nodes exist
* 15 `:Cafe` nodes exist
* Every mahasiswa has one `TINGGAL_DI` relationship
* Every cafe contains `lokasi_cafe`
* Every kos contains `lokasi_kos`
* Every `MENGUNJUNGI` relationship contains `relationship_weight`
* fastRP embeddings generated successfully
* `cluster_id` property written successfully

## Validation Queries

```cypher
MATCH (m:Mahasiswa)
RETURN count(m) AS total_mahasiswa
```

```cypher
MATCH (k:Kos)
RETURN count(k) AS total_kos
```

```cypher
MATCH (c:Cafe)
RETURN count(c) AS total_cafe
```

```cypher
MATCH (:Mahasiswa)-[r:MENGUNJUNGI]->(:Cafe)
RETURN count(r) AS total_relasi
```

---

# References

* Neo4j Graph Data Science Documentation
  [https://neo4j.com/docs/graph-data-science/current/](https://neo4j.com/docs/graph-data-science/current/)

* Neo4j Spatial Functions Documentation
  [https://neo4j.com/docs/cypher-manual/current/functions/spatial/](https://neo4j.com/docs/cypher-manual/current/functions/spatial/)

* FastAPI Documentation
  [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/)

* Neo4j Docker Documentation
  [https://neo4j.com/docs/operations-manual/current/docker/](https://neo4j.com/docs/operations-manual/current/docker/)

* Docker Compose Documentation
  [https://docs.docker.com/compose/](https://docs.docker.com/compose/)
