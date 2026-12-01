import { useEffect, useState, useRef } from 'react';
import './Home.css';
import { useSearchParams } from 'react-router-dom';
import Table from '../../components/Table/Table';
import type { UserProfile } from '../../types/user';

interface Video {
  id: string;
  title: string;
  url: string;
  thumbnail: string;
  published: string;
}

interface HomeProps {
  onAuthSuccess: (user: UserProfile) => void;
}

const apiBase = import.meta.env.VITE_API_BASE_URL;

export default function Home({ onAuthSuccess }: HomeProps) {
  const [searchParams, setSearchParams] = useSearchParams();
  const [notification, setNotification] = useState<{ type: 'success' | 'error' | 'info'; text: string } | null>(null);
  const [videos, setVideos] = useState<Video[]>([]);

  const authAttempt = useRef(false);

  useEffect(() => {
    const code = searchParams.get('code');
    const state = searchParams.get('state');

    if (!code || !state || authAttempt.current) return;

    authAttempt.current = true;

    setSearchParams({}, { replace: true });

    setNotification(({ type: 'info', text: 'Authenticating....' }));

    fetch(`${apiBase}/api/auth/callback`, {
      method: 'POST',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code, state }),
    })
      .then(async (res) => {
        const data = await res.json();

        // Throwing here routes any 400/409/410/500 backend errors directly to the catch block
        if (!res.ok) throw new Error(data.message || 'OAuth login failed');

        if (data.user) {
          onAuthSuccess(data.user);
          setNotification({
            type: 'success',
            // Use the specific success message from Quart, or a fallback
            text: data.user.msg || 'Authentication successful!'
          });
        }
      })
      .catch((err: unknown) => {
        setNotification({
          type: 'error',
          text: err instanceof Error ? err.message : 'OAuth login failed'
        });
      });
  }, [searchParams, setSearchParams, onAuthSuccess]);

  useEffect(() => {
    fetch(`${apiBase}/api/videos`)
      .then((res) => res.json())
      .then((data) => setVideos(data.videos || []))
      .catch((err) => console.error('Failed to load videos:', err));
  }, []);

  return (
    <main className="welcome-main">
      {notification && (
        <div className={`auth-alert ${notification.type}`}>
          {notification.text}
        </div>
      )}

      <section className="videos-section">
        <h2>Latest Highlights</h2>
        <div className="videos-grid">
          {videos.map((vid) => (
            <a
              key={vid.id}
              href={vid.url}
              target="_blank"
              rel="noopener noreferrer"
              className="video-card"
            >
              <img src={vid.thumbnail} alt={vid.title} className="video-thumb" />
              <div className="video-info">
                <p className="video-title">{vid.title}</p>
                <span className="video-date">
                  {new Date(vid.published).toLocaleDateString()}
                </span>
              </div>
            </a>
          ))}
        </div>
      </section>

      <section className="leaderboards-section">
        <h2>Leaderboards</h2>
        <div className="tables-grid">
          <Table table_name="t_points" />
          <Table table_name="points" />
        </div>
        <h2>Ongoing Challenges</h2>
        <div className="tables-grid">
          <Table table_name="rivals" />
        </div>
      </section>
    </main>
  );
}
