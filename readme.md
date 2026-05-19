# Student Cafe Preference Graph Clustering

FastAPI + Neo4j Graph Data Science project for analyzing student cafe preference patterns in Surabaya, Indonesia using fastRP embeddings and K-Means clustering with real WGS-84 coordinates.

---

# Features

* FastAPI REST API for graph data ingestion and validation
* Neo4j 5.x with Graph Data Science plugin (fastRP → K-Means)
* Docker Compose deployment (Neo4j + backend)
* Spatial analysis using `point.distance()` on WGS-84 coordinates
* Embedded real-world dataset: 20 students, 15 kos, 15 cafes in Surabaya
* Explicit domain-prefixed properties (no ambiguous `nama`)
* `/stats` endpoint to validate assignment requirements
* Manual GDS pipeline execution via Neo4j Browser (full control)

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

| Dataset          | Count | Description                               |
| ---------------- | ----- | ----------------------------------------- |
| Mahasiswa        | 20    | Student profiles                          |
| Kos              | 15    | Housing locations with WGS-84 coordinates |
| Cafe             | 15    | Real cafes in Surabaya                    |
| Fasilitas        | 3     | Facility types: wifi, ac, buka_24jam      |
| Semester         | 6     | Semester levels (3–8)                     |
| Rating           | 12    | Rating scores (3.9–5.0)                   |

## Edge Weight Formula (for [:BERJARAK])

```text
weight = (rating_cafe / 5.0) * 0.6 + (facility_count / 3.0) * 0.4
```
* rating_cafe: Public cafe rating (0–5)
* facility_count: Number of facilities (0–3)
*  Result: weight ∈ [0.0, 1.0], higher = more attractive

---

# Graph Schema

## Node Labels

### `:Mahasiswa`
| Property | Type | Description |
|---|---|---|
| `mahasiswa_nama` | String | Student name |
| `semester_tingkat` | Integer | Academic semester |

### `:Kos`
| Property | Type | Description |
|---|---|---|
| `kos_id` | String | Unique housing ID |
| `lokasi_kos` | Point | WGS-84 coordinates |

### `:Cafe`
| Property | Type | Description |
|---|---|---|
| `cafe_nama` | String | Cafe name |
| `lokasi_cafe` | Point | WGS-84 coordinates |
| `fasilitas_list` | List<String> | Cafe facilities |

### `:Semester`
| Property | Type | Description |
|---|---|---|
| `semester_tingkat` | Integer | Semester level |

### `:Rating`
| Property | Type | Description |
|---|---|---|
| `rating_skor` | Float | Rating score 3.9–5.0 |

## Relationships

### `(:Mahasiswa)-[:MERUPAKAN_SEMESTER {weight}]->(:Semester)`
| Property | Type | Description |
|---|---|---|
| `weight` | Float | Fixed: 1.0 |

### `(:Mahasiswa)-[:BERTEMPAT {weight}]->(:Kos)`
| Property | Type | Description |
|---|---|---|
| `weight` | Float | Fixed: 1.0 |

### `(:Kos)-[:BERJARAK {weight, jarak_km}]->(:Cafe)`
| Property | Type | Description |
|---|---|---|
| `weight` | Float | Fixed: 1.0 |
| `jarak_km` | Float | Distance in km (via point.distance()) |

### `(:Cafe)-[:MEMILIKI_FASILITAS {weight}]->(:Fasilitas)`
| Property | Type | Description |
|---|---|---|
| `weight` | Float | Fixed: 1.0 |

### `(:Cafe)-[:MEMILIKI_RATING {value}]->(:Rating)`
| Property | Type | Description |
|---|---|---|
| `weight` | Float | Rating score (same as rating_skor) |


---

# Quick Start

## 1. Clone Repository

```bash
git clone https://github.com/darrellathaya/student-cafe-preference.git
cd student-cafe-preference
```

## 2. Start Docker Services

```bash
docker compose up -d
```

## 3. Verify Containers

```bash
docker ps
```

## 4. Seed Dataset

```bash
# Append to existing data:
curl -X POST http://localhost:8000/sync/sample

# OR: Clear first, then load fresh:
curl -X POST "http://localhost:8000/sync/sample?clear=true"
```

## 7. Validate Requirements

```bash
curl http://localhost:8000/stats
```

---

# API Endpoints

| Endpoint          | Method | Description            |
| ----------------- | ------ | ---------------------- |
| `/`               | POST   | Insert dataset         |
| `/stats`          | GET    | Graph validation       |
| `/sync/sample`    | POST   | List students          |
| `/gds-quickstart` | POST   | List cafes             |

## `GET /`
Health check and endpoint overview.

```bash
curl http://localhost:8000/
```

## `GET /stats`
Returns node/relationship counts and validates assignment requirements.

```bash
curl http://localhost:8000/stats
```

## `POST /sync/sample`
Loads the embedded real-world dataset (20 students, 15 kos, 15 cafes). Add ?clear=true to wipe existing data first.

```bash
# Load data (append to existing)
curl -X POST http://localhost:8000/sync/sample

# OR: Clear first, then load
curl -X POST "http://localhost:8000/sync/sample?clear=true"
```

## `POST /gds-quickstart`
Returns ready-to-run Cypher queries for the GDS pipeline (projection → fastRP → K-Means → visualization).

```bash
curl http://localhost:8000/gds-quickstart
```

---

# GDS Pipeline

Open Neo4j Browser:

```text
http://localhost:7474
```

## Step 1: Create Graph Projection

```cypher
CALL gds.graph.project('mahasiswaGraph',
  ['Mahasiswa','Kos','Cafe','Fasilitas','Semester','Rating'],
  {MERUPAKAN:{orientation:'UNDIRECTED',properties:'weight'},
   BERTEMPAT:{orientation:'UNDIRECTED',properties:'weight'},
   BERJARAK:{orientation:'UNDIRECTED',properties:['weight','jarak_km']},
   MEMILIKI_FASILITAS:{orientation:'UNDIRECTED',properties:'weight'},
   MEMILIKI_RATING:{orientation:'UNDIRECTED',properties:'value'}})
YIELD graphName, nodeCount, relationshipCount;
```

## Step 2: Generate fastRP Embeddings

```cypher
CALL gds.fastRP.mutate('mahasiswaGraph',
  {embeddingDimension:64, mutateProperty:'embedding', randomSeed:42,
   propertyWeights:{weight:1.0, jarak_km:-0.3, value:0.5}});
```

## Step 3: Run K-Means Clustering

```cypher
CALL gds.kmeans.write('mahasiswaGraph',
  {numberOfClusters:3, nodeProperties:['embedding'],
   writeProperty:'clusterId', randomSeed:42});
```

## Step 4: Visualize Results

```cypher
MATCH (n) WHERE n.clusterId IS NOT NULL
RETURN n.clusterId, labels(n)[0] AS type,
       n.mahasiswa_nama OR n.kos_id OR n.cafe_nama OR n.fasilitas_nama
       OR toString(n.semester_tingkat) OR toString(n.rating_skor) AS name
ORDER BY n.clusterId;
```

## Optional: Evaluate Clustering Quality

```cypher
CALL gds.kmeans.stats('mahasiswaGraph',
  {nodeProperties:['embedding'], clusterProperty:'clusterId'})
YIELD silhouetteScore, clusterCount, totalSumOfDistances;
```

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
