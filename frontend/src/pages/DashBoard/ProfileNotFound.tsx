import { Link, useNavigate } from 'react-router-dom';

interface ProfileNotFoundProps {
  username?: string;
  message?: string;
  onRetry?: () => void;
}

export default function ProfileNotFound({
  username,
  message = "We couldn't find a player matching that profile.",
  onRetry,
}: ProfileNotFoundProps) {
  const navigate = useNavigate();

  return (
    <div className="dashboard-container">
      <div className="profile-not-found">
        <div className="pnf-badge">404</div>
        <h2 className="pnf-title">Profile Not Found</h2>
        <p className="pnf-message">
          {username ? (
            <>
              Couldn&apos;t load profile for <span className="pnf-username">{username}</span>.{' '}
              They may have left the league, changed their username, or the link is broken.
              <p className='pnf-warning'>
                If these reasons don't sound right, please report!
              </p>
            </>
          ) : (
            message
          )}
        </p>

        <div className="pnf-actions">
          <button type="button" className="pnf-btn pnf-btn-secondary" onClick={() => navigate(-1)}>
            Go Back
          </button>
          {onRetry && (
            <button type="button" className="pnf-btn pnf-btn-secondary" onClick={onRetry}>
              Try Again
            </button>
          )}
          <Link to="/" className="pnf-btn pnf-btn-primary">
            Back to Home
          </Link>
        </div>
      </div>
    </div>
  );
}
