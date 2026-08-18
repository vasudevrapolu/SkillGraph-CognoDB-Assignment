// 1. Role -> skills -> prerequisites
MATCH (r:Role {slug: $role})-[:REQUIRES]->(s:Skill)
OPTIONAL MATCH (s)-[:PREREQUISITE_OF]->(p:Skill)
RETURN r.name AS role, s.name AS skill, collect(p.name) AS prerequisites
ORDER BY skill;

// 2. Multi-hop prerequisite traversal
MATCH p=(start:Skill {name: $start})-[:PREREQUISITE_OF*1..4]->(target:Skill)
RETURN [n IN nodes(p) | n.name] AS path, length(p) AS hops
ORDER BY hops
LIMIT 10;

// 3. Relationship-heavy query: technologies shared by multiple roles
MATCH (r1:Role)-[:USES]->(t:Technology)<-[:USES]-(r2:Role)
WHERE r1.slug < r2.slug
RETURN t.name AS technology, collect(DISTINCT r1.name) + collect(DISTINCT r2.name) AS roles
ORDER BY technology;
