import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import type { MiniProfile } from '../../types/user';
import type { FullProfileData } from '../../types/profile';
import ProfileHeader from './ProfileHeader';
import StatsGrid from './StatsGrid';
import RivalsHistory from './RivalsHistory';
import ProfileNotFound from './ProfileNotFound';
import './DashBoard.css';

const apiBase = import.meta.env.VITE_API_BASE_URL;

export default function DashBoard() {
  const { osu_username, discord_id } = useParams<{
    osu_username: string;
    discord_id: string;
  }>();

  const [retryCount, setRetryCount] = useState(0);
  const [profile, setProfile] = useState<FullProfileData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!osu_username || !discord_id) return;

    let isCancelled = false;
    setLoading(true);
    setError(null);

    fetch(`${apiBase}/api/profile/${encodeURIComponent(osu_username)}/${discord_id}`)
      .then((res) => {
        if (!res.ok) throw new Error('Failed to fetch profile data');
        return res.json();
      })
      .then((data) => {
        if (!isCancelled) {
          setProfile(data);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (!isCancelled) {
          console.error(err);
          setError('Failed to load profile.');
          setLoading(false);
        }
      });

    return () => {
      isCancelled = true;
    };
  }, [osu_username, discord_id, retryCount]);

  if (loading) {
    return (
      <div className="dashboard-container">
        <div className="profile-identity skeleton-identity">
          <div className="profile-node side-node">
            <div className="skeleton-col">
              <div className="skeleton skeleton-avatar-side" />
              <div className="skeleton skeleton-line-sm" />
              <div className="skeleton skeleton-line-lg" />
            </div>
          </div>

          <div className="profile-connector connector-osu skeleton-connector" />

          <div className="profile-node center-node">
            <div className="skeleton-col">
              <div className="skeleton skeleton-avatar-center" />
              <div className="skeleton skeleton-line-sm" />
              <div className="skeleton skeleton-line-lg" />
            </div>
          </div>

          <div className="profile-connector connector-discord skeleton-connector" />

          <div className="profile-node side-node">
            <div className="skeleton-col">
              <div className="skeleton skeleton-avatar-side" />
              <div className="skeleton skeleton-line-sm" />
              <div className="skeleton skeleton-line-lg" />
            </div>
          </div>
        </div>
        <p className="loading-caption">Fetching profile...</p>
      </div>
    );
  }
  if (error) {
    return (
      <ProfileNotFound
        username={osu_username}
        onRetry={() => setRetryCount((c) => c + 1)}
      />
    );
  }
  if (!profile || !osu_username || !discord_id) return null;

  const user: MiniProfile = { osu_username, discord_id };

  return (
    <div className="dashboard-container">
      <ProfileHeader profile={profile} user={user} />
      <StatsGrid profile={profile} />
      <RivalsHistory rows={profile.rows} />
    </div>
  );
}
