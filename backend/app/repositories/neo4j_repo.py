from neo4j import GraphDatabase
from app.config import get_settings


class Neo4jRepository:
    def __init__(self):
        s = get_settings()
        self.driver = GraphDatabase.driver(
            s.neo4j_uri,
            auth=(s.neo4j_user, s.neo4j_password),
            connection_timeout=8,
            max_connection_lifetime=300,
        )

    def close(self):
        self.driver.close()

    def verify(self):
        self.driver.verify_connectivity()

    def run(self, query, params=None):
        with self.driver.session() as session:
            return [r.data() for r in session.run(query, params or {})]

    def init_schema(self):
        self.run(
            'CREATE CONSTRAINT concept_name IF NOT EXISTS '
            'FOR (n:Concept) REQUIRE n.name IS UNIQUE'
        )

    def upsert_relation(self, source, relation, target):
        rel = ''.join(c if c.isalnum() or c == '_' else '_' for c in relation.upper()) or 'RELATED_TO'
        return self.run(
            f'MERGE (a:Concept {{name:$source}}) '
            f'MERGE (b:Concept {{name:$target}}) '
            f'MERGE (a)-[r:{rel}]->(b) '
            f'RETURN a.name AS source,type(r) AS relation,b.name AS target',
            {'source': source, 'target': target},
        )

    def upsert_node(self, name, label='Concept', description=''):
        return self.run(
            'MERGE (n:Concept {name:$name}) '
            'SET n.label=$label,n.description=$description '
            'RETURN n.name AS name',
            {'name': name, 'label': label, 'description': description},
        )

    def search(self, entities, limit=80):
        if not entities:
            return []
        query = '''
        MATCH (a:Concept)-[r]->(b:Concept)
        WHERE any(x IN $entities WHERE
            toLower(a.name) CONTAINS toLower(x) OR
            toLower(b.name) CONTAINS toLower(x))
        RETURN a.name AS source,type(r) AS relation,b.name AS target
        LIMIT $limit
        '''
        return self.run(query, {'entities': entities, 'limit': limit})

    def graph(self, center='', limit=160):
        if center:
            query = '''
            MATCH (a:Concept)-[r]-(b:Concept)
            WHERE toLower(a.name) CONTAINS toLower($center)
               OR toLower(b.name) CONTAINS toLower($center)
            RETURN a.name AS source,type(r) AS relation,b.name AS target
            LIMIT $limit
            '''
            rows = self.run(query, {'center': center, 'limit': limit})
        else:
            rows = self.run(
                'MATCH (a:Concept)-[r]->(b:Concept) '
                'RETURN a.name AS source,type(r) AS relation,b.name AS target LIMIT $limit',
                {'limit': limit},
            )
        return self._normalize_graph(rows)

    @staticmethod
    def _normalize_graph(rows):
        nodes = {}
        links = []
        for row in rows:
            source = row.get('source')
            target = row.get('target')
            relation = row.get('relation') or 'RELATED_TO'
            if not source or not target:
                continue
            nodes[source] = {'id': source, 'name': source}
            nodes[target] = {'id': target, 'name': target}
            links.append({'source': source, 'target': target, 'relation': relation})
        return {'nodes': list(nodes.values()), 'links': links, 'total': len(links)}

    def search_graph(self, center='', limit=160):
        return self.graph(center=center, limit=limit)
