
import { useState } from "react";
import {
  GitBranch, Upload, FolderGit2, Code2, Search,
  Boxes, FileCode2, Activity, LoaderCircle,
  CheckCircle2, AlertCircle, ArrowRight
} from "lucide-react";
import "./App.css";

const API = "http://127.0.0.1:8000";

export default function App() {
  const [mode, setMode] = useState("zip");
  const [file, setFile] = useState(null);
  const [repoUrl, setRepoUrl] = useState("");
  const [project, setProject] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [stage, setStage] = useState("");
  const [error, setError] = useState("");
  const [activeTab, setActiveTab] = useState("overview");

  async function request(url, options = {}) {
    const response = await fetch(`${API}${url}`, options);
    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(
        data.detail || data.message || "Something went wrong."
      );
    }

    return data;
  }

  async function startProject() {
    setError("");
    setProject(null);
    setAnalysis(null);
    setResults([]);
    setLoading(true);

    try {
      let uploaded;

      setStage("Importing project...");

      if (mode === "zip") {
        if (!file) throw new Error("Please select a ZIP file.");

        const form = new FormData();
        form.append("file", file);

        uploaded = await request("/api/v1/projects/upload", {
          method: "POST",
          body: form,
        });
      } else {
        if (!repoUrl.trim()) {
          throw new Error("Please enter a repository URL.");
        }

        uploaded = await request("/api/v1/projects/import-git", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ repository_url: repoUrl }),
        });
      }

      const currentProject = uploaded.project;
      setProject(currentProject);

      setStage("Analysing source code...");

      const analysed = await request(
        `/api/v1/analysis/${currentProject.project_id}/run`,
        { method: "POST" }
      );

      setAnalysis(analysed.analysis);

      setStage("Creating semantic search index...");

      await request(
        `/api/v1/retrieval/${currentProject.project_id}/index`,
        { method: "POST" }
      );

      setStage("Project is ready!");
      setActiveTab("overview");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function searchCode(event) {
    event.preventDefault();

    if (!project || !query.trim()) return;

    setLoading(true);
    setError("");

    try {
      const response = await request(
        `/api/v1/retrieval/${project.project_id}/search`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            query,
            top_k: 5,
          }),
        }
      );

      setResults(response.search.results || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  const metrics = analysis?.metrics;

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><Code2 size={23} /></div>
          <div>
            <h2>CodeWise</h2>
            <span>Software Intelligence</span>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <button
          className={`nav-item ${activeTab === "overview" ? "active" : ""}`}
          onClick={() => setActiveTab("overview")}
        >
          <Boxes size={18} /> Project overview
        </button>

        <button
          className={`nav-item ${activeTab === "files" ? "active" : ""}`}
          onClick={() => setActiveTab("files")}
        >
          <FolderGit2 size={18} /> Code analysis
        </button>

        <button
          className={`nav-item ${activeTab === "search" ? "active" : ""}`}
          onClick={() => setActiveTab("search")}
        >
          <Search size={18} /> Semantic search
        </button>

        <div className="sidebar-bottom">
          <div className="status-dot" />
          Backend connection configured
          <span>CodeWise v1.0.0</span>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace /</span>
            <strong>
              {activeTab === "overview" ? "Overview" :
               activeTab === "files" ? "Code analysis" :
               "Semantic search"}
            </strong>
          </div>
          <div className="top-status">
            <Activity size={16} /> Local analysis environment
          </div>
        </header>

        <div className="page-content">
          <section className="hero">
            <div>
              <div className="eyebrow">AI-POWERED CODE UNDERSTANDING</div>
              <h1>Understand your<br />codebase better.</h1>
              <p>
                Import a repository, analyse its structure and
                discover code through natural-language search.
              </p>
            </div>
            <div className="hero-art">
              <Code2 size={92} strokeWidth={1} />
            </div>
          </section>

          <section className="import-card">
            <div className="section-heading">
              <div>
                <h2>Import a project</h2>
                <p>Start with a ZIP archive or public Git repository.</p>
              </div>
              <span className="step-label">STEP 01 / IMPORT</span>
            </div>

            <div className="mode-switch">
              <button
                className={mode === "zip" ? "selected" : ""}
                onClick={() => setMode("zip")}
              >
                <Upload size={17} /> ZIP upload
              </button>
              <button
                className={mode === "git" ? "selected" : ""}
                onClick={() => setMode("git")}
              >
                <GitBranch size={17} /> Git repository
              </button>
            </div>

            {mode === "zip" ? (
              <label className="upload-zone">
                <Upload size={27} />
                <strong>{file ? file.name : "Choose a project ZIP file"}</strong>
                <span>
                  {file ? "File selected" : "Click to browse your computer"}
                </span>
                <input
                  type="file"
                  accept=".zip,application/zip"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                />
              </label>
            ) : (
              <div className="repo-input">
                <GitBranch size={20} />
                <input
                  value={repoUrl}
                  onChange={(e) => setRepoUrl(e.target.value)}
                  placeholder="https://github.com/username/repository"
                />
              </div>
            )}

            <button
              className="primary-button"
              onClick={startProject}
              disabled={loading}
            >
              {loading ? (
                <><LoaderCircle className="spin" size={18} /> {stage}</>
              ) : (
                <>Import and analyse <ArrowRight size={18} /></>
              )}
            </button>

            {loading && (
              <div className="progress-area">
                <div className="progress-track">
                  <div className="progress-indicator" />
                </div>
                <span>{stage}</span>
              </div>
            )}

            {error && (
              <div className="message error">
                <AlertCircle size={18} /> {error}
              </div>
            )}

            {project && !loading && (
              <div className="message success">
                <CheckCircle2 size={18} />
                Project imported: {project.original_filename}
              </div>
            )}
          </section>

          {analysis && (
            <>
              <section className="project-heading">
                <div>
                  <span className="eyebrow">CURRENT PROJECT</span>
                  <h2>{analysis.project_name}</h2>
                  <p>Project ID: {analysis.project_id}</p>
                </div>
                <span className="ready-pill">
                  <CheckCircle2 size={15} /> Analysis complete
                </span>
              </section>

              <section className="metrics-grid">
                {[
                  ["Files analysed", metrics.successfully_analyzed, FileCode2],
                  ["Functions", metrics.total_functions, Code2],
                  ["Classes", metrics.total_classes, Boxes],
                  ["Code lines", metrics.code_lines, Activity],
                ].map(([label, value, Icon]) => (
                  <div className="metric-card" key={label}>
                    <div className="metric-top">
                      <span>{label}</span>
                      <Icon size={19} />
                    </div>
                    <strong>{value ?? 0}</strong>
                  </div>
                ))}
              </section>
            </>
          )}

          {analysis && (
            <section className="content-card">
              {activeTab === "overview" && (
                <>
                  <div className="section-heading">
                    <div>
                      <h2>Analysis summary</h2>
                      <p>High-level overview of your codebase.</p>
                    </div>
                  </div>
                  <div className="summary-grid">
                    <div><span>Total lines</span><strong>{metrics.total_lines}</strong></div>
                    <div><span>Comments</span><strong>{metrics.comment_lines}</strong></div>
                    <div><span>Imports</span><strong>{metrics.total_imports}</strong></div>
                    <div><span>Estimated complexity</span><strong>{metrics.estimated_complexity}</strong></div>
                  </div>
                </>
              )}

              {activeTab === "files" && (
                <>
                  <h2>File-level analysis</h2>
                  <p className="muted">Python files discovered in your repository.</p>
                  <div className="file-list">
                    {analysis.files.map((item, index) => (
                      <div className="file-row" key={`${item.file}-${index}`}>
                        <FileCode2 size={19} />
                        <div className="file-name">
                          <strong>{item.file}</strong>
                          <span>
                            {item.status === "success"
                              ? `${item.function_count} functions · ${item.class_count} classes · ${item.total_lines} lines`
                              : item.error}
                          </span>
                        </div>
                        <span className={item.status === "success" ? "file-ok" : "file-error"}>
                          {item.status}
                        </span>
                      </div>
                    ))}
                  </div>
                </>
              )}

              {activeTab === "search" && (
                <>
                  <h2>Search your codebase</h2>
                  <p className="muted">
                    Ask a question to find relevant code snippets.
                  </p>
                  <form className="search-form" onSubmit={searchCode}>
                    <Search size={20} />
                    <input
                      value={query}
                      onChange={(e) => setQuery(e.target.value)}
                      placeholder="Where is authentication implemented?"
                    />
                    <button disabled={loading}>Search</button>
                  </form>

                  <div className="results-list">
                    {results.map((result, index) => (
                      <div className="result-card" key={index}>
                        <div className="result-meta">
                          <FileCode2 size={16} />
                          {result.metadata.file_path}
                          <span>
                            Lines {result.metadata.start_line}–{result.metadata.end_line}
                          </span>
                        </div>
                        <pre>{result.content}</pre>
                        <small>Vector distance: {result.distance?.toFixed(4)}</small>
                      </div>
                    ))}
                    {!results.length && (
                      <div className="empty-state">
                        Search your project to see relevant code snippets.
                      </div>
                    )}
                  </div>
                </>
              )}
            </section>
          )}
        </div>
      </main>
    </div>
  );
}
