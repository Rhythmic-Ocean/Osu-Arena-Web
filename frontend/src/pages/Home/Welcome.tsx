import { useEffect, useState } from 'react';
import './Welcome.css';
import Table from '../../components/Table/Table';

interface Video {
  id: string;
  title: string;
  url: string;
  thumbnail: string;
  published: string;
}

const apiBase = import.meta.env.VITE_API_BASE_URL;

export default function Welcome() {
  const [videos, setVideos] = useState<Video[]>([]);

  useEffect(() => {
    fetch(`${apiBase}/api/videos`)
      .then((res) => res.json())
      .then((data) => setVideos(data.videos || []))
      .catch((err) => console.error('Failed to load videos:', err));
  }, []);

  return (
    <main className="welcome-main">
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
