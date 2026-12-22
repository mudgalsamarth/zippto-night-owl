import fs from "node:fs";
import path from "node:path";
import Dashboard from "./dashboard";

function readCsv(file: string) {
  const text = fs.readFileSync(path.join(process.cwd(), "outputs", file), "utf8").trim();
  const [header, ...lines] = text.split(/\r?\n/);
  const keys = header.split(",");
  return lines.map((line) => {
    const values = line.split(",");
    return Object.fromEntries(keys.map((key, index) => [key, values[index] ?? ""]));
  });
}

export default function Home() {
  const summary = JSON.parse(fs.readFileSync(path.join(process.cwd(), "outputs", "analysis_summary.json"), "utf8"));
  const cityCm = readCsv("night_cm_by_city.csv");
  const cityGmv = readCsv("net_gmv_by_city.csv");
  const weekly = readCsv("weekly_experiment_lift.csv");
  const cityHourly = readCsv("city_hourly_metrics_since_launch.csv");
  return <Dashboard summary={summary} cityCm={cityCm} cityGmv={cityGmv} weekly={weekly} cityHourly={cityHourly} />;
}
