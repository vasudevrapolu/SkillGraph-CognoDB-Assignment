# SkillGraph — CognoDB Graph Database Application

SkillGraph is a small career-path explorer backed by CognoDB. It models roles, skills, technologies and skill prerequisites as a connected graph.

## Why a graph database?

The useful questions in this application are relationship-heavy: *Which skills does a role require? Which technologies are connected to that role? What prerequisite chain connects one skill to another?* These are naturally represented as nodes and typed relationships. A graph traversal can follow an arbitrary prerequisite chain without repeatedly joining a growing number of relational tables.

## Data model

```mermaid
graph LR
  R[Role] -->|REQUIRES| S[Skill]
  R -->|USES| T[Technology]
  S -->|PREREQUISITE_OF| S2[Skill]
```

Nodes:
- `Role(name, slug, description)`
- `Skill(name, level)`
- `Technology(name)`

Relationships:
- `Role-[:REQUIRES]->Skill`
- `Role-[:USES]->Technology`
- `Skill-[:PREREQUISITE_OF]->Skill`

## Main graph queries

1. Role exploration uses `Role -> REQUIRES -> Skill` and `Role -> USES -> Technology`.
2. The learning-path endpoint uses a multi-hop traversal:
   `(:Skill)-[:PREREQUISITE_OF*1..4]->(:Skill)`.
3. All application queries use Neo4j/CognoDB driver parameters rather than string-concatenated Cypher.

## Setup

### 1. Create CognoDB

Create a free instance at https://console.cognodb.com/signup. The assignment specifies a `bolt+s://...databases.cognodb.cloud` URI and user `cognodb`. Save the generated password immediately because it is shown once.

### 2. Local setup

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set:

```text
COGNODB_URI=bolt+s://YOUR-INSTANCE.databases.cognodb.cloud
COGNODB_USER=cognodb
COGNODB_PASSWORD=YOUR_PASSWORD
```

Load environment variables before running. On Windows PowerShell:

```powershell
$env:COGNODB_URI="bolt+s://YOUR-INSTANCE.databases.cognodb.cloud"
$env:COGNODB_USER="cognodb"
$env:COGNODB_PASSWORD="YOUR_PASSWORD"
```

Then seed:

```bash
python seed.py
```

Run:

```bash
python app.py
```

Open `http://localhost:5000`.

## Deployment

The included `render.yaml` and `Procfile` are suitable for a free Render web service. Add the three environment variables in the hosting dashboard. Never commit `.env` or the CognoDB password.

## Error handling

The UI displays a database-unavailable state and `/health` returns HTTP 503 if CognoDB cannot be reached.

## Project structure

```text
.
├── app.py
├── seed.py
├── requirements.txt
├── Procfile
├── render.yaml
├── .env.example
├── .gitignore
├── README.md
├── templates/
│   └── index.html
└── static/
    └── styles.css
```

## Demo recording

Record a 60–90 second walkthrough:
1. Open the hosted app.
2. Select a role.
3. Show required skills, technologies and prerequisites.
4. Run the multi-hop learning-path search.
5. Briefly explain why the data is modeled as a graph.

## Submission

Email the GitHub repository URL and hosted demo URL to `hr@wexa.ai` with subject:

`CognoDB Assignment 2 – <Your Name>`

Keep the CognoDB instance running after submission.
