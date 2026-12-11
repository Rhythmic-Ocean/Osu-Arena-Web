import './Header.css';
import type { UserProfile } from '../../types/user';
import { Link } from 'react-router-dom';

interface HeaderProps {
  user: UserProfile | null;
}

export default function Header({ user }: HeaderProps) {
  const avatarSrc = user?.avatar_url || "/guest.png";
  return (
    <header className="header">
      <Link to="/" className="header-brand">
        <img src="/race_to_4_digit_icon.jpg" alt="osu!Arena Logo" className="logo" />
        <div className="header-titles">
          <h1>osu!Arena</h1>
          <h3>Season 6!!</h3>
        </div>
      </Link>

      <nav className="header-tabs">
        <Link to="/how-to-join" className="tab-link">
          How to Join
        </Link>
        <div className="nav-dropdown">
          <Link to="#" className="tab-link">
            Leaderboards
          </Link>
          <div className="dropdown-menu-cover">
            <div className="dropdown-menu">
              <Link to="/leaderboards/master" className="dropdown-item">
                Master
              </Link>
              <Link to="/leaderboards/elite" className="dropdown-item">
                Elite
              </Link>
              <Link to="/leaderboards/diamond" className="dropdown-item">
                Diamond
              </Link>
              <Link to="/leaderboards/platinum" className="dropdown-item">
                Platinum
              </Link>
            </div>
            <div className="dropdown-menu">
              <Link to="/leaderboards/gold" className="dropdown-item">
                Gold
              </Link>
              <Link to="/leaderboards/silver" className="dropdown-item">
                Silver
              </Link>
              <Link to="/leaderboards/bronze" className="dropdown-item">
                Bronze
              </Link>
              <Link to="/leaderboards/novice" className="dropdown-item">
                Novice
              </Link>
            </div>
          </div>
        </div>
        <Link to="/top-plays" className="tab-link">
          Top Plays
        </Link>
        <Link to="/announcements" className="tab-link">
          Announcements
        </Link>
      </nav>

      <div className="header-right">
        <div className="header-actions">
          <a href="https://discord.gg/rskvV32ZmX" className="social-link">
            <img src="/discord.png" alt="Join Discord" className="social-icon" />
          </a>
          <a href="https://www.youtube.com/@osuArena" className="social-link">
            <img src="/youtube.jpg" alt="Watch on YouTube" className="social-icon" />
          </a>
          <a href="https://osu.ppy.sh/" className="social-link">
            <img src="/osu.png" alt="Visit osu!" className="social-icon" />
          </a>
        </div>

        <div className="header-profile">

          <Link to={user ? `/profile/${user.osu_username}/${user.discord_id}` : ``} className="social-link">
            <img src={avatarSrc} alt="Profile Pic" className="social-icon" />
            <span
              className="header-username"
              title={user?.osu_username ?? 'Guest'}
            >
              {user?.osu_username ?? 'Guest'}
            </span>
          </Link>
        </div>
      </div>
    </header>
  );
}
