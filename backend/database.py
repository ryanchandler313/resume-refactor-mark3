from neo4j import GraphDatabase
import json
import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any
from models import ResumeModel, JobDescriptionModel, ComparisonResult

class Neo4jConnection:
    def __init__(self):
        with open('../config/config.json', 'r') as f:
            config = json.load(f)
        
        self.driver = GraphDatabase.driver(
            config['neo4j']['uri'],
            auth=(config['neo4j']['username'], config['neo4j']['password'])
        )
    
    def close(self):
        self.driver.close()
    
    async def save_resume(self, resume_data: Dict[str, Any]) -> str:
        resume_id = str(uuid.uuid4())
        resume_data['id'] = resume_id
        resume_data['created_at'] = datetime.now().isoformat()
        resume_data['updated_at'] = datetime.now().isoformat()
        
        with self.driver.session() as session:
            session.run(
                "CREATE (r:Resume {id: $id, data: $data})",
                id=resume_id,
                data=json.dumps(resume_data)
            )
        
        return resume_id
    
    async def save_job_description(self, job_data: Dict[str, Any]) -> str:
        job_id = str(uuid.uuid4())
        job_data['id'] = job_id
        job_data['created_at'] = datetime.now().isoformat()
        job_data['updated_at'] = datetime.now().isoformat()
        
        with self.driver.session() as session:
            session.run(
                "CREATE (j:JobDescription {id: $id, data: $data})",
                id=job_id,
                data=json.dumps(job_data)
            )
        
        return job_id
    
    async def save_comparison(self, resume_id: str, job_id: str, comparison_data: Dict[str, Any]) -> str:
        comparison_id = str(uuid.uuid4())
        comparison_data['id'] = comparison_id
        comparison_data['resume_id'] = resume_id
        comparison_data['job_id'] = job_id
        comparison_data['created_at'] = datetime.now().isoformat()
        
        with self.driver.session() as session:
            session.run(
                """
                MATCH (r:Resume {id: $resume_id}), (j:JobDescription {id: $job_id})
                CREATE (c:Comparison {id: $comparison_id, data: $data})
                CREATE (r)-[:HAS_COMPARISON]->(c)
                CREATE (j)-[:HAS_COMPARISON]->(c)
                """,
                resume_id=resume_id,
                job_id=job_id,
                comparison_id=comparison_id,
                data=json.dumps(comparison_data)
            )
        
        return comparison_id
    
    async def get_resume(self, resume_id: str) -> Optional[Dict[str, Any]]:
        with self.driver.session() as session:
            result = session.run(
                "MATCH (r:Resume {id: $id}) RETURN r.data as data",
                id=resume_id
            )
            record = result.single()
            if record:
                return json.loads(record['data'])
            return None
    
    async def get_job_description(self, job_id: str) -> Optional[Dict[str, Any]]:
        with self.driver.session() as session:
            result = session.run(
                "MATCH (j:JobDescription {id: $id}) RETURN j.data as data",
                id=job_id
            )
            record = result.single()
            if record:
                return json.loads(record['data'])
            return None
    
    async def get_all_resumes(self) -> List[Dict[str, Any]]:
        with self.driver.session() as session:
            result = session.run("MATCH (r:Resume) RETURN r.data as data")
            return [json.loads(record['data']) for record in result]
    
    async def get_all_job_descriptions(self) -> List[Dict[str, Any]]:
        with self.driver.session() as session:
            result = session.run("MATCH (j:JobDescription) RETURN j.data as data")
            return [json.loads(record['data']) for record in result]