import { useEffect, useState } from "react";
import { api } from "../api.js";
import Card from "../components/Card.jsx";
import Field, { inputClass } from "../components/Field.jsx";
import Select from "../components/Select.jsx";
import Button from "../components/Button.jsx";

export const STOCK_STATUS = {
  stockout_expected: { label: "Stock-out expected", style: "bg-red-100 text-red-700" },
  at_risk: { label: "At risk", style: "bg-amber-100 text-amber-700" },
  ok: { label: "OK", style: "bg-emerald-100 text-emerald-700" },
};

const NO_SUPPLIER = "(not known)";

function fmtDate(iso) {
  if (!iso) return "-";
  return new Date(iso + "T00:00:00").toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });
}

export default function StockPage({ options, user }) {
  const lockCountry = user.role !== "admin";
  const lockDistrict = user.role === "district";
  const blank = {
    facility: "",
    district: lockDistrict ? user.district : "",
    country: lockCountry ? user.country : options.countries[0],
    product_group: "ARV",
    stock_on_hand: "",
    monthly_consumption: "",
    next_delivery: "",
    vendor: NO_SUPPLIER,
  };
  const [form, setForm] = useState(blank);
  const [items, setItems] = useState([]);
  const [message, setMessage] = useState("");
  const [latest, setLatest] = useState(null);

  const load = () => api("/stock").then(setItems).catch((e) => setMessage(e.message));
  useEffect(() => {
    load();
  }, []);

  const set = (key) => (value) => setForm({ ...form, [key]: value });

  async function submit(e) {
    e.preventDefault();
    setMessage("");
    try {
      const body = {
        ...form,
        stock_on_hand: Number(form.stock_on_hand),
        monthly_consumption: Number(form.monthly_consumption),
        next_delivery: form.next_delivery || null,
        vendor: form.vendor === NO_SUPPLIER ? null : form.vendor,
      };
      const result = await api("/stock", { method: "POST", body: JSON.stringify(body) });
      setLatest(result);
      setForm({ ...blank, district: lockDistrict ? user.district : form.district, country: form.country });
      load();
    } catch (err) {
      setMessage(err.message);
    }
  }

  async function remove(id) {
    if (!window.confirm("Delete this stock record?")) return;
    try {
      await api(`/stock/${id}`, { method: "DELETE" });
      load();
    } catch (err) {
      setMessage(err.message);
    }
  }

  const counts = Object.fromEntries(Object.keys(STOCK_STATUS).map((k) => [k, items.filter((i) => i.status === k).length]));

  return (
    <div className="space-y-6">
      <div className="grid gap-6 lg:grid-cols-5">
        <div className="lg:col-span-2">
          <Card title="Update stock level">
            <p className="mb-4 text-sm text-slate-500">
              Enter what the facility has now and how much it uses in a month. PulseChain estimates when the stock runs
              out and checks it against the next delivery, adjusted for that delivery's predicted delay risk.
            </p>
            <form onSubmit={submit}>
              <Field label="Facility name">
                <input required list="stock-facilities" className={inputClass} value={form.facility} onChange={(e) => set("facility")(e.target.value)} />
              </Field>
              <Field label="District">
                <input required disabled={lockDistrict} className={inputClass + (lockDistrict ? " bg-slate-50 text-slate-500" : "")} value={form.district} onChange={(e) => set("district")(e.target.value)} />
              </Field>
              <Field label="Country">
                {lockCountry ? <input disabled className={inputClass + " bg-slate-50 text-slate-500"} value={form.country} /> : <Select value={form.country} onChange={set("country")} items={options.countries} />}
              </Field>
              <Field label="Product"><Select value={form.product_group} onChange={set("product_group")} items={options.product_groups} /></Field>
              <div className="grid grid-cols-2 gap-3">
                <Field label="Stock on hand (units)">
                  <input required type="number" min="0" step="any" className={inputClass} value={form.stock_on_hand} onChange={(e) => set("stock_on_hand")(e.target.value)} />
                </Field>
                <Field label="Average monthly use (units)">
                  <input required type="number" min="1" step="any" className={inputClass} value={form.monthly_consumption} onChange={(e) => set("monthly_consumption")(e.target.value)} />
                </Field>
              </div>
              <Field label="Next delivery due (optional)">
                <input type="date" className={inputClass} value={form.next_delivery} onChange={(e) => set("next_delivery")(e.target.value)} />
              </Field>
              <Field label="Supplier of the next delivery (optional)">
                <Select value={form.vendor} onChange={set("vendor")} items={[NO_SUPPLIER, ...options.vendors]} />
              </Field>
              <datalist id="stock-facilities">
                {[...new Set(items.map((i) => i.facility))].map((f) => <option key={f} value={f} />)}
              </datalist>
              <Button>Save and forecast</Button>
              {message && <p className="mt-3 text-sm text-red-600">{message}</p>}
            </form>
          </Card>
        </div>

        <div className="space-y-6 lg:col-span-3">
          {latest && (
            <Card title={`Forecast: ${latest.facility} (${latest.product_group})`}>
              <span className={`rounded-full px-3 py-1 text-xs font-semibold ${STOCK_STATUS[latest.status].style}`}>
                {STOCK_STATUS[latest.status].label}
              </span>
              <p className="mt-3 text-sm text-slate-700">{latest.message}</p>
              <dl className="mt-4 grid grid-cols-2 gap-3 text-sm sm:grid-cols-4">
                <div><dt className="text-slate-500">Days of stock</dt><dd className="font-semibold">{latest.days_of_stock ?? "-"}</dd></div>
                <div><dt className="text-slate-500">Runs out</dt><dd className="font-semibold">{fmtDate(latest.stockout_date)}</dd></div>
                <div><dt className="text-slate-500">Delivery expected</dt><dd className="font-semibold">{fmtDate(latest.expected_arrival)}</dd></div>
                <div><dt className="text-slate-500">Chance delivery is late</dt><dd className="font-semibold">{(latest.delivery_late_probability * 100).toFixed(0)}%</dd></div>
              </dl>
              <p className="mt-3 text-xs text-slate-500">Delay risk based on the {latest.risk_basis}.</p>
            </Card>
          )}
          <div className="grid grid-cols-3 gap-3">
            {Object.entries(STOCK_STATUS).map(([key, s]) => (
              <div key={key} className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <p className="text-xs text-slate-500">{s.label}</p>
                <p className="mt-1 text-2xl font-semibold text-slate-900">{counts[key]}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      <Card title={`Stock forecast by facility (${items.length})`}>
        <p className="mb-3 text-xs text-slate-500">
          Most urgent first. Expected delivery = scheduled date plus the chance of a late delivery times the average
          delay of late shipments in the SCMS history. The forecast assumes steady use; it is a planning aid, not a
          guarantee.
        </p>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                <th className="py-2 pr-3">Facility</th>
                <th className="py-2 pr-3">Product</th>
                <th className="py-2 pr-3">Days left</th>
                <th className="py-2 pr-3">Runs out</th>
                <th className="py-2 pr-3">Delivery due</th>
                <th className="py-2 pr-3">Expected (risk-adjusted)</th>
                <th className="py-2 pr-3">Late risk</th>
                <th className="py-2 pr-3">Status</th>
                <th className="py-2"></th>
              </tr>
            </thead>
            <tbody>
              {items.map((i) => (
                <tr key={i.id} className="border-b border-slate-100 align-top">
                  <td className="py-2 pr-3">
                    <p className="font-medium text-slate-800">{i.facility}</p>
                    <p className="text-xs text-slate-500">{i.district}, {i.country}{i.is_demo ? " · demo" : ""}</p>
                  </td>
                  <td className="py-2 pr-3">{i.product_group}</td>
                  <td className="py-2 pr-3">{i.days_of_stock ?? "-"}</td>
                  <td className="py-2 pr-3 whitespace-nowrap">{fmtDate(i.stockout_date)}</td>
                  <td className="py-2 pr-3 whitespace-nowrap">{fmtDate(i.next_delivery)}</td>
                  <td className="py-2 pr-3 whitespace-nowrap">{fmtDate(i.expected_arrival)}</td>
                  <td className="py-2 pr-3">{(i.delivery_late_probability * 100).toFixed(0)}%</td>
                  <td className="py-2 pr-3">
                    <span title={i.message} className={`whitespace-nowrap rounded-full px-2.5 py-0.5 text-xs font-medium ${STOCK_STATUS[i.status].style}`}>
                      {STOCK_STATUS[i.status].label}
                    </span>
                  </td>
                  <td className="py-2 text-right">
                    <button onClick={() => remove(i.id)} className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs text-slate-600 hover:bg-slate-50">
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
              {items.length === 0 && (
                <tr>
                  <td colSpan="9" className="py-4 text-slate-500">No stock levels yet. Add one with the form, or an administrator can use "Load demo data" on the Dashboard.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}
