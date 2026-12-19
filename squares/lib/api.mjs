import { fallbackLanguages, fallbackStats } from "../profile.mjs";

const UA = "achraf-squares-readme/1.0";

export async function loadGitHubData(login) {
  const token = process.env.GITHUB_TOKEN || process.env.ACCESS_TOKEN || "";
  const headers = {
    Accept: "application/vnd.github+json",
    "User-Agent": UA,
  };
  if (token) headers.Authorization = `Bearer ${token}`;

  const stats = { ...fallbackStats };
  let languages = fallbackLanguages.map((l) => ({ ...l }));
  let weeks = null;

  try {
    const userRes = await fetch(`https://api.github.com/users/${login}`, { headers });
    const user = await userRes.json();
    if (user.public_repos != null) stats.repos = user.public_repos;

    const reposRes = await fetch(
      `https://api.github.com/users/${login}/repos?per_page=100&sort=updated`,
      { headers },
    );
    const repos = await reposRes.json();
    if (Array.isArray(repos)) {
      stats.stars = repos.reduce((s, r) => s + (r.stargazers_count || 0), 0);
      languages = languageBreakdown(repos);
    }

    const gql = await fetch("https://api.github.com/graphql", {
      method: "POST",
      headers: { ...headers, "Content-Type": "application/json" },
      body: JSON.stringify({
        query: `query($login:String!){
          user(login:$login){
            contributionsCollection {
              totalCommitContributions
              totalIssueContributions
              totalPullRequestContributions
              contributionCalendar {
                totalContributions
                weeks { contributionDays { contributionCount } }
              }
            }
          }
        }`,
        variables: { login },
      }),
    });
    const gqlJson = await gql.json();
    const coll = gqlJson?.data?.user?.contributionsCollection;
    const cal = coll?.contributionCalendar;
    if (cal) {
      stats.commits = cal.totalContributions ?? coll.totalCommitContributions ?? stats.commits;
      weeks = cal.weeks;
    }
    if (coll) {
      if (coll.totalPullRequestContributions != null) {
        stats.prs = coll.totalPullRequestContributions;
      }
      if (coll.totalIssueContributions != null) {
        stats.issues = coll.totalIssueContributions;
      }
    }
  } catch {
    /* use fallbacks */
  }

  if (!weeks) weeks = syntheticWeeks();
  return { stats, languages, weeks };
}

function languageBreakdown(repos) {
  const tally = {};
  for (const r of repos) {
    if (!r.language) continue;
    tally[r.language] = (tally[r.language] || 0) + 1;
  }
  const total = Object.values(tally).reduce((a, b) => a + b, 0) || 1;
  const colors = {
    Python: "#3572A5",
    Jupyter: "#DA5B0B",
    TypeScript: "#3178C6",
    JavaScript: "#f1e05a",
    SQL: "#E38C00",
    Java: "#B07219",
    HTML: "#e34c26",
    CSS: "#563d7c",
  };
  const entries = Object.entries(tally)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5);
  let used = 0;
  const out = entries.map(([name, n]) => {
    const pct = Math.round((n / total) * 100);
    used += pct;
    return { name, pct, color: colors[name] || "#8B949E" };
  });
  const remainder = 100 - used;
  if (remainder > 0) out.push({ name: "Other", pct: remainder, color: "#8B949E" });
  else if (out.length) out[out.length - 1].pct += remainder;
  return out;
}

function syntheticWeeks() {
  const weeks = [];
  for (let w = 0; w < 53; w++) {
    const days = [];
    for (let d = 0; d < 7; d++) {
      const n = Math.random() < 0.35 ? 0 : Math.floor(Math.random() * 8);
      days.push({ contributionCount: n });
    }
    weeks.push({ contributionDays: days });
  }
  return weeks;
}