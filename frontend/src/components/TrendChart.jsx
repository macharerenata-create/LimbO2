import {
  CategoryScale,
  Chart as ChartJS,
  Filler,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip,
} from "chart.js";
import { Line } from "react-chartjs-2";
import { formatDateTime } from "../api.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend, Filler);

const LEVEL_COLOR = { normal: "#2563eb", warning: "#d97706", critical: "#dc2626" };
const LOW_THRESHOLD = 50; // keep in sync with backend LOW_STO2_WARNING

export default function TrendChart({ rows }) {
  // Two-line labels: reading number + date. The number keeps readings apart
  // when several are entered within the same minute (found in user testing).
  const labels = rows.map((r, i) => [`#${i + 1}`, formatDateTime(r.measured_at)]);
  const hasContra = rows.some((r) => r.contralateral_sto2 != null);

  const data = {
    labels,
    datasets: [
      {
        label: "Monitored limb StO₂ (%)",
        data: rows.map((r) => r.sto2),
        borderColor: "#2563eb",
        backgroundColor: "rgba(37, 99, 235, 0.08)",
        fill: true,
        tension: 0.25,
        pointRadius: 5,
        pointHoverRadius: 7,
        pointBackgroundColor: rows.map((r) => LEVEL_COLOR[r.alert_level] || "#2563eb"),
        pointBorderColor: "#fff",
      },
      ...(hasContra
        ? [{
            label: "Contralateral limb StO₂ (%)",
            data: rows.map((r) => r.contralateral_sto2),
            borderColor: "#64748b",
            borderDash: [6, 4],
            pointRadius: 3,
            tension: 0.25,
            spanGaps: true,
          }]
        : []),
      {
        label: `Low threshold (${LOW_THRESHOLD}%)`,
        data: rows.map(() => LOW_THRESHOLD),
        borderColor: "rgba(220, 38, 38, 0.5)",
        borderWidth: 1,
        borderDash: [2, 3],
        pointRadius: 0,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { mode: "index", intersect: false },
    scales: {
      y: { min: 0, max: 100, title: { display: true, text: "StO₂ (%)" } },
      x: { ticks: { maxRotation: 0, autoSkip: true, maxTicksLimit: 10 } },
    },
    plugins: {
      legend: { position: "bottom" },
      tooltip: {
        callbacks: {
          title: (items) => labels[items[0].dataIndex].join(" · "),
          afterBody: (items) => {
            const r = rows[items[0].dataIndex];
            return r && r.alerts.length ? ["", ...r.alerts] : [];
          },
        },
      },
    },
  };

  return (
    <div className="chart-box">
      <Line data={data} options={options} />
    </div>
  );
}
