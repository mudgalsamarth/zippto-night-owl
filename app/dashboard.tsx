"use client";

import { useMemo, useState } from "react";

type Row = Record<string, string>;
type Props = { summary: Record<string, number | string>; cityCm: Row[]; cityGmv: Row[]; weekly: Row[]; cityHourly: Row[] };
const money = (n: number) => "₹" + n.toLocaleString("en-IN", { maximumFractionDigits: 2 });
const num = (v: unknown) => Number(v ?? 0);

export default function Dashboard({ summary, cityCm, cityGmv, weekly, cityHourly }: Props) {
  const [period, setPeriod] = useState("Night (00:00–03:59 IST)");
  const [city, setCity] = useState("All cities");
  const [week, setWeek] = useState("All weeks");
  const [group, setGroup] = useState("Both groups");
  const [selectedHour, setSelectedHour] = useState<number | null>(null);
  const night = period.startsWith("Night");
  const orders = night ? num(summary.since_launch_night_orders) : num(summary.since_launch_delivered_orders) - num(summary.since_launch_night_orders);
  const aov = night ? num(summary.night_aov_inr) : num(summary.day_aov_inr);
  const cm = night ? num(summary.night_contribution_margin_per_order_inr) : num(summary.day_contribution_margin_per_order_inr);
  const onTime = night ? num(summary.night_on_time_pct) : num(summary.day_on_time_pct);
  const cityRows = useMemo(() => cityCm.filter(r => city === "All cities" || r.city === city), [city, cityCm]);
  const gmvRows = useMemo(() => cityGmv.filter(r => city === "All cities" || r.city === city), [city, cityGmv]);
  const weekRows = useMemo(() => weekly.filter(r => week === "All weeks" || "Week " + r.week === week), [week, weekly]);
  const selectedCity = city === "All cities" ? null : cityCm.find(r => r.city === city);
  const selectedGmv = city === "All cities" ? null : cityGmv.find(r => r.city === city);
  const maxGmv = Math.max(...gmvRows.map(r => num(r.net_gmv_inr)), 1);
  const maxAbsCm = Math.max(...cityRows.map(r => Math.abs(num(r.cm_per_order_inr))), 1);
  const hourRows = useMemo(() => {
    const source = cityHourly.filter(r => city === "All cities" || r.city === city);
    const filtered = source.filter(r => night ? num(r.hour) <= 3 : num(r.hour) >= 4);
    const grouped = new Map<number, { hour:number; orders:number; cmTotal:number; onTimeTotal:number }>();
    for (const r of filtered) {
      const h = num(r.hour), n = num(r.orders), prev = grouped.get(h) ?? {hour:h,orders:0,cmTotal:0,onTimeTotal:0};
      prev.orders += n;
      prev.cmTotal += num(r.cm_per_order_inr) * n;
      prev.onTimeTotal += num(r.on_time_pct) * n;
      grouped.set(h, prev);
    }
    return Array.from(grouped.values()).sort((a,b)=>a.hour-b.hour).map(r=>({...r, cmPerOrder:r.orders ? r.cmTotal/r.orders : 0, onTimePct:r.orders ? r.onTimeTotal/r.orders : 0}));
  }, [cityHourly, city, night]);
  const maxHourOrders = Math.max(...hourRows.map(r=>r.orders),1);
  const selectedHourRow = hourRows.find(r => r.hour === selectedHour);
  return <main className="shell">
    <header className="topbar"><div className="brand"><span className="owl">Z</span><div><div className="eyebrow">OPERATIONS INTELLIGENCE</div><h1>Zippto <em>Night Owl</em></h1></div></div><span className="live"><i/> VERIFIED ANALYSIS · V1.1</span></header>
    <section className="hero"><div><p className="eyebrow">NIGHT COMMERCE PERFORMANCE</p><h2>Know the economics<br/><em>behind every order.</em></h2><p className="sub">A decision dashboard for late-night operations, city-level contribution margin and free-delivery experimentation.</p></div><div className="hero-stat"><span>Night orders · since launch</span><strong>{num(summary.since_launch_night_orders).toLocaleString("en-IN")}</strong><small>{num(summary.night_share_pct).toFixed(2)}% of all delivered orders</small></div></section>
    <section className="filters">
      <label>HOUR BAND<select value={period} onChange={e=>setPeriod(e.target.value)}><option>Night (00:00–03:59 IST)</option><option>Day (04:00–23:59 IST)</option></select></label>
      <label>CITY<select value={city} onChange={e=>setCity(e.target.value)}><option>All cities</option>{cityCm.map(r=><option key={r.city}>{r.city}</option>)}</select></label>
      <label>EXPERIMENT WEEK<select value={week} onChange={e=>setWeek(e.target.value)}><option>All weeks</option>{weekly.map(r=><option key={r.week}>{"Week "+r.week}</option>)}</select></label>
      <label>EXPERIMENT GROUP<select value={group} onChange={e=>setGroup(e.target.value)}><option>Both groups</option><option>Free delivery</option><option>Control</option></select></label>
    </section>
    <section className="kpis">
      <article className="kpi"><span>DELIVERED ORDERS</span><strong>{orders.toLocaleString("en-IN")}</strong><small>{period} operating window</small></article>
      <article className="kpi"><span>AVERAGE ORDER VALUE</span><strong>{money(aov)}</strong><small>Per delivered order</small></article>
      <article className="kpi"><span>CONTRIBUTION MARGIN / ORDER</span><strong className={cm < 0 ? "negative" : "positive"}>{money(cm)}</strong><small>{night ? "Includes night store fixed costs" : "Variable contribution margin"}</small></article>
      <article className="kpi"><span>ON-TIME DELIVERY</span><strong>{onTime.toFixed(2)}%</strong><small>{night ? "Night performance" : "Day performance"}</small></article>
    </section>
    <section className="panel">
      <div className="panel-head"><div><p className="eyebrow">HOURLY OPERATIONS · IST</p><h3>{night ? "Night hours" : "Day hours"} · Orders and fully loaded CM/order</h3></div><span className="unit">{city === "All cities" ? "ALL CITIES" : city.toUpperCase()}</span></div>
      <div className="chart-legend"><span><i className="legend-volume"/> Delivered orders</span><span><i className="legend-margin"/> CM / order</span><small>SELECT A BAR TO INSPECT</small></div>
      <div className="hour-chart">{hourRows.map(r=><button key={r.hour} className={"hour-column "+(selectedHour===r.hour?"chosen":"")} onClick={()=>setSelectedHour(selectedHour===r.hour?null:r.hour)} title={String(r.hour).padStart(2,"0")+":00 · "+r.orders.toLocaleString("en-IN")+" orders"}><span className="hour-count">{r.orders.toLocaleString("en-IN")}</span><span className="hour-track"><i style={{height:Math.max(2,r.orders/maxHourOrders*100)+"%"}}/></span><b>{String(r.hour).padStart(2,"0")}</b><small className={r.cmPerOrder<0?"negative":"positive"}>{money(r.cmPerOrder)}</small></button>)}</div>
      {selectedHourRow ? <div className="hour-detail"><div><span>SELECTED HOUR</span><strong>{String(selectedHourRow.hour).padStart(2,"0")}:00–{String(selectedHourRow.hour).padStart(2,"0")}:59 IST</strong></div><div><span>ORDERS</span><strong>{selectedHourRow.orders.toLocaleString("en-IN")}</strong></div><div><span>CM / ORDER</span><strong className={selectedHourRow.cmPerOrder<0?"negative":"positive"}>{money(selectedHourRow.cmPerOrder)}</strong></div><div><span>ON-TIME</span><strong>{(selectedHourRow.onTimePct*100).toFixed(1)}%</strong></div><button onClick={()=>setSelectedHour(null)}>×</button></div> : <p className="footnote">Select any hour to inspect order volume, fully loaded contribution margin and on-time performance. Night store fixed costs are allocated across orders within each enabled store-night.</p>}
    </section>
    <section className="grid two" id="city-economics">
      <article className="panel"><div className="panel-head"><div><p className="eyebrow">CITY ECONOMICS</p><h3>Night contribution margin</h3></div><span className="unit">₹ / ORDER</span></div>
        {cityRows.map(r=><button className={"city-row "+(city===r.city?"selected":"")} key={r.city} onClick={()=>setCity(city===r.city?"All cities":r.city)}><div className="bar-label"><b>{r.city}</b><strong className={num(r.cm_per_order_inr)<0?"negative":"positive"}>{money(num(r.cm_per_order_inr))}</strong></div><div className="track"><div className={num(r.cm_per_order_inr)<0?"bar neg":"bar"} style={{width:Math.max(4,Math.abs(num(r.cm_per_order_inr))/maxAbsCm*100)+"%"}}/></div><small>{num(r.night_orders).toLocaleString("en-IN")} orders · Fixed cost {money(num(r.fixed_store_cost_inr))}</small></button>)}
      </article>
      <article className="panel"><div className="panel-head"><div><p className="eyebrow">REVENUE MIX</p><h3>Net GMV by city</h3></div><span className="unit">INR</span></div>
        {gmvRows.map(r=><div className="bar-row" key={r.city}><div className="bar-label"><b>{r.city}</b><strong>{money(num(r.net_gmv_inr))}</strong></div><div className="track"><div className="bar gmv" style={{width:num(r.net_gmv_inr)/maxGmv*100+"%"}}/></div></div>)}
        <p className="footnote">Net GMV after refunds, since launch.</p>
      </article>
    </section>
    {selectedCity && <section className="panel"><div className="panel-head"><div><p className="eyebrow">CITY DRILL-DOWN</p><h3>{city} · Night operations</h3></div><span className="unit">SINCE LAUNCH</span></div><div className="kpis"><article className="kpi"><span>NIGHT ORDERS</span><strong>{num(selectedCity.night_orders).toLocaleString("en-IN")}</strong></article><article className="kpi"><span>VARIABLE CONTRIBUTION</span><strong>{money(num(selectedCity.variable_cm_inr))}</strong></article><article className="kpi"><span>FIXED STORE COST</span><strong>{money(num(selectedCity.fixed_store_cost_inr))}</strong></article><article className="kpi"><span>FULLY LOADED CM</span><strong className={num(selectedCity.fully_loaded_cm_inr)<0?"negative":"positive"}>{money(num(selectedCity.fully_loaded_cm_inr))}</strong></article></div><p className="footnote">Net GMV: {money(num(selectedGmv?.net_gmv_inr))} · Fully loaded contribution margin/order: {money(num(selectedCity.cm_per_order_inr))}. Individual customer/order records are not published.</p></section>}
    <section className="panel experiment" id="experiment"><div className="panel-head"><div><p className="eyebrow">CONTROLLED EXPERIMENT · WEEKS 9–16</p><h3>Free delivery: frequency lift over time</h3></div><div className="lift">{num(summary.free_delivery_lift_pct).toFixed(2)}%<small>overall frequency lift</small></div></div>
      <div className="legend">{(group==="Both groups"||group==="Free delivery")&&<span><i className="free"/> Free delivery</span>}{(group==="Both groups"||group==="Control")&&<span><i className="control"/> Control</span>}</div>
      <div className="weeks">{weekRows.map(r=>{const a=num(r.free_delivery_orders),b=num(r.control_orders),max=Math.max(a,b,1);return <button className={"week "+(week==="Week "+r.week?"chosen":"")} key={r.week} onClick={()=>setWeek(week==="Week "+r.week?"All weeks":"Week "+r.week)}><div className="week-bars">{(group==="Both groups"||group==="Free delivery")&&<div className="vbar freebar" style={{height:a/max*100+"%"}}/>}{(group==="Both groups"||group==="Control")&&<div className="vbar controlbar" style={{height:b/max*100+"%"}}/>}</div><b>W{r.week}</b><small>{num(r.lift_pct).toFixed(1)}% lift</small></button>})}</div>
      <div className="table-wrap"><table><thead><tr><th>Week</th>{(group==="Both groups"||group==="Control")&&<th>Control orders</th>}{(group==="Both groups"||group==="Free delivery")&&<th>Free-delivery orders</th>}<th>Frequency lift</th></tr></thead><tbody>{weekRows.map(r=><tr key={r.week}><td>Week {r.week}</td>{(group==="Both groups"||group==="Control")&&<td>{num(r.control_orders).toLocaleString("en-IN")}</td>}{(group==="Both groups"||group==="Free delivery")&&<td>{num(r.free_delivery_orders).toLocaleString("en-IN")}</td>}<td className={num(r.lift_pct)<0?"negative":"positive"}>{num(r.lift_pct).toFixed(2)}%</td></tr>)}</tbody></table></div>
    </section>
    <section className="decision"><div><p className="eyebrow">EXECUTIVE SIGNAL</p><h3>Demand is real. Profitability needs work.</h3><p>Night repeat-customer rate is <b>{num(summary.night_repeat_rate_pct).toFixed(2)}%</b>, but fully loaded night contribution margin is <b className="negative">{money(num(summary.night_contribution_margin_per_order_inr))} per order</b>. Free delivery increased night-order frequency, yet the weekly lift fades and frequency alone does not prove incremental profit.</p></div><div className="decision-number"><strong>{money(-21.52)}</strong><span>NIGHT CM / ORDER</span></div></section>
    <footer>ZIPРTO NIGHT OWL · ANALYTICS CASE STUDY · FINANCIAL VALUES IN INR <span>Verified aggregate outputs · Customer/order-level data is not published</span></footer>
  </main>;
}
