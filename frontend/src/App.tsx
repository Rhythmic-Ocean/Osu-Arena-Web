import { useEffect, useState } from 'react';
import { Routes, Route } from 'react-router-dom';
import Header from './components/Header/Header';
import Footer from './components/Footer/Footer';
import Home from './pages/Home/Home';
import type { UserProfile } from './types/user';

const apiBase = import.meta.env.VITE_API_BASE_URL;

export default function App() {
  const [user, setUser] = useState<UserProfile | null>(null);

  // On initial page load, check if the user already has an active Quart session
  useEffect(() => {
    fetch(`${apiBase}/api/auth/me`, { credentials: 'include' })
      .then((res) => res.json())
      .then((data) => {
        if (data.authenticated) {
          setUser(data.user);
        }
      })
      .catch((err) => console.error('Session check failed:', err));
  }, []);

  return (
    <div className="app-shell">
      <Header user={user} />
      <div className="app-content">
        <Routes>
          <Route path="/" element={<Home onAuthSuccess={setUser} />} />
        </Routes>
      </div>
      <Footer />
    </div>
  );
}
