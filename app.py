import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from neo4j import GraphDatabase

load_dotenv()

app = Flask(__name__)

URI = os.getenv("COGNODB_URI")
USER = os.getenv("COGNODB_USER", "cognodb")
PASSWORD = os.getenv("COGNODB_PASSWORD")

driver = None
if URI and PASSWORD:
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

def run_query(query, params=None):
    if driver is None:
        raise RuntimeError("Database is not configured. Set COGNODB_URI and COGNODB_PASSWORD.")
    with driver.session() as session:
        return [record.data() for record in session.run(query, params or {})]

@app.get("/")
def index():
    try:
        roles = run_query("""
            MATCH (r:Role)
            RETURN r.name AS name, r.slug AS slug
            ORDER BY r.name
        """)
        return render_template("index.html", roles=roles, db_error=None)
    except Exception as e:
        return render_template("index.html", roles=[], db_error=str(e))

@app.get("/api/role/<slug>")
def role_details(slug):
    try:
        result = run_query("""
            MATCH (r:Role {slug: $slug})
            OPTIONAL MATCH (r)-[:REQUIRES]->(s:Skill)
            OPTIONAL MATCH (s)-[:PREREQUISITE_OF]->(p:Skill)
            OPTIONAL MATCH (r)-[:USES]->(t:Technology)
            RETURN r.name AS role,
                   r.description AS description,
                   collect(DISTINCT {name:s.name, level:s.level}) AS skills,
                   collect(DISTINCT p.name) AS prerequisites,
                   collect(DISTINCT t.name) AS technologies
        """, {"slug": slug})
        if not result:
            return jsonify({"error": "Role not found"}), 404
        data = result[0]
        data["skills"] = [x for x in data["skills"] if x.get("name")]
        data["prerequisites"] = [x for x in data["prerequisites"] if x]
        data["technologies"] = [x for x in data["technologies"] if x]
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 503

@app.get("/api/path")
def learning_path():
    skill = request.args.get("skill", "").strip()
    target = request.args.get("role", "").strip()
    if not skill or not target:
        return jsonify({"error": "skill and role are required"}), 400
    try:
        result = run_query("""
            MATCH (start:Skill {name: $skill})
            MATCH (r:Role {slug: $role})
            MATCH (r)-[:REQUIRES]->(target:Skill)
            MATCH p=(start)-[:PREREQUISITE_OF*1..4]->(target)
            RETURN target.name AS target,
                   [n IN nodes(p) | n.name] AS path
            ORDER BY length(p)
            LIMIT 10
        """, {"skill": skill, "role": target})
        return jsonify({"paths": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 503

@app.get("/api/skills")
def skills():
    try:
        return jsonify(run_query("""
            MATCH (s:Skill)
            RETURN s.name AS name
            ORDER BY s.name
        """))
    except Exception as e:
        return jsonify({"error": str(e)}), 503

@app.get("/health")
def health():
    try:
        run_query("RETURN 1 AS ok")
        return jsonify({"status": "ok", "database": "connected"})
    except Exception as e:
        return jsonify({"status": "error", "database": "unreachable", "message": str(e)}), 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
