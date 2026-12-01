import './Footer.css';

export default function Footer() {
  return (
    <footer className="site-footer">
      <div className="footer-inner">

        <nav className="footer-links" aria-label="Footer Navigation">
          <div className="footer-column">
            <h4>Navigation</h4>
            <a href="/">Home</a>
          </div>

          <div className="footer-column">
            <h4>Community</h4>
            <a
              href="https://osu.ppy.sh"
              target="_blank"
              rel="noopener noreferrer"
            >
              osu! Official
            </a>
            <a
              href="https://discord.gg/rskvV32ZmX"
              target="_blank"
              rel="noopener noreferrer"
            >
              osu!Arena Discord
            </a>
          </div>
        </nav>
      </div>

      <div className="footer-bottom">
        <span>© 2025-{new Date().getFullYear()} osu!Arena.</span>
      </div>
    </footer>
  );
}
