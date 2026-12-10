export interface LeagueRow {
  rank: number;
  osu_username: string;
  osu_id: number;
  initial_pp: number;
  current_pp: number;
  discord_id: string;
  pp_change: number;
  percentage_change: number;
  ii: number;
}

export interface PointsRow {
  rank: number;
  osu_username: string;
  osu_id: number;
  league: string;
  current_pp: number;
  discord_id: string;
  points?: number;
  seasonal_points?: number;
}

export interface RivalsRow {
  league: string,
  challenger: string;
  challenger_osu_id: number;
  challenger_discord_id: string;
  challenged: string;
  challenged_osu_id: number;
  challenged_discord_id: string;
  challenger_stats: string;
  challenged_stats: string;
  challenge_status?: string;
  winner?: string;
  for_pp: number;
}

export type TableRow = LeagueRow | PointsRow | RivalsRow;

export interface TableApiResponse {
  title: string;
  rows: TableRow[];
}
