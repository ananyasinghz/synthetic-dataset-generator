export default function About() {
  return (
    <div className="mx-auto max-w-5xl px-6 py-16">
      <h1 className="mb-6 text-4xl font-bold text-gray-900">
        About SyntheticGen
      </h1>
      <p className="mb-6 text-lg text-gray-700">
        SyntheticGen is a dataset generation platform built to help developers,
        researchers, and data scientists create reliable, privacy-preserving
        synthetic data.
      </p>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-xl border bg-white p-6 shadow-sm">
          <h3 className="mb-2 text-xl font-semibold text-gray-900">
            Our Mission
          </h3>
          <p className="text-gray-600">
            To empower innovation by making realistic and safe datasets
            available for all.
          </p>
        </div>
        <div className="rounded-xl border bg-white p-6 shadow-sm">
          <h3 className="mb-2 text-xl font-semibold text-gray-900">
            Future Vision
          </h3>
          <p className="text-gray-600">
            Expanding into healthcare, IoT, and finance with advanced controls
            for realism.
          </p>
        </div>
      </div>
    </div>
  );
}
