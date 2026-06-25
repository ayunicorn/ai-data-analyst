import { useCallback, useEffect, useRef, useState } from "react";
import Plot from "react-plotly.js";
import {
  Activity,
  AlertCircle,
  ArrowRight,
  BarChart3,
  BrainCircuit,
  Check,
  ChevronRight,
  Clock3,
  Database,
  Download,
  FileSpreadsheet,
  History,
  Lightbulb,
  Menu,
  Rows3,
  ShieldCheck,
  Sparkles,
  Table2,
  UploadCloud,
  X,
  Zap,
} from "lucide-react";
import {
  getAnalysis,
  getHealth,
  getHistory,
  reportUrl,
  uploadDataset,
} from "./api";

const format = new Intl.NumberFormat("en-US");

function WorkflowSteps({ current }) {
  return (
    <div className="workflow-steps" aria-label="Analysis progress">
      {["Choose CSV", "Analyze", "Explore"].map((label, index) => (
        <div className={current >= index + 1 ? "complete" : ""} key={label}>
          <span>{current > index + 1 ? <Check /> : index + 1}</span>
          <small>{label}</small>
        </div>
      ))}
    </div>
  );
}

function Sidebar({ active, setActive, history, onSelect, open, close }) {
  return (
    <aside className={`sidebar ${open ? "sidebar-open" : ""}`}>
      <div className="brand">
        <span className="brand-mark">
          <Sparkles size={19} />
        </span>
        <span>
          DataLens <em>AI</em>
        </span>
      </div>
      <button className="mobile-close" onClick={close} aria-label="Close menu">
        <X />
      </button>
      <nav>
        <p className="nav-label">Workspace</p>
        <button
          className={active === "analyze" ? "active" : ""}
          onClick={() => {
            setActive("analyze");
            close();
          }}
        >
          <BarChart3 /> New analysis
        </button>
        <button
          className={active === "history" ? "active" : ""}
          onClick={() => {
            setActive("history");
            close();
          }}
        >
          <History /> History <span className="count">{history.length}</span>
        </button>
      </nav>
      <div className="recent-list">
        <p className="nav-label">Recent datasets</p>
        {history.slice(0, 4).map((item) => (
          <button
            key={item.id}
            onClick={() => {
              onSelect(item.id);
              close();
            }}
          >
            <FileSpreadsheet />
            <span>
              <strong>{item.filename}</strong>
              <small>{format.format(item.row_count)} rows</small>
            </span>
          </button>
        ))}
        {!history.length && (
          <p className="empty-recent">Your analyses will appear here.</p>
        )}
      </div>
      <div className="privacy-card">
        <ShieldCheck />
        <div>
          <strong>Your data stays private</strong>
          <p>Files are processed securely by your own backend.</p>
        </div>
      </div>
      <div className="sidebar-footer">
        <span className="avatar">DA</span>
        <div>
          <strong>Data Analyst</strong>
          <small>Portfolio workspace</small>
        </div>
      </div>
    </aside>
  );
}

