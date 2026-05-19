# main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
import logging

from core.database import Neo4jProvider
from services.graph_service import GraphService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("uvicorn")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("[INFO] Connecting to Neo4j...")
    db = Neo4jProvider()
    service = GraphService(db)
    app.state.db = db
    app.state.service = service
    yield
    db.close()
    logger.info("[INFO] Neo4j connection closed")

app = FastAPI(
    title="Mahasiswa-Cafe Graph",
    description="Graph clustering demo with Neo4j GDS",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
async def root():
    return {
        "status": "ok",
        "service": "mahasiswa-cafe-graph",
        "docs": "/docs",
        "endpoints": {
            "GET /": "Health check",
            "GET /stats": "Validate graph requirements",
            "POST /sync/sample": "Load 20-row embedded dataset",
            "GET /gds-quickstart": "Get manual GDS pipeline queries"
        }
    }

@app.get("/stats")
async def graph_stats():
    try:
        service: GraphService = app.state.service
        return service.get_graph_stats()
    except Exception as e:
        logger.error(f"Stats error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/sync/sample")
async def load_sample_data(clear: bool = False):
    try:
        service: GraphService = app.state.service
        service.load_sample_data(clear_first=clear)
        stats = service.get_graph_stats()
        return {
            "message": "[INFO] Sample data loaded successfully",
            "stats": stats,
            "next_step": "Open Neo4j Browser (http://localhost:7474) and run GDS pipeline manually"
        }
    except Exception as e:
        logger.error(f"Sample sync error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/gds-quickstart")
async def gds_quickstart():
    return {
        "step_1_project": """
CALL gds.graph.project('mahasiswaGraph',
    ['Mahasiswa','Kos','Cafe','Fasilitas','Semester','Rating'],
    {MERUPAKAN:{orientation:'UNDIRECTED',properties:'weight'},
     BERTEMPAT:{orientation:'UNDIRECTED',properties:'weight'},
     BERJARAK:{orientation:'UNDIRECTED',properties:['weight','jarak_km']},
     MEMILIKI_FASILITAS:{orientation:'UNDIRECTED',properties:'weight'},
     MEMILIKI_RATING:{orientation:'UNDIRECTED',properties:'value'}})
YIELD graphName, nodeCount, relationshipCount;""",
        "step_2_fastrp": """
CALL gds.fastRP.mutate('mahasiswaGraph', {embeddingDimension:64, mutateProperty:'embedding', randomSeed:42, propertyWeights:{weight:1.0, jarak_km:-0.3, value:0.5}});""",
        "step_3_kmeans": """
CALL gds.kmeans.write('mahasiswaGraph', {numberOfClusters:3, nodeProperties:['embedding'], writeProperty:'clusterId', randomSeed:42});""",
        "step_4_visualize": """
MATCH (n) WHERE n.clusterId IS NOT NULL 
RETURN n.clusterId, labels(n)[0] AS type, 
       n.mahasiswa_nama OR n.kos_id OR n.cafe_nama OR n.fasilitas_nama OR toString(n.semester_tingkat) OR toString(n.rating_skor) AS name 
ORDER BY n.clusterId;"""
    }