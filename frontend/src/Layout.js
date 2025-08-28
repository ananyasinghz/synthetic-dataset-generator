import { Outlet } from "react-router-dom";
import Navbar from "./components/Navbar";

export default function Layout() {
  return (
    <div className="flex min-h-screen flex-col bg-gray-50">
      <Navbar />
      <main className="flex-1">
        <Outlet />
      </main>
      <footer className="border-t bg-white py-6 text-center text-sm text-gray-600">
        © {new Date().getFullYear()} SyntheticGen. All rights reserved.
      </footer>
    </div>
  );
}
