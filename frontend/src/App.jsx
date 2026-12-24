import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { useState } from "react";
import {
  GitBranch, Upload, FolderGit2, Code2, Search,
  Boxes, FileCode2, Activity, LoaderCircle,
  CheckCircle2, AlertCircle, ArrowRight,MessageCircle,
 Send,Bot,User,Sparkles} from "lucide-react";
import "./App.css";

const API = "http://127.0.0.1:8000";
function cleanAIResponse(content = "") {
  return content
    .replace(/&#x20;|&#32;|&nbsp;/gi, " ")
    .replace(/\\([*`])/g, "$1")
    .replace(/\\\./g, ".");
}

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
  const [indexReady, setIndexReady] = useState(false);
  const [assistantQuestion, setAssistantQuestion] = useState("");
  const [chatMessages, setChatMessages] = useState([]);
  const [assistantLoading, setAssistantLoading] = useState(false);

  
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
    setIndexReady(false);
    setChatMessages([]);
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

      const indexed = await request(
  `/api/v1/retrieval/${currentProject.project_id}/index`,
  { method: "POST" }
);

if (indexed.index.stored_chunks === 0) {
  throw new Error("No supported source-code files were found to index.");
}

setIndexReady(true);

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

  async function askAssistant(event) {
  event.preventDefault();

  if (!project || !indexReady || assistantLoading) {
    return;
  }

  const question = assistantQuestion.trim();

  if (!question) {
    return;
  }

  setAssistantQuestion("");
  setAssistantLoading(true);

  setChatMessages((previous) => [
    ...previous,
    {
      role: "user",
      content: question,
    },
  ]);

  try {
    const response = await request(
      `/api/v1/assistant/${project.project_id}/ask`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question,
          top_k: 5,
        }),
      }
    );

    const assistant = response.assistant;

    setChatMessages((previous) => [
      ...previous,
      {
        role: "assistant",
        content: assistant.answer,
        sources: assistant.sources || [],
      },
    ]);
  } catch (err) {
    console.error("AI Assistant error:", err);

    setChatMessages((previous) => [
      ...previous,
      {
        role: "error",
        content: err.message,
      },
    ]);
  } finally {
    setAssistantLoading(false);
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

        <button
  className={`nav-item ${activeTab === "assistant" ? "active" : ""}`}
  onClick={() => setActiveTab("assistant")}
  disabled={!indexReady}
  title={!indexReady ? "Import and index a project first" : "Open AI Assistant"}
>
  <MessageCircle size={18} /> AI Assistant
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
              activeTab === "search" ? "Semantic search" :
              "AI Code Assistant"}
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
              {activeTab === "assistant" && (
  <div className="assistant-panel">

    <div className="assistant-heading">
      <div className="assistant-icon">
        <Sparkles size={23} />
      </div>

      <div>
        <h2>CodeWise AI Assistant</h2>
        <p>
          Ask questions and understand your project using AI.
        </p>
      </div>

      <span className="ai-model-label">
        Llama 3.2 · Local AI
      </span>
    </div>

    <div className="chat-messages">

      {!chatMessages.length && (
        <div className="assistant-welcome">
          <Bot size={42} />

          <h3>Welcome to CodeWise AI</h3>

          <p>
            Your project has been indexed. Ask me anything
            about its architecture, functions, classes or code.
          </p>

          <div className="suggested-questions">
            {[
              "Explain the overall project architecture.",
              "Where is authentication implemented?",
              "Explain the main functions in this project.",
              "Which files handle database operations?",
            ].map((question) => (
              <button
                key={question}
                type="button"
                onClick={() => setAssistantQuestion(question)}
              >
                {question}
                <ArrowRight size={15} />
              </button>
            ))}
          </div>
        </div>
      )}

      {chatMessages.map((message, index) => (
        <div
          className={`chat-message ${message.role}`}
          key={index}
        >
          <div className="chat-avatar">
            {message.role === "user" ? (
              <User size={18} />
            ) : message.role === "assistant" ? (
              <Bot size={18} />
            ) : (
              <AlertCircle size={18} />
            )}
          </div>

          <div className="chat-message-body">
            <strong>
              {message.role === "user"
                ? "You"
                : message.role === "assistant"
                ? "CodeWise AI"
                : "Request failed"}
            </strong>

            <div className="markdown-response">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {cleanAIResponse(message.content)}
              </ReactMarkdown>
            </div>

            {message.sources?.length > 0 && (
              <div className="source-references">
                <strong>Referenced source files</strong>

                {message.sources.map((source, sourceIndex) => (
                  <div
                    className="source-reference"
                    key={`${source.file_path}-${sourceIndex}`}
                  >
                    <FileCode2 size={15} />

                    <span>{source.file_path}</span>

                    <small>
                      {source.start_line != null &&
                      source.end_line != null
                        ? `Lines ${source.start_line}–${source.end_line}`
                        : "Line information unavailable"}
                    </small>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      ))}

      {assistantLoading && (
        <div className="chat-message assistant">
          <div className="chat-avatar">
            <Bot size={18} />
          </div>

          <div className="chat-message-body">
            <strong>CodeWise AI</strong>
            <p className="typing-indicator">
              <LoaderCircle className="spin" size={16} />
              Analysing your code and generating an answer...
            </p>
          </div>
        </div>
      )}

    </div>

    <form
      className="assistant-input-form"
      onSubmit={askAssistant}
    >
      <input
        value={assistantQuestion}
        onChange={(event) =>
          setAssistantQuestion(event.target.value)
        }
        placeholder={
          indexReady
            ? "Ask anything about your codebase..."
            : "Import and index a project first..."
        }
        disabled={!indexReady || assistantLoading}
      />

      <button
        type="submit"
        disabled={
          !indexReady ||
          assistantLoading ||
          !assistantQuestion.trim()
        }
      >
        {assistantLoading ? (
          <LoaderCircle className="spin" size={19} />
        ) : (
          <Send size={19} />
        )}
        Ask AI
      </button>
    </form>

    <div className="assistant-footer">
      <Sparkles size={14} />
      Powered by your local Ollama model. Answers are based on retrieved project code.
    </div>

  </div>
)}
            </section>
          )}
        </div>
      </main>
    </div>
  );
}

