/** @typedef {{ login: string, name: string, email: string, links: Record<string,string>, about: string[], stack: { id: string, label: string, color: string }[], projects: { name: string, repo: string, blurb: string }[] }} Profile */

/** @type {Profile} */
export const profile = {
  login: "achrafS133",
  name: "Achraf",
  email: "achraf.errahouti.dev@gmail.com",
  links: {
    github: "https://github.com/achrafS133",
    linkedin: "https://www.linkedin.com/in/achraf-errahouti-13b819359/",
    instagram: "https://www.instagram.com/0_ash_raf_0",
    x: "https://x.com/zchdev47",
    email: "mailto:achraf.errahouti.dev@gmail.com",
  },
  about: [
    "feat: ship lakehouse pipelines on Azure & Fabric",
    "feat: production GenAI — LangGraph, RAG, tool-use",
    "chore: govern data with Delta, Airflow, Kafka",
    "docs: Morocco · Data & AI Engineer",
  ],
  stack: [
    { id: "py", label: "Python", color: "#3572A5" },
    { id: "db", label: "Databricks", color: "#FF3621" },
    { id: "kafka", label: "Kafka", color: "#231F20" },
    { id: "torch", label: "PyTorch", color: "#EE4C2C" },
    { id: "lang", label: "LangGraph", color: "#1C3C3C" },
    { id: "docker", label: "Docker", color: "#2496ED" },
    { id: "azure", label: "Azure", color: "#0078D4" },
    { id: "sql", label: "SQL", color: "#E38C00" },
  ],
  projects: [
    {
      name: "SECOND_BRAIN",
      repo: "https://github.com/achrafS133/SECOND_BRAIN",
      blurb: "CogOS · multi-agent knowledge graph",
    },
    {
      name: "OpenAudit-HNS",
      repo: "https://github.com/achrafS133/openaudit-hns-",
      blurb: "Shift risk · precision@10 ≈ 0.98",
    },
    {
      name: "FinanceETLHub",
      repo: "https://github.com/achrafS133/FinanceETLHub",
      blurb: "Finance lakehouse · Airflow",
    },
    {
      name: "AgroGuard",
      repo: "https://github.com/achrafS133/AgroGuard",
      blurb: "Market analytics · Databricks",
    },
  ],
};

/** Default stats / language split (overwritten by API when token present). */
export const fallbackStats = {
  commits: 424,
  prs: 48,
  issues: 24,
  stars: 32,
  repos: 49,
};

/** Percentages must sum to 100 */
export const fallbackLanguages = [
  { name: "Python", pct: 52, color: "#3572A5" },
  { name: "Jupyter", pct: 14, color: "#DA5B0B" },
  { name: "TypeScript", pct: 10, color: "#3178C6" },
  { name: "SQL", pct: 9, color: "#E38C00" },
  { name: "Java", pct: 8, color: "#B07219" },
  { name: "Other", pct: 7, color: "#8B949E" },
];