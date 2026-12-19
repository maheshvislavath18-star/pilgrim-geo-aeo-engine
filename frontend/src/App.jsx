import React from "react";
import { useEffect, useMemo, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

const API = "http://127.0.0.1:8000";

const BRANDS = [
  "Pilgrim",
  "Minimalist",
  "Mamaearth",
  "The Derma Co",
  "Plum",
  "WOW Skin Science",
];

function App() {
  const [questions, setQuestions] = useState([]);
  const [sov, setSov] = useState([]);
  const [stats, setStats] = useState({
    total_questions: 0,
    total_groups: 0,
    share_of_voice_records: 0,
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState("");
  const [drafts, setDrafts] = React.useState([]);
  const loadDrafts = async () => {
  try {
    const response = await fetch(`${API}/content-drafts`);
    const data = await response.json();
    setDrafts(data);
  } catch (error) {
    console.error("Draft loading failed:", error);
  }
};

<section className="panel">
  <h2>Content Opportunities</h2>

  {drafts.length === 0 ? (
    <p>No content drafts available yet.</p>
  ) : (
    drafts.map((draft) => (
      <article key={draft.id} className="question-item">
        <h3>{draft.title}</h3>
        <p>{draft.content_type}</p>
        <pre style={{ whiteSpace: "pre-wrap" }}>
          {draft.content}
        </pre>
      </article>
    ))
  )}
</section>

  async function loadDashboard() {
    try {
      setError("");

      const [questionResponse, sovResponse, statsResponse] =
        await Promise.all([
          fetch(`${API}/questions`),
          fetch(`${API}/share-of-voice`),
          fetch(`${API}/stats`),
        ]);

      if (!questionResponse.ok || !sovResponse.ok || !statsResponse.ok) {
        throw new Error("Backend returned an error.");
      }

      const questionData = await questionResponse.json();
      const sovData = await sovResponse.json();
      const statsData = await statsResponse.json();

      setQuestions(questionData);
      setSov(sovData);
      setStats(statsData);
      setLastUpdated(new Date().toLocaleString());
    } catch (err) {
      setError(
        "Cannot connect to backend. Start the FastAPI server on port 8000."
      );
    }
  }

  async function runAnalysis() {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API}/run-analysis`, {
        method: "POST",
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || "Analysis failed.");
      }

      await loadDashboard();

      if (result.warnings?.length) {
        setError(result.warnings.join(" | "));
      } else {
        alert("Analysis completed successfully!");
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  const groupedQuestions = useMemo(() => {
    const groups = new Map();

    questions.forEach((item) => {
      const key = item.group_id || `question-${item.id}`;

      if (!groups.has(key)) {
        groups.set(key, {
          group_id: key,
          question: item.question_text,
          mentions: 0,
          latest_date: item.created_at || "",
        });
      }

      groups.get(key).mentions += 1;
    });

    return Array.from(groups.values()).sort(
      (a, b) => b.mentions - a.mentions
    );
  }, [questions]);

  const latestRunDate = sov.length
    ? sov[0].run_date
    : "Not available";

  const chartData = useMemo(() => {
    const latestModel = sov[0]?.model;

    const latestDate = sov
      .filter((item) => item.model === latestModel)
      .reduce((latest, item) => {
        return item.run_date > latest ? item.run_date : latest;
      }, "");

    return BRANDS.map((brand) => {
      const matching = sov.filter(
        (item) =>
          item.brand === brand &&
          item.model === latestModel &&
          item.run_date === latestDate
      );

      const answers = matching.reduce(
        (sum, item) => sum + item.answers_mentioning,
        0
      );

      const total = matching.reduce(
        (sum, item) => sum + item.total_questions,
        0
      );

      return {
        brand,
        share: total ? Number(((answers / total) * 100).toFixed(1)) : 0,
      };
    });
  }, [sov]);

  const contentDrafts = [
    {
      title: "Customer question content drafts",
      description:
        "AI-generated Markdown drafts are saved in output/content after a successful analysis.",
    },
  ];

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-logo">P</div>
        <h2>Pilgrim</h2>
        <p className="sidebar-caption">GEO / AEO ENGINE</p>

        <nav>
          <a className="active" href="#overview">Overview</a>
          <a href="#questions">Customer Questions</a>
          <a href="#visibility">Share of Voice</a>
          <a href="#content">Content Opportunities</a>
        </nav>

        <div className="sidebar-bottom">
          <span className="status-dot" />
          Research dashboard
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">PILGRIM / AI SEARCH INTELLIGENCE</p>
            <h1>GEO Visibility Dashboard</h1>
            <p className="subtitle">
              Understand customer questions and brand visibility in AI answers.
            </p>
          </div>

          <button
            className="run-button"
            onClick={runAnalysis}
            disabled={loading}
          >
            {loading ? "Running analysis..." : "Run Analysis"}
          </button>
        </header>

        {error && <div className="error-banner">{error}</div>}

        <section id="overview" className="stats-grid">
          <div className="stat-card">
            <span>Total discussions</span>
            <strong>{stats.total_questions}</strong>
            <small>Collected source records</small>
          </div>

          <div className="stat-card">
            <span>Question groups</span>
            <strong>{stats.total_groups}</strong>
            <small>Distinct grouped topics</small>
          </div>

          <div className="stat-card">
            <span>SoV records</span>
            <strong>{stats.share_of_voice_records}</strong>
            <small>Stored brand measurements</small>
          </div>

          <div className="stat-card">
            <span>Latest measurement</span>
            <strong className="date-value">{latestRunDate}</strong>
            <small>Last recorded run date</small>
          </div>
        </section>

        <section id="visibility" className="panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">COMPETITIVE INTELLIGENCE</p>
              <h2>Brand Share of Voice</h2>
              <p className="subtitle">
                Percentage of measured answers containing each brand.
              </p>
            </div>
            <span className="model-tag">
              {sov[0]?.model || "Awaiting data"}
            </span>
          </div>

          <div className="chart-container">
            {sov.length ? (
              <ResponsiveContainer width="100%" height={310}>
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="brand" tick={{ fontSize: 11 }} />
                  <YAxis
                    domain={[0, 100]}
                    tickFormatter={(value) => `${value}%`}
                  />
                  <Tooltip
                    formatter={(value) => [`${value}%`, "Share of Voice"]}
                  />
                  <Bar
                    dataKey="share"
                    fill="#b9a1c9"
                    radius={[6, 6, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="empty-state">
                <strong>No Share of Voice data yet</strong>
                <p>Run an analysis after configuring the OpenAI API.</p>
              </div>
            )}
          </div>
          <p className="footnote">
            This is textual brand-mention measurement for the configured model,
            not a measurement of all AI platforms or citations.
          </p>
        </section>

        <section id="questions" className="panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">VOICE OF CUSTOMER</p>
              <h2>Top Customer Questions</h2>
              <p className="subtitle">
                Similar discussions grouped into customer topics.
              </p>
            </div>
            <span className="count-tag">
              {groupedQuestions.length} groups
            </span>
          </div>

          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Question</th>
                  <th>Group ID</th>
                  <th>Records</th>
                </tr>
              </thead>

              <tbody>
                {groupedQuestions.slice(0, 30).map((item) => (
                  <tr key={item.group_id}>
                    <td>{item.question}</td>
                    <td>{item.group_id}</td>
                    <td>{item.mentions}</td>
                  </tr>
                ))}

                {!groupedQuestions.length && (
                  <tr>
                    <td colSpan="3" className="empty-table">
                      No discussions collected yet.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        <section id="content" className="panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">CONTENT STRATEGY</p>
              <h2>Content Opportunities</h2>
              <p className="subtitle">
                Drafts generated from high-frequency customer questions.
              </p>
            </div>
          </div>

          {contentDrafts.map((draft) => (
            <div className="content-card" key={draft.title}>
              <h3>{draft.title}</h3>
              <p>{draft.description}</p>
              <code>output/content/</code>
            </div>
          ))}
        </section>

        <footer>
          <span>GEO / AEO Visibility Engine</span>
          <span>
            {lastUpdated
              ? `Dashboard refreshed: ${lastUpdated}`
              : "Waiting for backend data"}
          </span>
        </footer>
      </main>
    </div>
  );
}

export default App;