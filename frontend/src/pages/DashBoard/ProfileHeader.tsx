import { Link } from 'react-router-dom';
import type { FullProfileData } from '../../types/profile';
import type { MiniProfile } from '../../types/user';

interface ProfileHeaderProps {
  profile: FullProfileData;
  user: MiniProfile;
}

export default function ProfileHeader({ profile, user }: ProfileHeaderProps) {
  const filteredRoles = profile.roles.filter(
    (r) => r.toLowerCase() !== profile.league.toLowerCase()
  );
  const visibleRoles = filteredRoles.slice(0, 3);
  const hiddenRoles = filteredRoles.slice(3);
  return (

    <div className="profile-identity">
      {/* Left: osu! Profile */}
      <a
        href={`https://osu.ppy.sh/users/${profile.osu_id}`}
        target="_blank"
        rel="noreferrer"
        className="profile-node side-node"
      >
        <div className="osu-profile">
          <div className="osu-pic">
            <img src={profile.user_avatar_url} alt="osu! Avatar" className="osu-avatar" />
            <img className="osu-logo" src="/osu.png" alt="Osu logo" />
          </div>
          <div className="osu-global-stats">
            <span className="osu-stat-badge">Global: #{profile.global_rank.toLocaleString()}</span>
            <span className="osu-stat-badge">{profile.c_code}: #{profile.c_rank.toLocaleString()}</span>
            <span className="osu-stat-badge">{profile.total_pp.toLocaleString()} pp</span>
          </div>
          <h2>{profile.osu_username}</h2>
        </div>
      </a>

      {/* Dotted Connector: osu! -> Arena */}
      <div className="profile-connector connector-osu" />

      {/* Center: osu!Arena Profile */}
      <Link to="" className="profile-node center-node">
        <div className="arena-profile">
          <div className="arena-pic">
            <img src={profile.avatar_url} alt="Arena Avatar" className="arena-avatar" />
            <img
              className="arena-logo"
              src={`/badges/${profile.league.toLocaleLowerCase()}.png`}
              alt={`${profile.league} League`}
            />
          </div>
          <div className="arena-stats">
            <span data-tooltip="Universal Rank" className="stat-badge">
              UR: #{profile.universal_points_rank.toLocaleString()}
            </span>
            <span data-tooltip="Seasonal Rank" className="stat-badge">
              SR: #{profile.points_rank.toLocaleString()}
            </span>
            <span data-tooltip="League Rank" className="stat-badge">
              LR: #{profile.league_rank.toLocaleString()}
            </span>
            <span data-tooltip="PP gained this season" className="stat-badge">
              +{profile.pp_change.toLocaleString()} pp
            </span>
          </div>
          <h2>{profile.osu_username}</h2>
        </div>
      </Link>

      {/* Dotted Connector: Arena <- Discord */}
      <div className="profile-connector connector-discord" />

      {/* Right: Discord Profile */}
      <a
        href={`https://discord.dog/${user.discord_id}`}
        target="_blank"
        rel="noreferrer"
        className="profile-node side-node"
      >
        <div className="discord-profile">
          <div className="discord-pic">
            <img src={profile.avatar_url} alt="Discord Avatar" className="discord-avatar" />
            <img className="discord-logo" src="/discord.png" alt="Discord logo" />
          </div>
          <div className="roles-container">
            {visibleRoles.map((role) => (
              <span key={role} className="discord-role">
                {role}
              </span>
            ))}
            {hiddenRoles.length > 0 && (
              <span
                className="discord-role role-more"
                data-tooltip={hiddenRoles.join(', ')}
              >
                +{hiddenRoles.length}
              </span>
            )}
          </div>
          <h2>{profile.discord_username}</h2>
        </div>
      </a>
    </div>
  );
}
