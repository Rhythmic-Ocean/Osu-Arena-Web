import { useParams } from 'react-router-dom';
import Table from '../../components/Table/Table';
import './LeaderBoard.css'


export default function LeaderBoard() {

  const { league } = useParams<{ league: string }>();

  if (!league) return <div>League not found.</div>;

  return (
    <div className="league-table">
      <Table table_name={league} />
    </div>
  );
}
