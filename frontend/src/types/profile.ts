export interface RivalChallenge {
  challenge_status: string;
  challenged: string;
  challenged_stats: number;
  challenger_discord_id: string;
  challenger_osu_id: string;
  challenger: string;
  challenger_stats: number;
  challenged_discord_id: string;
  challenged_osu_id: string;
  for_pp: number;
  league: string;
  winner: string | null;
}

export interface FullProfileData {
  // Identity & Discord
  osu_username: string;
  osu_id: string;
  discord_username: string;
  avatar_url: string; // Discord
  user_avatar_url: string; // osu!
  roles: string[];
  joined_date: string;

  // osu! Global Stats
  global_rank: number;
  c_code: string;
  c_rank: number;
  total_pp: number;

  // osu!Arena League Stats
  league: string;
  league_rank: number;
  future_league: string;
  initial_pp: number;
  current_pp: number;
  pp_change: number;
  ii: number;

  // Arena Points
  points: number;
  seasonal_points: number;
  points_rank: number;
  universal_points_rank: number;

  // Top Play
  title: string;
  top_play_id: number;
  map_url: string;
  cover_url: string;
  mods: string[];
  rank: string;
  score: number;
  accuracy: number;
  combo: number;
  misses: number;
  pp: number; // Top play PP
  points_earned_from_top_play: number;
  date: string;

  // Rivals
  wins: number;
  loss: number;
  rows: RivalChallenge[];
}
