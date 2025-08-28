import { Link } from "react-router-dom";

export default function Navbar() {
  return (
    <header className="sticky top-0 z-50 border-b bg-white/80 backdrop-blur-md">
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-6 py-3">
        {/* Logo */}
        <Link to="/" className="text-xl font-bold text-indigo-600">
          SyntheticGen
        </Link>

        {/* Nav Links */}
        <div className="flex gap-6 text-gray-700">
          <Link to="/" className="hover:text-indigo-600">
            Home
          </Link>
          <Link to="/datasets" className="hover:text-indigo-600">
            Datasets
          </Link>
          <Link to="/about" className="hover:text-indigo-600">
            About
          </Link>
        </div>
      </nav>
    </header>
  );
}
