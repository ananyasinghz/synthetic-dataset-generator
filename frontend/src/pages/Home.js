import { Link } from "react-router-dom";

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50">
      {/* Hero */}
      <section className="mx-auto max-w-5xl px-6 py-20 text-center">
        <h1 className="mb-6 text-5xl font-extrabold leading-tight text-gray-900">
          Generate <span className="text-indigo-600">Synthetic Datasets</span>{" "}
          with Ease
        </h1>
        <p className="mb-10 text-lg text-gray-600">
          Create high-quality synthetic datasets for ML models, testing, and
          research. No privacy issues. No manual effort.
        </p>
        <Link
          to="/datasets"
          className="rounded-xl bg-indigo-600 px-6 py-3 text-lg font-medium text-white shadow-lg hover:bg-indigo-700 transition"
        >
          Get Started
        </Link>
      </section>

      {/* Features */}
      <section className="mx-auto grid max-w-6xl gap-8 px-6 py-16 sm:grid-cols-2 lg:grid-cols-3">
        {[
          {
            title: "Customizable",
            desc: "Define fields, formats, and constraints tailored to your use case.",
          },
          {
            title: "Scalable",
            desc: "Generate datasets with thousands of rows in seconds.",
          },
          {
            title: "Privacy-Safe",
            desc: "Avoid compliance risks by using synthetic instead of real data.",
          },
        ].map((f, i) => (
          <div
            key={i}
            className="rounded-2xl border bg-white p-6 shadow-sm hover:shadow-md transition"
          >
            <h3 className="mb-2 text-xl font-semibold text-gray-900">
              {f.title}
            </h3>
            <p className="text-gray-600">{f.desc}</p>
          </div>
        ))}
      </section>
    </div>
  );
}
