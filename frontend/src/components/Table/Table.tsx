import { useEffect, useState } from 'react';
import './Table.css'
import type { LeagueRow, PointsRow, RivalsRow, TableApiResponse } from '../../types/table_types';
import { Link } from 'react-router-dom';

const apiBase = import.meta.env.VITE_API_BASE_URL;
const apiProfile = import.meta.env.VITE_OSU_PIC_API

interface TableProps {
  table_name: string;
}

export default function Table({ table_name }: TableProps) {
  const [data, setData] = useState<TableApiResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    //flag to prevent race condition
    let cancelled = false;
    setLoading(true);
    setError(null);

    fetch(`${apiBase}/api/tables/${encodeURIComponent(table_name)}`)
      .then((res) => {
        return res.json();
      })
      .then((json) => {
        if (!cancelled) {
          setData(json);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : 'Failed to load table');
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [table_name]);

  if (loading) return <div className="table-card">Loading {table_name}...</div>;
  if (error) return <div className="table-card error">Error: {error}</div>;
  if (!data || data.rows.length === 0) {
    return <div className="table-card">No rows for {table_name}.</div>;
  }

  const first = data.rows[0];
  const isRivals = 'challenger' in first;
  const isLeague = !isRivals && 'pp_change' in first;

  return (
    <div>
      {isLeague ? (
        <section className="table-card">
          <div className="title-container">
            <img
              src={`/badges/${data.title.toLowerCase()}.png`}
              alt={data.title}
              style={{ width: '100px', height: '100px', objectFit: 'contain' }}
            />
            <div className={`league-title league-${data.title.toLowerCase()}`}>
              <h3>
                {data.title}
              </h3>
            </div>
          </div>
          <div className="table-scroll">
            <LeagueRows rows={data.rows as LeagueRow[]} />
          </div>
        </section>
      ) :
        <section className="table-card">
          <h3>{data.title}</h3>
          <div className="table-scroll">
            {isRivals ? (
              <RivalsRows rows={data.rows as RivalsRow[]} />
            ) : (
              <PointsRows rows={data.rows as PointsRow[]} />
            )}
          </div>
        </section>
      }
    </div>


  );
}
function LeagueRows({ rows }: { rows: LeagueRow[] }) {
  return (
    <table>
      <thead>
        <tr>
          <th>#</th>
          <th>Player</th>
          <th>Initial PP</th>
          <th>Current PP</th>
          <th>Change</th>
          <th>% Change</th>
          <th>II</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((r) => (
          <tr key={`${r.rank}-${r.osu_username}`}>
            <td>{r.rank}</td>

            <td style={{ color: 'black', fontWeight: 'normal', padding: '8px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', whiteSpace: 'nowrap' }}>

                <Link
                  to={`/profile/${encodeURIComponent(r.osu_username)}/${r.discord_id}`}
                  className="profile-cell"
                >
                  <div className="player-cell">
                    <img
                      src={`${apiProfile}${r.osu_id}`}
                      alt={`${r.osu_username} profile`}
                      style={{ width: '24px', height: '24px', objectFit: 'cover', borderRadius: '4px' }}
                    />

                    {/* 3. Username */}
                    <span><strong>{r.osu_username}</strong></span>
                  </div>
                </Link>

              </div>
            </td>
            <td>{r.initial_pp}</td>
            <td>{r.current_pp}</td>
            <td>{r.pp_change >= 0 ? `+${r.pp_change}` : r.pp_change}</td>
            <td>{r.percentage_change}%</td>
            <td>{r.ii}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

function PointsRows({ rows }: { rows: PointsRow[] }) {
  const getPoints = (row: PointsRow) =>
    row.points ?? row.seasonal_points ?? 0;

  return (
    <table>
      <thead>
        <tr>
          <th>#</th>
          <th>Player</th>
          <th>PP</th>
          <th>Points</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((r) => (
          <tr key={`${r.rank}-${r.osu_username}`}>
            <td>{r.rank}</td>
            <td style={{ color: 'black', fontWeight: 'normal', padding: '8px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', whiteSpace: 'nowrap' }}>

                <Link
                  to={`/leaderboards/${r.league.toLocaleLowerCase()}`}
                  className="profile-cell"
                >
                  <img
                    src={`/badges/${r.league.toLowerCase()}.png`}
                    alt={r.league}
                    style={{ width: '24px', height: '24px', objectFit: 'contain' }}
                    className='player-cell'
                  />
                </Link>

                <Link
                  to={`/profile/${encodeURIComponent(r.osu_username)}/${r.discord_id}`}
                  className="profile-cell"
                >
                  <div className="player-cell">
                    <img
                      src={`${apiProfile}${r.osu_id}`}
                      alt={`${r.osu_username} profile`}
                      style={{ width: '24px', height: '24px', objectFit: 'cover', borderRadius: '4px' }}
                    />

                    {/* 3. Username */}
                    <span><strong>{r.osu_username}</strong></span>
                  </div>
                </Link>

              </div>
            </td>
            <td>{r.current_pp}</td>
            <td>{getPoints(r)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

function RivalsRows({ rows }: { rows: RivalsRow[] }) {

  return (
    <table>
      <thead>
        <tr>
          <th>Rivals</th>
          <th>Goal</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((r, idx) => (
          <tr key={`${r.challenger}-${r.challenged}-${idx}`}>
            <td style={{ color: 'black', fontWeight: 'normal', padding: '8px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', whiteSpace: 'nowrap' }}>

                {/* League Badge */}

                <Link
                  to={`/leaderboards/${r.league.toLocaleLowerCase()}`}
                  className="profile-cell"
                >
                  <img
                    src={`/badges/${r.league.toLowerCase()}.png`}
                    alt={r.league}
                    style={{ width: '24px', height: '24px', objectFit: 'contain' }}
                    className='player-cell'
                  />
                </Link>
                <Link
                  to={`/profile/${encodeURIComponent(r.challenger)}/${r.challenger_discord_id}`}
                  className="profile-cell"
                >
                  <div className="player-cell">
                    {/* Challenger Avatar & Name */}
                    <img
                      src={`${apiProfile}${r.challenger_osu_id}`}
                      alt={r.challenger}
                      style={{ width: '24px', height: '24px', objectFit: 'cover', borderRadius: '4px', verticalAlign: 'middle', marginRight: '4px' }}
                    />
                    <strong>{r.challenger}</strong> ({r.challenger_stats ?? '-'}pp)
                  </div>
                </Link>

                {' vs '}

                {/* Challenged Avatar & Name */}
                <Link
                  to={`/profile/${encodeURIComponent(r.challenged)}/${r.challenged_discord_id}`}
                  className="profile-cell"
                >
                  <div className="player-cell">
                    <img
                      src={`${apiProfile}${r.challenged_osu_id}`}
                      alt={r.challenged}
                      style={{ width: '24px', height: '24px', objectFit: 'cover', borderRadius: '4px', verticalAlign: 'middle', marginLeft: '4px', marginRight: '4px' }}
                    />
                    <strong>{r.challenged}</strong> ({r.challenged_stats ?? '-'}pp)
                  </div>
                </Link>

              </div>
            </td>
            <td>{r.for_pp}pp</td>
          </tr>
        ))}
      </tbody>
    </table >

  );
}
