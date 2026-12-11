import { Link, useNavigate } from 'react-router-dom';
import './WIP.css';

interface WorkInProgressProps {
  pageName?: string;
  message?: string;
}

export default function WorkInProgress({
  pageName,
}: WorkInProgressProps) {
  const navigate = useNavigate();

  return (
    <div className="wip-container">
      <div className="wip-card">
        <div className="wip-badge">WIP</div>
        <h2 className="wip-title">
          {pageName ? `${pageName} — Working on it!!` : 'Work in Progress'}
        </h2>

        <div className="wip-actions">
          <button
            type="button"
            className="wip-btn wip-btn-secondary"
            onClick={() => navigate(-1)}
          >
            Go Back
          </button>
          <Link to="/" className="wip-btn wip-btn-primary">
            Back to Home
          </Link>
        </div>
      </div>
    </div>
  );
}
