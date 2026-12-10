import { Link } from 'react-router-dom';
import type { RivalChallenge } from '../../types/profile'

const apiProfile = import.meta.env.VITE_OSU_PIC_API;

interface RivalsHistoryProps {
  rows: RivalChallenge[];
}

export default function RivalsHistory({ rows }: RivalsHistoryProps) {
  return (
    <div className="rivals-card card">
      <div className="rivals-header">
        <h3 className="card-title">Rivals History</h3>
        )
      </div>

      {rows.length === 0 ? (
        <p className="rivals-empty">No rival challenges yet.</p>
      ) : (
        <div className="rivals-table-wrapper">
          <table className="rivals-table">
            <thead>
              <tr>
                <th className="table-header">Status</th>
                <th className="table-header">Rivals</th>
                <th className="table-header">Goal</th>
                <th className="table-header">Winner</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r, idx) => {

                const winnerDiscordId =
                  r.winner?.toLowerCase() === r.challenger.toLowerCase()
                    ? r.challenger_discord_id
                    : r.winner?.toLowerCase() === r.challenged.toLowerCase()
                      ? r.challenged_discord_id
                      : null;
                const winnerOsuId =
                  r.winner?.toLowerCase() === r.challenger.toLowerCase()
                    ? r.challenger_osu_id
                    : r.winner?.toLowerCase() === r.challenged.toLowerCase()
                      ? r.challenged_osu_id
                      : null;
                return (
                  <tr key={`${r.challenger}-${r.challenged}-${idx}`}>
                    <td>
                      {r.challenge_status}
                    </td>
                    <td>
                      <div className="matchup-cell">
                        <img
                          src={`/badges/${r.league.toLowerCase()}.png`}
                          alt={r.league}
                          title={r.league}
                          className="rival-league-badge"
                        />
                        <Link to={`/profile/${encodeURIComponent(r.challenger)}/${r.challenger_discord_id}`} className="rival-profile">
                          <div className="rival-player">
                            <img
                              src={`${apiProfile}${r.challenger_osu_id}`}
                              alt={r.challenger}
                              className="rival-avatar"
                            />
                            {r.challenger}
                            ({r.challenger_stats ?? '-'}pp)
                          </div>
                        </Link>

                        <span>vs</span>

                        <Link to={`/profile/${encodeURIComponent(r.challenged)}/${r.challenged_discord_id}`} className='rival-profile'>
                          <div className="rival-player">
                            <img
                              src={`${apiProfile}${r.challenged_osu_id}`}
                              alt={r.challenged}
                              className="rival-avatar"
                            />
                            {r.challenged}
                            <span className="rival-pp">
                              ({r.challenged_stats ?? '-'}pp)
                            </span>
                          </div>
                        </Link>

                      </div>
                    </td>

                    <td className="goal-cell">{r.for_pp} pp</td>
                    <td className="winner-cell">
                      {r.winner && winnerDiscordId ? (
                        <Link
                          to={`/profile/${encodeURIComponent(r.winner)}/${winnerDiscordId}`}
                          className="rival-profile"
                        >
                          <div className="rival-player">
                            <img
                              src={`${apiProfile}${winnerOsuId}`}
                              alt={r.challenger}
                              className="rival-avatar"
                            />
                            <strong> {r.winner}</strong>
                          </div>
                        </Link>

                      ) : r.winner ? (
                        <div>
                          <img
                            src={`${apiProfile}${winnerOsuId}`}
                            alt={r.challenger}
                            className="rival-avatar"
                          />
                          <strong>{r.winner}</strong>
                        </div>
                      ) : (
                        <span className="no-winner">
                          <strong>—</strong>
                        </span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