function UploadPanel({ onResult }) {
  const [file, setFile] = useState(null);
  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const inputRef = useRef();

  const choose = (files) => {
    const next = files?.[0];
    if (!next) return;
    if (!next.name.toLowerCase().endsWith(".csv")) {
      setError("Please choose a CSV file.");
      return;
    }
    if (next.size > 10 * 1024 * 1024) {
      setError("That file is larger than the 10 MB limit.");
      return;
    }
    if (!next.size) {
      setError("That file is empty.");
      return;
    }
    setError("");
    setFile(next);
  };
  const run = async (chosen) => {
    const target = chosen || file;
    if (!target) return;
    setLoading(true);
    setError("");
    try {
      onResult(await uploadDataset(target));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };
  const sample = async () => {
    try {
      const blob = await (await fetch("/sample-sales.csv")).blob();
      const sampleFile = new File([blob], "sample-sales.csv", {
        type: "text/csv",
      });
      setFile(sampleFile);
      await run(sampleFile);
    } catch {
      setError("Could not load the sample dataset.");
    }
  };
  return (
    <section className="upload-section">
      <WorkflowSteps current={file ? 2 : 1} />
      <div className="eyebrow">
        <span></span> AI-powered data analysis
      </div>
      <h1>
        Turn your CSV into
        <br />
        <span>clear decisions.</span>
      </h1>
      <p className="hero-copy">
        Upload a dataset. Get a quality audit, interactive visualizations, and
        an executive brief in seconds.
      </p>
      <div
        className={`drop-zone ${dragging ? "dragging" : ""} ${file ? "has-file" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          choose(e.dataTransfer.files);
        }}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".csv,text/csv"
          onChange={(e) => choose(e.target.files)}
        />
        <div className="upload-icon">{file ? <Check /> : <UploadCloud />}</div>
        {file ? (
          <>
            <h3>{file.name}</h3>
            <p>{(file.size / 1024).toFixed(1)} KB · Ready to analyze</p>
            <button
              className="change-file"
              onClick={() => inputRef.current?.click()}
            >
              Choose a different file
            </button>
          </>
        ) : (
          <>
            <h3>Drop your CSV file here</h3>
            <p>
              or{" "}
              <button onClick={() => inputRef.current?.click()}>
                browse from your computer
              </button>
            </p>
          </>
        )}
        <small>CSV only · Maximum 10 MB</small>
      </div>
      {error && (
        <div className="error" role="alert">
          <AlertCircle /> {error}
        </div>
      )}
      <div className="upload-actions">
        <button
          className="primary"
          disabled={!file || loading}
          onClick={() => run()}
        >
          {loading ? (
            <>
              <span className="spinner" /> Analyzing your data…
            </>
          ) : (
            <>
              Analyze dataset <ArrowRight />
            </>
          )}
        </button>
        <button className="secondary" disabled={loading} onClick={sample}>
          <Zap /> Try sample data
        </button>
      </div>
      <div className="feature-strip">
        <div>
          <span>
            <Activity />
          </span>
          <strong>Quality audit</strong>
          <small>Missing data & outliers</small>
        </div>
        <div>
          <span>
            <BarChart3 />
          </span>
          <strong>Smart charts</strong>
          <small>Automatic visualizations</small>
        </div>
        <div>
          <span>
            <BrainCircuit />
          </span>
          <strong>AI brief</strong>
          <small>Insights & next steps</small>
        </div>
      </div>
    </section>
  );
}

function Metric({ icon: IconComponent, label, value, detail, tone }) {
  return (
    <div className={`metric ${tone || ""}`}>
      <span className="metric-icon">
        <IconComponent />
      </span>
      <div>
        <small>{label}</small>
        <strong>{value}</strong>
        <p>{detail}</p>
      </div>
    </div>
  );
}

function InsightList({ icon: IconComponent, title, items, numbered }) {
  return (
    <div className="insight-block">
      <h3>
        <IconComponent /> {title}
      </h3>
      <div className="insight-items">
        {items.map((item, index) => (
          <div key={item}>
            <span>{numbered ? index + 1 : <Check />}</span>
            <p>{item}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

function Dashboard({ result, onReset }) {
  const [tab, setTab] = useState("overview");
  const o = result.overview;
  const completeness = (
    100 -
    (o.missing_cells / Math.max(1, o.rows * o.columns)) * 100
  ).toFixed(1);
  const plotLayout = (chart) => ({
    ...chart.layout,
    autosize: true,
    paper_bgcolor: "transparent",
    plot_bgcolor: "transparent",
    font: { color: "#999caf", family: "Inter, sans-serif", size: 11 },
    margin: { l: 52, r: 20, t: 18, b: 50 },
    xaxis: {
      ...chart.layout?.xaxis,
      gridcolor: "#292b3c",
      zerolinecolor: "#393b4d",
    },
    yaxis: {
      ...chart.layout?.yaxis,
      gridcolor: "#292b3c",
      zerolinecolor: "#393b4d",
    },
  });
  return (
    <section className="dashboard">
      <WorkflowSteps current={3} />
      <div className="dashboard-head">
        <div>
          <button className="back-link" onClick={onReset}>
            ← New analysis
          </button>
          <div className="file-title">
            <span>
              <FileSpreadsheet />
            </span>
            <div>
              <h1>{result.filename}</h1>
              <p>
                Analyzed {new Date(result.created_at).toLocaleString()} ·{" "}
                {result.insights.source === "gemini"
                  ? "Gemini-powered"
                  : "Smart local analysis"}
              </p>
            </div>
          </div>
        </div>
        <a className="download" href={reportUrl(result.id)}>
          <Download /> Download report
        </a>
      </div>
      <div className="tabs">
        {["overview", "visualizations", "data quality"].map((item) => (
          <button
            className={tab === item ? "active" : ""}
            onClick={() => setTab(item)}
            key={item}
          >
            {item}
          </button>
        ))}
      </div>
      {tab === "overview" && (
        <>
          <div className="metrics-grid">
            <Metric
              icon={Rows3}
              label="Total rows"
              value={format.format(o.rows)}
              detail={`${o.columns} columns detected`}
            />
            <Metric
              icon={Check}
              label="Completeness"
              value={`${completeness}%`}
              detail={`${format.format(o.missing_cells)} missing cells`}
              tone="green"
            />
            <Metric
              icon={AlertCircle}
              label="Potential outliers"
              value={format.format(
                result.outliers.reduce((s, x) => s + x.count, 0),
              )}
              detail="Using the IQR method"
              tone="amber"
            />
            <Metric
              icon={Database}
              label="Dataset size"
              value={`${o.memory_kb} KB`}
              detail={`${o.numeric_columns} numeric fields`}
              tone="violet"
            />
          </div>
          <div className="executive-card">
            <div className="ai-label">
              <Sparkles /> Executive summary{" "}
              <span>
                {result.insights.source === "gemini"
                  ? "GEMINI AI"
                  : "AUTO ANALYSIS"}
              </span>
            </div>
            <p>{result.insights.executive_summary}</p>
          </div>
          <div className="insights-grid">
            <InsightList
              icon={Lightbulb}
              title="Key insights"
              items={result.insights.key_insights}
            />
            <InsightList
              icon={ArrowRight}
              title="Recommended actions"
              items={result.insights.recommendations}
              numbered
            />
          </div>
          <div className="follow-up">
            <div>
              <BrainCircuit />
              <span>
                <strong>Keep exploring</strong>
                <small>Questions worth asking next</small>
              </span>
            </div>
            <div className="question-chips">
              {result.insights.follow_up_questions.map((q) => (
                <span key={q}>
                  {q}
                  <ChevronRight />
                </span>
              ))}
            </div>
          </div>
        </>
      )}
      {tab === "visualizations" && (
        <div className="charts-grid">
          {result.charts.map((chart) => (
            <div className="chart-card" key={chart.id}>
              <h3>{chart.title}</h3>
              <Plot
                data={chart.data}
                layout={plotLayout(chart)}
                config={{ displaylogo: false, responsive: true }}
                useResizeHandler
                style={{ width: "100%", height: 330 }}
              />
            </div>
          ))}
        </div>
      )}
      {tab === "data quality" && <QualityTables result={result} />}
    </section>
  );
}

function QualityTables({ result }) {
  return (
    <div className="quality-grid">
      <div className="table-card">
        <div className="card-head">
          <h3>
            <Table2 /> Column profile
          </h3>
          <span>{result.columns.length} fields</span>
        </div>
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th>Column</th>
                <th>Type</th>
                <th>Unique</th>
                <th>Missing</th>
              </tr>
            </thead>
            <tbody>
              {result.columns.map((row) => (
                <tr key={row.name}>
                  <td>{row.name}</td>
                  <td>
                    <code>{row.dtype}</code>
                  </td>
                  <td>{format.format(row.unique)}</td>
                  <td>{format.format(row.missing)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      <div className="table-card">
        <div className="card-head">
          <h3>
            <Activity /> Missing values
          </h3>
          <span>Completeness audit</span>
        </div>
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th>Column</th>
                <th>Missing rows</th>
                <th>Missing share</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {result.missing_values.map((row) => (
                <tr key={row.column}>
                  <td>{row.column}</td>
                  <td>{format.format(row.count)}</td>
                  <td>{row.percentage}%</td>
                  <td>{row.count ? "Review" : "Complete"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      {!!result.statistics.length && (
        <div className="table-card">
          <div className="card-head">
            <h3>
              <BarChart3 /> Summary statistics
            </h3>
            <span>Numeric fields</span>
          </div>
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>Column</th>
                  <th>Count</th>
                  <th>Mean</th>
                  <th>Std. dev.</th>
                  <th>Min</th>
                  <th>Median</th>
                  <th>Max</th>
                </tr>
              </thead>
              <tbody>
                {result.statistics.map((row) => (
                  <tr key={row.column}>
                    <td>{row.column}</td>
                    <td>{row.count}</td>
                    <td>{row.mean}</td>
                    <td>{row.std}</td>
                    <td>{row.min}</td>
                    <td>{row["50%"]}</td>
                    <td>{row.max}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
      <div className="table-card">
        <div className="card-head">
          <h3>
            <AlertCircle /> Outlier report
          </h3>
          <span>IQR method</span>
        </div>
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th>Column</th>
                <th>Count</th>
                <th>Share</th>
                <th>Expected range</th>
              </tr>
            </thead>
            <tbody>
              {result.outliers.map((row) => (
                <tr key={row.column}>
                  <td>{row.column}</td>
                  <td>{row.count}</td>
                  <td>{row.percentage}%</td>
                  <td>
                    {row.lower_bound} — {row.upper_bound}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

function HistoryView({ history, onSelect }) {
  return (
    <section className="history-view">
      <div className="eyebrow">
        <span></span> Saved locally
      </div>
      <h1>Analysis history</h1>
      <p>Return to any dataset you analyzed in this workspace.</p>
      <div className="history-cards">
        {history.map((item) => (
          <button key={item.id} onClick={() => onSelect(item.id)}>
            <span className="history-icon">
              <FileSpreadsheet />
            </span>
            <span>
              <strong>{item.filename}</strong>
              <small>
                <Clock3 /> {new Date(item.created_at).toLocaleString()}
              </small>
            </span>
            <span className="history-meta">
              {format.format(item.row_count)} rows · {item.column_count} cols{" "}
              <ChevronRight />
            </span>
          </button>
        ))}
        {!history.length && (
          <div className="empty-state">
            <History />
            <h3>No analyses yet</h3>
            <p>Upload your first CSV to get started.</p>
          </div>
        )}
      </div>
    </section>
  );
}

export default function App() {
  const [active, setActive] = useState("analyze");
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [menuOpen, setMenuOpen] = useState(false);
  const [apiOnline, setApiOnline] = useState(null);
  const refresh = useCallback(
    () =>
      getHistory()
        .then((data) => setHistory(data.items))
        .catch(() => {}),
    [],
  );
  useEffect(() => {
    refresh();
    getHealth()
      .then(() => setApiOnline(true))
      .catch(() => setApiOnline(false));
  }, [refresh]);
  const receive = (data) => {
    setResult(data);
    setActive("analyze");
    refresh();
  };
  const select = async (id) => {
    try {
      receive(await getAnalysis(id));
    } catch {
      /* history may be stale */
    }
  };
  return (
    <div className="app-shell">
      <Sidebar
        active={active}
        setActive={setActive}
        history={history}
        onSelect={select}
        open={menuOpen}
        close={() => setMenuOpen(false)}
      />
      <main>
        <header className="mobile-header">
          <div className="brand">
            <span className="brand-mark">
              <Sparkles size={18} />
            </span>
            DataLens <em>AI</em>
          </div>
          <button onClick={() => setMenuOpen(true)}>
            <Menu />
          </button>
        </header>
        <div className={`api-status ${apiOnline === false ? "offline" : ""}`}>
          <span></span>
          {apiOnline === false
            ? "API offline"
            : apiOnline
              ? "API connected"
              : "Connecting…"}
        </div>
        {active === "history" ? (
          <HistoryView history={history} onSelect={select} />
        ) : result ? (
          <Dashboard result={result} onReset={() => setResult(null)} />
        ) : (
          <UploadPanel onResult={receive} />
        )}
        <footer>
          Built with React, FastAPI, Pandas & Gemini · Your data, your
          infrastructure.
        </footer>
      </main>
      {menuOpen && (
        <button
          className="overlay"
          aria-label="Close menu"
          onClick={() => setMenuOpen(false)}
        />
      )}
    </div>
  );
}
