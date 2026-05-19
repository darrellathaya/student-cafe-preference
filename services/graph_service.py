# services/graph_service.py
from typing import List, Dict, Any
import logging
import math

logger = logging.getLogger("uvicorn")

class GraphService:
    SAMPLE_DATA: List[Dict[str, Any]] = [
        {"nama":"alam","semester":8,"id_kos":"kos_1","lat_kos":-7.289356859911637,"lon_kos":112.8000295998361,"cafe":"Titik Koma Grand Eastern - Keputih","lat_cafe":-7.2913524757031665,"lon_cafe":112.81218052198969,"rating":4.6,"wifi":True,"ac":True,"jam24":False},
        {"nama":"budi","semester":6,"id_kos":"kos_2","lat_kos":-7.266585389571513,"lon_kos":112.77989285130278,"cafe":"Tomoro Coffee - Mulyosari","lat_cafe":-7.26743043827089,"lon_cafe":112.79596671283035,"rating":4.8,"wifi":True,"ac":True,"jam24":False},
        {"nama":"citra","semester":4,"id_kos":"kos_3","lat_kos":-7.2680753603256525,"lon_kos":112.77854101799282,"cafe":"Point Coffee ITS - Keputih","lat_cafe":-7.289421469990189,"lon_cafe":112.79638787019523,"rating":4.8,"wifi":True,"ac":True,"jam24":False},
        {"nama":"dewi","semester":7,"id_kos":"kos_4","lat_kos":-7.288096825871361,"lon_kos":112.79116701398316,"cafe":"AADK - Keputih","lat_cafe":-7.288039161448834,"lon_cafe":112.77877596807346,"rating":4.7,"wifi":True,"ac":True,"jam24":False},
        {"nama":"eko","semester":5,"id_kos":"kos_5","lat_kos":-7.267298122128436,"lon_kos":112.7796831187502,"cafe":"Kopi Kenangan - Mulyosari","lat_cafe":-7.2616041654482055,"lon_cafe":112.79530059609384,"rating":4.6,"wifi":True,"ac":True,"jam24":True},
        {"nama":"fani","semester":8,"id_kos":"kos_6","lat_kos":-7.280299561280478,"lon_kos":112.8021775791532,"cafe":"Kopi Nako Daur Baur - Gubeng","lat_cafe":-7.274271733962977,"lon_cafe":112.74597534646406,"rating":4.8,"wifi":True,"ac":True,"jam24":False},
        {"nama":"gita","semester":3,"id_kos":"kos_7","lat_kos":-7.289489884221523,"lon_kos":112.81226394488823,"cafe":"Anon - Manyar","lat_cafe":-7.295454023101596,"lon_cafe":112.77465988743462,"rating":4.9,"wifi":True,"ac":True,"jam24":False},
        {"nama":"hana","semester":6,"id_kos":"kos_8","lat_kos":-7.293846231435563,"lon_kos":112.8057549314681,"cafe":"STK - Mulyosari","lat_cafe":-7.268686236213754,"lon_cafe":112.79667053713659,"rating":4.4,"wifi":True,"ac":False,"jam24":True},
        {"nama":"indra","semester":4,"id_kos":"kos_9","lat_kos":-7.292668907094445,"lon_kos":112.80799603762502,"cafe":"STK - Semolowaru","lat_cafe":-7.299073907005015,"lon_cafe":112.77910406781768,"rating":4.6,"wifi":True,"ac":False,"jam24":True},
        {"nama":"joko","semester":7,"id_kos":"kos_10","lat_kos":-7.292878037298566,"lon_kos":112.80286570049155,"cafe":"STK - Keputih","lat_cafe":-7.29176287662714,"lon_cafe":112.80144707577438,"rating":3.9,"wifi":True,"ac":False,"jam24":True},
        {"nama":"kira","semester":5,"id_kos":"kos_11","lat_kos":-7.27505137221836,"lon_kos":112.80560827361289,"cafe":"Tye - Semolowaru","lat_cafe":-7.302830491052998,"lon_cafe":112.79621140422618,"rating":4.5,"wifi":True,"ac":False,"jam24":False},
        {"nama":"lina","semester":8,"id_kos":"kos_12","lat_kos":-7.292128433526037,"lon_kos":112.80471441485406,"cafe":"Demandailing - MERR","lat_cafe":-7.281205819950494,"lon_cafe":112.77655617636644,"rating":4.6,"wifi":True,"ac":True,"jam24":False},
        {"nama":"maya","semester":3,"id_kos":"kos_13","lat_kos":-7.289511497842917,"lon_kos":112.80284746871254,"cafe":"Avere - Ngagel","lat_cafe":-7.290351164137835,"lon_cafe":112.75127470345402,"rating":4.7,"wifi":True,"ac":True,"jam24":False},
        {"nama":"nina","semester":6,"id_kos":"kos_14","lat_kos":-7.289268061188043,"lon_kos":112.80244427846601,"cafe":"Ultra Coffee - Darmo","lat_cafe":-7.290453103813117,"lon_cafe":112.72940263670998,"rating":4.7,"wifi":True,"ac":True,"jam24":False},
        {"nama":"omar","semester":4,"id_kos":"kos_15","lat_kos":-7.287575854210103,"lon_kos":112.79048584441834,"cafe":"Picaroll - Ngagel","lat_cafe":-7.287763795786704,"lon_cafe":112.75369111960406,"rating":5.0,"wifi":True,"ac":True,"jam24":False},
        {"nama":"putri","semester":7,"id_kos":"kos_1","lat_kos":-7.289356859911637,"lon_kos":112.8000295998361,"cafe":"Point Coffee ITS - Keputih","lat_cafe":-7.289421469990189,"lon_cafe":112.79638787019523,"rating":4.8,"wifi":True,"ac":True,"jam24":False},
        {"nama":"qori","semester":5,"id_kos":"kos_2","lat_kos":-7.266585389571513,"lon_kos":112.77989285130278,"cafe":"AADK - Keputih","lat_cafe":-7.288039161448834,"lon_cafe":112.77877596807346,"rating":4.7,"wifi":True,"ac":True,"jam24":False},
        {"nama":"rara","semester":8,"id_kos":"kos_3","lat_kos":-7.2680753603256525,"lon_kos":112.77854101799282,"cafe":"Tomoro Coffee - Mulyosari","lat_cafe":-7.26743043827089,"lon_cafe":112.79596671283035,"rating":4.8,"wifi":True,"ac":True,"jam24":False},
        {"nama":"sasa","semester":3,"id_kos":"kos_4","lat_kos":-7.288096825871361,"lon_kos":112.79116701398316,"cafe":"Anon - Manyar","lat_cafe":-7.295454023101596,"lon_cafe":112.77465988743462,"rating":4.9,"wifi":True,"ac":True,"jam24":False},
        {"nama":"tito","semester":6,"id_kos":"kos_5","lat_kos":-7.267298122128436,"lon_kos":112.7796831187502,"cafe":"Picaroll - Ngagel","lat_cafe":-7.287763795786704,"lon_cafe":112.75369111960406,"rating":5.0,"wifi":True,"ac":True,"jam24":False},
    ]

    def __init__(self, provider):
        self.provider = provider

    def _ensure_schema(self, tx):
        # Explicit, domain-prefixed unique constraints
        tx.run("CREATE CONSTRAINT IF NOT EXISTS FOR (m:Mahasiswa) REQUIRE m.nama_mahasiswa IS UNIQUE")
        tx.run("CREATE CONSTRAINT IF NOT EXISTS FOR (k:Kos) REQUIRE k.id_kos IS UNIQUE")
        tx.run("CREATE CONSTRAINT IF NOT EXISTS FOR (c:Cafe) REQUIRE c.nama_cafe IS UNIQUE")
        tx.run("CREATE CONSTRAINT IF NOT EXISTS FOR (f:Fasilitas) REQUIRE f.nama_fasilitas IS UNIQUE")
        tx.run("CREATE CONSTRAINT IF NOT EXISTS FOR (s:Semester) REQUIRE s.semester_tingkat IS UNIQUE")
        tx.run("CREATE CONSTRAINT IF NOT EXISTS FOR (r:Rating) REQUIRE r.rating_cafe IS UNIQUE")
        # Indexes
        tx.run("CREATE INDEX IF NOT EXISTS FOR (k:Kos) ON (k.lokasi_kos)")
        tx.run("CREATE INDEX IF NOT EXISTS FOR (c:Cafe) ON (c.lokasi_cafe)")

    def _calculate_weight(self, rating, wifi, ac, jam24, lat_kos, lon_kos, lat_cafe, lon_cafe):
        fasilitas_score = sum([wifi, ac, jam24])
        weight = (rating / 5.0) * 0.6 + (fasilitas_score / 3.0) * 0.4
        dx = (lon_kos - lon_cafe) * 111 * math.cos(math.radians(lat_kos))
        dy = (lat_kos - lat_cafe) * 111
        jarak_km = math.sqrt(dx*dx + dy*dy)
        return round(weight, 3), round(jarak_km, 2)

    @staticmethod
    def _create_graph(tx, p: Dict[str, Any]):
        # Explicit property mapping to avoid ambiguity
        query = """
        MERGE (m:Mahasiswa {nama_mahasiswa: $nama})
        SET m.semester_tingkat = $semester
        MERGE (sem:Semester {semester_tingkat: $semester})
        MERGE (m)-[:MERUPAKAN_SEMESTER {weight: 1.0}]->(sem)
        
        MERGE (k:Kos {id_kos: $id_kos})
        SET k.lokasi_kos = point({latitude: $lat_kos, longitude: $lon_kos})
        MERGE (m)-[:BERTEMPAT {weight: 1.0}]->(k)
        
        MERGE (c:Cafe {nama_cafe: $nama_cafe})
        SET c.lokasi_cafe = point({latitude: $lat_cafe, longitude: $lon_cafe}),
            c.list_fasilitas = [
                fac IN [CASE WHEN $wifi THEN 'wifi' END, CASE WHEN $ac THEN 'ac' END, CASE WHEN $jam24 THEN 'buka_24jam' END] 
                WHERE fac IS NOT NULL
            ]
        MERGE (rat:Rating {rating_cafe: $rating}) 
        MERGE (c)-[:MEMILIKI_RATING {value: $rating}]->(rat)
        
        WITH k, c, $weight AS weightParam
        MERGE (k)-[r:BERJARAK {
            weight: weightParam,
            jarak_km: round(point.distance(k.lokasi_kos, c.lokasi_cafe) / 1000.0, 2)
        }]->(c)
        
        WITH c
        UNWIND c.list_fasilitas AS fac
        WITH c, fac WHERE fac IS NOT NULL AND fac <> ''
        MERGE (f:Fasilitas {nama_fasilitas: fac})
        MERGE (c)-[:MEMILIKI_FASILITAS {weight: 1.0}]->(f)
        """
        tx.run(query, **p)

    def sync_to_neo4j(self, data_list: List[Dict[str, Any]]):
        with self.provider.get_session() as session:
            session.execute_write(self._ensure_schema)
            for item in data_list:
                weight, _ = self._calculate_weight(
                    rating=item['rating'], wifi=item['wifi'], ac=item['ac'], jam24=item['jam24'],
                    lat_kos=item['lat_kos'], lon_kos=item['lon_kos'],
                    lat_cafe=item['lat_cafe'], lon_cafe=item['lon_cafe']
                )
                params = {
                    "nama": item['nama'], "semester": item['semester'], "id_kos": item['id_kos'],
                    "lat_kos": item['lat_kos'], "lon_kos": item['lon_kos'],
                    "nama_cafe": item['cafe'], "lat_cafe": item['lat_cafe'], "lon_cafe": item['lon_cafe'],
                    "rating": item['rating'], "wifi": item['wifi'], "ac": item['ac'], "jam24": item['jam24'],
                    "weight": weight
                }
                session.execute_write(self._create_graph, params)
        logger.info(f"[INFO] Synced {len(data_list)} records to Neo4j")

    def load_sample_data(self, clear_first: bool = False):
        with self.provider.get_session() as session:
            if clear_first:
                session.run("MATCH (n:Mahasiswa|Kos|Cafe|Fasilitas|Semester|Rating) DETACH DELETE n")
            session.execute_write(self._ensure_schema)
        self.sync_to_neo4j(self.SAMPLE_DATA)
        logger.info(f"[INFO] Loaded {len(self.SAMPLE_DATA)} sample records")

    def get_graph_stats(self) -> Dict[str, Any]:
        with self.provider.get_session() as session:
            result = session.run("""
                MATCH (m:Mahasiswa) WITH count(*) AS mCount
                MATCH (k:Kos) WITH mCount, count(*) AS kCount  
                MATCH (c:Cafe) WITH mCount, kCount, count(*) AS cCount
                MATCH (f:Fasilitas) WITH mCount, kCount, cCount, count(*) AS fCount
                MATCH (s:Semester) WITH mCount, kCount, cCount, fCount, count(*) AS sCount
                MATCH (r:Rating) WITH mCount, kCount, cCount, fCount, sCount, count(*) AS rCount
                MATCH ()-[rel:BERJARAK]->() WITH mCount, kCount, cCount, fCount, sCount, rCount, count(*) AS berjarakCount
                MATCH ()-[rel2:BERTEMPAT|MEMILIKI_FASILITAS|MERUPAKAN_SEMESTER|MEMILIKI_RATING]->() 
                WITH mCount, kCount, cCount, fCount, sCount, rCount, berjarakCount, count(*) AS otherRels
                RETURN {
                    nodes: {mahasiswa: mCount, kos: kCount, cafe: cCount, fasilitas: fCount, semester: sCount, rating: rCount},
                    relationships: {berjarak: berjarakCount, other: otherRels, total: berjarakCount + otherRels},
                    meets_requirements: (mCount + kCount + cCount + fCount + sCount + rCount >= 20) AND ((berjarakCount + otherRels) >= 30)
                } AS stats
            """)
            return result.single()["stats"]