import logo from './header_assets/race_to_4_digit_icon.jpg';
import discord from './header_assets/discord.png';
import youtube from './header_assets/youtube.jpg';
import osu from './header_assets/osu.png';
import guest from './header_assets/guest.png';
import './Header.css';
import type { UserProfile } from '../../types/user';
import { Link } from 'react-router-dom';

interface HeaderProps {
  user: UserProfile | null;
}

export default function Header({ user }: HeaderProps) {
  const avatarSrc = user?.avatar_url || guest;
  return (
    <header className="header">
      <Link to="/" className="header-brand">
        <img src={logo} alt="osu!Arena Logo" className="logo" />
        <div className="header-titles">
          <h1>osu!Arena</h1>
          <h3>Season 6!!</h3>
        </div>
      </Link>

      <nav className="header-tabs">
        <Link to="/how-to-join" className="tab-link">
          How to Join
        </Link>
        <Link to="/leaderboards" className="tab-link">
          Leaderboards
        </Link>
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
            <img src={discord} alt="Join Discord" className="social-icon" />
          </a>
          <a href="https://www.youtube.com/@osuArena" className="social-link">
            <img src={youtube} alt="Watch on YouTube" className="social-icon" />
          </a>
          <a href="https://osu.ppy.sh/" className="social-link">
            <img src={osu} alt="Visit osu!" className="social-icon" />
          </a>
        </div>

        <div className="header-profile">
          <Link to="/profile/me" className="social-link">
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
