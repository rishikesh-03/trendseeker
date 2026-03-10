import React, { useEffect, useState } from 'react';
import axios from 'axios';
import './GamingNews.css';

const GamingNews = () => {
  const [news, setNews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [startDate, setStartDate] = useState(new Date().toISOString().split('T')[0]);
  const [endDate, setEndDate] = useState(new Date().toISOString().split('T')[0]);

  const fetchGamingNews = async () => {
    try {
      const response = await axios.post('http://localhost:3000/api/run-gaming-script', {
        startDate,
        endDate,
      });
      setNews(response.data);
    } catch (err) {
      setError('Failed to fetch gaming news.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchGamingNews();
  }, [startDate, endDate]);

  if (loading) return <p>Loading...</p>;
  if (error) return <p>{error}</p>;

  return (
    <div className="gaming-news-page">
      <h1>Gaming News</h1>
      <div className="date-inputs">
        <input
          type="date"
          value={startDate}
          onChange={(e) => setStartDate(e.target.value)}
        />
        <input
          type="date"
          value={endDate}
          onChange={(e) => setEndDate(e.target.value)}
        />
      </div>
      {news.length === 0 ? (
        <p>No gaming news found.</p>
      ) : (
        <ul className="news-list">
          {news.map((item, index) => (
            <li key={index} className="news-item">
              <h2>{item.headline}</h2>
              <a href={item.link} target="_blank" rel="noopener noreferrer">
                Read more
              </a>
              <p>Source: {item.source}</p>
              <p>Published at: {new Date(item.timestamp).toLocaleString()}</p>
              <p>Score: {item.score}</p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};

export default GamingNews;
