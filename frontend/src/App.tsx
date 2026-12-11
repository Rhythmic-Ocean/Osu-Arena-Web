import { useEffect, useState } from 'react';
import './App.css'
import { Routes, Route } from 'react-router-dom';
import Header from './components/Header/Header';
import Footer from './components/Footer/Footer';
import Home from './pages/Home/Home';
import type { UserProfile } from './types/user';
import DashBoard from './pages/DashBoard/DashBoard'; // Adjust path as needed
import LeaderBoard from './pages/Leaderboard/LeaderBoard'; // Adjust path as needed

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
    <div className="app">
      <Header user={user} />
      <div className="app-content">
        <Routes>
          <Route path="/" element={<Home onAuthSuccess={setUser} />} />
          <Route path="/profile/:osu_username/:discord_id" element={<DashBoard />} />
          <Route path="/leaderboards/:league" element={<LeaderBoard />} />
        </Routes>
      </div>
      <div className="app-footer">
        <Footer />
      </div>
    </div>
  );
}
