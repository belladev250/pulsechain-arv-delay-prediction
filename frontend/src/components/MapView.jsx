import { useEffect, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import borders from "../data/east_africa.json";

// Facility marker colours, worst status first.
export const MARKER = {
  stockout_expected: { color: "#dc2626", label: "Stock-out expected before next delivery" },
  shortage: { color: "#ea580c", label: "Open shortage reported" },
  at_risk: { color: "#f59e0b", label: "At risk if the delivery is late" },
  ok: { color: "#059669", label: "OK" },
};

// Country fill by average predicted shipment delay risk.
function riskColor(risk) {
  if (risk === undefined || risk === null) return "#e2e8f0";
  if (risk >= 0.2) return "#fca5a5";
  if (risk >= 0.12) return "#fde68a";
  return "#bbf7d0";
}

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function facilityPopup(f) {
  const stock = f.stock
    .map((s) => `<li>${esc(s.product_group)}: ${s.days_of_stock ?? "-"} days of stock (${esc(MARKER[s.status].label)})</li>`)
    .join("");
  return `<strong>${esc(f.facility)}</strong><br/>${esc(f.district)}, ${esc(f.country)}<br/>
    Open shortages: ${f.open_shortages}${stock ? `<ul style="margin:4px 0 0 16px;padding:0">${stock}</ul>` : ""}`;
}

export default function MapView({ data }) {
  const el = useRef(null);
  const map = useRef(null);
  const layers = useRef(null);

  useEffect(() => {
    if (map.current || !el.current) return;
    map.current = L.map(el.current, { scrollWheelZoom: false }).setView([0, 33], 5);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 12,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors · borders: Natural Earth',
    }).addTo(map.current);
    layers.current = L.layerGroup().addTo(map.current);
    return () => {
      map.current.remove();
      map.current = null;
    };
  }, []);

  useEffect(() => {
    if (!map.current || !data) return;
    layers.current.clearLayers();
    const visible = Object.keys(data.countries);
    const shapes = L.geoJSON(borders, {
      filter: (f) => visible.includes(f.properties.name),
      style: (f) => ({ color: "#475569", weight: 1, fillOpacity: 0.45, fillColor: riskColor(data.countries[f.properties.name]?.predicted_risk) }),
      onEachFeature: (f, layer) => {
        const c = data.countries[f.properties.name];
        layer.bindTooltip(
          `<strong>${esc(f.properties.name)}</strong><br/>Average predicted delay risk: ${c ? (c.predicted_risk * 100).toFixed(1) + "%" : "n/a"}` +
            (c ? `<br/>High-risk shipments: ${c.high_risk_shipments} of ${c.shipments}` : ""),
          { sticky: true }
        );
      },
    }).addTo(layers.current);
    data.facilities.forEach((f) => {
      L.circleMarker([f.lat, f.lon], {
        radius: 8 + Math.min(f.open_shortages, 6),
        color: "#ffffff",
        weight: 2,
        fillColor: MARKER[f.status].color,
        fillOpacity: 0.95,
      })
        .bindPopup(facilityPopup(f))
        .addTo(layers.current);
    });
    if (shapes.getLayers().length) map.current.fitBounds(shapes.getBounds(), { padding: [10, 10] });
  }, [data]);

  return (
    <div>
      <div ref={el} className="h-[420px] w-full rounded-lg border border-slate-200" />
      <div className="mt-3 flex flex-wrap gap-x-5 gap-y-1 text-xs text-slate-600">
        {Object.values(MARKER).map((m) => (
          <span key={m.label} className="flex items-center gap-1.5">
            <span className="inline-block h-3 w-3 rounded-full" style={{ background: m.color }} />
            {m.label}
          </span>
        ))}
        <span className="flex items-center gap-1.5"><span className="inline-block h-3 w-4" style={{ background: "#fca5a5" }} />Country risk ≥ 20%</span>
        <span className="flex items-center gap-1.5"><span className="inline-block h-3 w-4" style={{ background: "#fde68a" }} />12–20%</span>
        <span className="flex items-center gap-1.5"><span className="inline-block h-3 w-4" style={{ background: "#bbf7d0" }} />below 12%</span>
      </div>
    </div>
  );
}
