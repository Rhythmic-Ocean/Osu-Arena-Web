export interface UserProfile {
  osu_username: string;
  pp: number;
  league: string;
  avatar_url: string
  osu_id?: number;
  discord_id: string;
  msg: string;
}

export interface MiniProfile {
  osu_username: string;
  discord_id: string;
}
