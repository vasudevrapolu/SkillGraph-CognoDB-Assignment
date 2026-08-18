import os
from neo4j import GraphDatabase

URI = os.getenv("COGNODB_URI")
USER = os.getenv("COGNODB_USER", "cognodb")
PASSWORD = os.getenv("COGNODB_PASSWORD")

if not URI or not PASSWORD:
    raise SystemExit("Set COGNODB_URI and COGNODB_PASSWORD before running seed.py")

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

roles = [
    ("AI Engineer", "ai-engineer", "Builds AI-powered products and production ML systems."),
    ("Data Scientist", "data-scientist", "Uses statistics, machine learning and experimentation to solve business problems."),
    ("Backend Engineer", "backend-engineer", "Designs APIs, services, databases and reliable server-side systems."),
]

skills = [
    ("Python", "intermediate"), ("SQL", "intermediate"), ("Statistics", "advanced"),
    ("Machine Learning", "advanced"), ("Deep Learning", "advanced"), ("APIs", "intermediate"),
    ("Git", "intermediate"), ("Docker", "intermediate"), ("Linear Algebra", "intermediate"),
    ("Data Structures", "intermediate"), ("JavaScript", "basic"), ("Cloud Fundamentals", "basic"),
    ("NumPy", "intermediate"), ("Pandas", "intermediate"), ("FastAPI", "intermediate"),
]

technologies = ["Python", "PyTorch", "scikit-learn", "PostgreSQL", "Docker", "AWS", "FastAPI"]

role_skills = {
    "ai-engineer": ["Python", "Machine Learning", "Deep Learning", "SQL", "Git", "Docker", "Linear Algebra"],
    "data-scientist": ["Python", "Statistics", "Machine Learning", "SQL", "Pandas", "NumPy"],
    "backend-engineer": ["Python", "APIs", "Git", "Docker", "Data Structures", "SQL", "FastAPI"],
}

role_tech = {
    "ai-engineer": ["Python", "PyTorch", "scikit-learn", "Docker", "AWS"],
    "data-scientist": ["Python", "scikit-learn", "PostgreSQL"],
    "backend-engineer": ["Python", "PostgreSQL", "Docker", "FastAPI"],
}

prereqs = [
    ("Python", "Machine Learning"),
    ("Statistics", "Machine Learning"),
    ("Linear Algebra", "Deep Learning"),
    ("Machine Learning", "Deep Learning"),
    ("Python", "NumPy"),
    ("Python", "Pandas"),
    ("Python", "FastAPI"),
    ("Data Structures", "APIs"),
    ("Git", "Docker"),
    ("SQL", "Pandas"),
]

def seed(tx):
    tx.run("MATCH (n) DETACH DELETE n")
    tx.run("""
        CREATE CONSTRAINT role_slug IF NOT EXISTS
        FOR (r:Role) REQUIRE r.slug IS UNIQUE
    """)
    tx.run("""
        CREATE CONSTRAINT skill_name IF NOT EXISTS
        FOR (s:Skill) REQUIRE s.name IS UNIQUE
    """)
    tx.run("""
        CREATE CONSTRAINT tech_name IF NOT EXISTS
        FOR (t:Technology) REQUIRE t.name IS UNIQUE
    """)
    tx.run("""
        UNWIND $roles AS x
        MERGE (r:Role {slug:x[1]})
        SET r.name=x[0], r.description=x[2]
    """, roles=roles)
    tx.run("""
        UNWIND $skills AS x
        MERGE (s:Skill {name:x[0]})
        SET s.level=x[1]
    """, skills=skills)
    tx.run("""
        UNWIND $techs AS name
        MERGE (:Technology {name:name})
    """, techs=technologies)

    for slug, skill_names in role_skills.items():
        tx.run("""
            MATCH (r:Role {slug:$slug})
            UNWIND $names AS name
            MATCH (s:Skill {name:name})
            MERGE (r)-[:REQUIRES]->(s)
        """, slug=slug, names=skill_names)

    for slug, tech_names in role_tech.items():
        tx.run("""
            MATCH (r:Role {slug:$slug})
            UNWIND $names AS name
            MATCH (t:Technology {name:name})
            MERGE (r)-[:USES]->(t)
        """, slug=slug, names=tech_names)

    for a, b in prereqs:
        tx.run("""
            MATCH (a:Skill {name:$a}), (b:Skill {name:$b})
            MERGE (a)-[:PREREQUISITE_OF]->(b)
        """, a=a, b=b)

with driver.session() as session:
    session.execute_write(seed)

driver.close()
print("Seed complete.")
