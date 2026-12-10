import type { FullProfileData } from '../../types/profile';

export default function StatsGrid({ profile }: { profile: FullProfileData }) {
  const joinedFormatted = new Date(profile.joined_date).toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });

  return (
    <div className="stats-grid">
      <div className="arena-stats-card card">
        <div className="stat-row">
          <span className="stat-label">Points</span>
          <div className="stat-values">
            <strong>{profile.points.toLocaleString()}</strong> <span className="stat-sub">Universal</span>
            <span className="stat-divider">•</span>
            <strong>{profile.seasonal_points.toLocaleString()}</strong> <span className="stat-sub">Seasonal</span>
          </div>
        </div>

        <div className="stat-row">
          <span className="stat-label">PP Progression</span>
          <strong className={profile.pp_change >= 0 ? 'positive' : 'negative'}>
            {profile.initial_pp.toLocaleString()} → {profile.current_pp.toLocaleString()} (
            {profile.pp_change > 0 ? '+' : ''}
            {profile.pp_change.toLocaleString()})
          </strong>
        </div>

        <div className="stat-row">
          <span className="stat-label">League Next Season</span>
          <div className="league-transition">
            <img
              className="league-mini-badge"
              src={`/badges/${profile.league.toLowerCase()}.png`}
              alt={`${profile.league} League`}
              title={profile.league}
            />
            <span className="league-arrow">→</span>
            <img
              className="league-mini-badge"
              src={`/badges/${profile.future_league.toLowerCase()}.png`}
              alt={`${profile.future_league} League`}
              title={profile.future_league}
            />
          </div>
        </div>

        <div className="stat-row">
          <span className="stat-label">II</span>{profile.ii}
        </div>


        <div className="stat-row">
          <span className="stat-label">Joined</span>
          {joinedFormatted}
        </div>

        <div className="stat-row">
          <span className="stat-label">Rivals:</span> {profile.wins}W | {profile.loss}L
        </div>
      </div>

      {/* Right: Top Play Card */}
      <a
        href={`https://osu.ppy.sh/scores/${profile.top_play_id}`}
        target="_blank"
        rel="noreferrer"
        className="top-play-card card"
        style={{ backgroundImage: `url(${profile.cover_url})` }}
      >
        <div className="top-play-overlay">
          <div className="top-play-header">
            <span className="top-play-tag">Best Play</span>
            <span className="play-date">{new Date(profile.date).toLocaleDateString()}</span>
          </div>

          <a href={profile.map_url} className="song-title">{profile.title}</a>
          <div className="play-metrics">
            {profile.mods.length > 0 && (
              <span className="mods">+{profile.mods.join('')}</span>
            )}
            <span className={`rank-letter rank-${profile.rank}`}>{profile.rank}</span>
            <span className="pp-value">{profile.pp.toFixed(0)}pp</span>
            <span className="metric-pill">{profile.accuracy.toFixed(2)}%</span>
            <span className="metric-pill">{profile.combo}x</span>
            <span className="metric-pill">{profile.misses}x Miss</span>
            <span className="metric-pill">Points: +{profile.points_earned_from_top_play}</span>
          </div>
        </div>
      </a>
    </div>
  );
}
