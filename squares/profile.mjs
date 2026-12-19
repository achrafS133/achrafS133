/** @typedef {{ login: string, fullName: string, name: string, title: string, location: string, bio: string, avatarUrl: string, email: string, links: Record<string,string>, about: string[], stack: { id: string, label: string, color: string, icon?: string }[], projects: { name: string, repo: string, blurb: string }[] }} Profile */

/** @type {Profile} */
export const profile = {
  login: "achrafS133",
  fullName: "ER-RAHOUTI Achraf",
  name: "Achraf",
  title: "Data & AI Engineer · Applied ML · GenAI Systems",
  location: "Morocco",
  bio: "I build lakehouse pipelines and production-ready agent systems — governed, measurable, and shipped.",
  avatarUrl: "https://avatars.githubusercontent.com/u/150291453",
  email: "achraf.errahouti.dev@gmail.com",
  links: {
    github: "https://github.com/achrafS133",
    linkedin: "https://www.linkedin.com/in/achraf-errahouti/",
    instagram: "https://www.instagram.com/0_ash_raf_0",
    email: "mailto:achraf.errahouti.dev@gmail.com",
  },
  about: [
    "feat(profile): lakehouse + agent systems — measurable & shipped",
    "feat(data): Kafka · Fabric · Databricks · Delta Lake",
    "feat(ml): applied ML pipelines with real evaluation KPIs",
    "feat(genai): multi-agent orchestration · RAG · tool-use",
    "docs: governed ETL · auditable GenAI in production",
    "chore: Morocco · open-source on github.com/achrafS133",
  ],
  stack: [
    { id: "py", label: "Python", color: "#3572A5", icon: "python" },
    { id: "sql", label: "SQL", color: "#E38C00", icon: "azuresql" },
    { id: "ts", label: "TypeScript", color: "#3178C6", icon: "typescript" },
    { id: "dbx", label: "Databricks", color: "#FF3621", icon: "databricks" },
    { id: "delta", label: "Delta", color: "#0078D4", icon: "delta" },
    { id: "af", label: "Airflow", color: "#019BFF", icon: "apacheairflow" },
    { id: "kafka", label: "Kafka", color: "#231F20", icon: "apachekafka" },
    { id: "spark", label: "Spark", color: "#E25A1C", icon: "apachespark" },
    { id: "fabric", label: "Fabric", color: "#742774", icon: "microsoftfabric" },
    { id: "pg", label: "PostgreSQL", color: "#4169E1", icon: "postgresql" },
    { id: "torch", label: "PyTorch", color: "#EE4C2C", icon: "pytorch" },
    { id: "lang", label: "LangGraph", color: "#1C3C3C", icon: "langchain" },
    { id: "api", label: "FastAPI", color: "#009688", icon: "fastapi" },
    { id: "neo", label: "Neo4j", color: "#018BFF", icon: "neo4j" },
    { id: "qd", label: "Qdrant", color: "#DC382D", icon: "qdrant" },
    { id: "mlf", label: "MLflow", color: "#0194E2", icon: "mlflow" },
  ],
  projects: [
    {
      name: "SECOND_BRAIN",
      repo: "https://github.com/achrafS133/SECOND_BRAIN",
      blurb: "CogOS · multi-agent + Graph-RAG",
    },
    {
      name: "AgroGuard",
      repo: "https://github.com/achrafS133/AgroGuard",
      blurb: "Lakehouse + forecasting · Databricks",
    },
    {
      name: "FinanceETLHub",
      repo: "https://github.com/achrafS133/FinanceETLHub",
      blurb: "Fabric / Power BI / governed ETL",
    },
    {
      name: "openaudit-hns-",
      repo: "https://github.com/achrafS133/openaudit-hns-",
      blurb: "Agents + HITL · energy audit",
    },
  ],
};

export const fallbackStats = {
  commits: 424,
  prs: 52,
  issues: 28,
  stars: 35,
  repos: 50,
};

export const fallbackLanguages = [
  { name: "Python", pct: 58, color: "#3572A5" },
  { name: "Jupyter", pct: 12, color: "#DA5B0B" },
  { name: "TypeScript", pct: 12, color: "#3178C6" },
  { name: "JavaScript", pct: 6, color: "#f1e05a" },
  { name: "SQL", pct: 8, color: "#E38C00" },
  { name: "Other", pct: 4, color: "#8B949E" },
];