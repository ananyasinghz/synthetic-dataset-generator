import { useState } from "react";

export default function Datasets() {
  const [search, setSearch] = useState("");

  const datasets = [
    {
      name: "Customer Profiles",
      desc: "Synthetic customer demographics & purchase patterns.",
    },
    {
      name: "IoT Sensor Data",
      desc: "Generate temperature, humidity, and sensor anomalies.",
    },
    {
      name: "Financial Transactions",
      desc: "Simulated transaction logs with fraud scenarios.",
    },
  ];

  const filtered = datasets.filter((d) =>
    d.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="mx-auto max-w-6xl px-6 py-16">
      <h1 className="mb-6 text-4xl font-bold text-gray-900">Datasets</h1>

      {/* Search */}
      <input
        type="text"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        placeholder="Search datasets..."
        className="mb-8 w-full rounded-xl border px-4 py-3 shadow-sm focus:border-indigo-500 focus:ring focus:ring-indigo-200"
      />

      {/* Dataset Cards */}
      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {filtered.map((d, i) => (
          <div
            key={i}
            className="rounded-2xl border bg-white p-6 shadow-sm hover:shadow-md transition"
          >
            <h3 className="mb-2 text-xl font-semibold text-gray-900">
              {d.name}
            </h3>
            <p className="text-gray-600">{d.desc}</p>
            <button className="mt-4 rounded-lg bg-indigo-600 px-4 py-2 text-white hover:bg-indigo-700 transition">
              Generate
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
