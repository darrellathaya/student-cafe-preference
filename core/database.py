# core/database.py
from neo4j import GraphDatabase, Session
from typing import Optional
import os
import logging

logger = logging.getLogger("uvicorn")

class Neo4jProvider:
    def __init__(
        self,
        uri: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None
    ):
        self.uri = uri or os.getenv("NEO4J_URI", "bolt://neo4j:7687")
        self.user = user or os.getenv("NEO4J_USER", "neo4j")
        self.password = password or os.getenv("NEO4J_PASSWORD", "admin123")
        
        self._driver = GraphDatabase.driver(
            self.uri, 
            auth=(self.user, self.password),
            max_connection_pool_size=50
        )
        logger.info(f"[INFO] Neo4j driver initialized: {self.uri}")

    def get_session(self) -> Session:
        """Context manager for Neo4j session"""
        return self._driver.session()

    def close(self):
        """Close the driver on shutdown"""
        if self._driver:
            self._driver.close()
            logger.info("Neo4j driver closed")

    def verify_connectivity(self) -> bool:
        """Neo4j connection test"""
        try:
            with self._driver.session() as session:
                session.run("RETURN 1").single()
            logger.info("[INFO] Neo4j connectivity verified")
            return True
        except Exception as e:
            logger.error(f"[INFO] Neo4j connection failed: {e}")
            return False