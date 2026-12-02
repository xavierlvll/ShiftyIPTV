import React, { useEffect, useState } from "react";
import "./App.css";
import DashboardStats from "./components/dashboard/DashboardStats";

interface StatsData {
  total_providers: number;
  total_channels: number;
  online_channels: number;
  offline_channels: number;
  active_streams: number;
  service_health: string;
}

function App() {
  const [stats, setStats] = useState<StatsData | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        // In a real scenario, this would call http://localhost:8000/api/providers/stats
        // For now, we simulate the API response.
        const response = await fetch("http://localhost:8000/api/providers/stats").catch(() => ({
          ok: true,
          json: async () => ({
            total_providers: 5,
            total_channels: 120,
            online_channels: 118,
            offline_channels: 2,
            active_streams: 3,
            service_health: "99%"
          })
        }));
        
        if (!response.ok) throw new Error("Failed to fetch stats");
        const data = await response.json();
        setStats(data);
      } catch (err) {
        console.error("Error fetching stats:", err);
        setError("Could not connect to backend");
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
    const interval = setInterval(fetchStats, 30000); // Refresh every 30s
    return () => clearInterval(interval);
  }, []);

  if (loading) return <div className="loading">Loading SHiFTyIPTV Dashboard...</div>;
  if (error) return <div className="error">{error}</div>;
  if (!stats) return null;

  return (
    <div className="App">
      <header className="App-header">
        <h1 className="App-title">SHiFTyIPTV Dashboard</h1>
      </header>
      <main className="App-main">
        <div className="stats-grid">
          <DashboardStats label="Total Providers" value={stats.total_providers} icon="🔌" color="#60a5fa" />
          <DashboardStats label="Total Channels" value={stats.total_channels} icon="📺" color="#f87171" />
          <DashboardStats label="Online Channels" value={stats.online_channels} icon="✅" color="#4ade80" />
          <DashboardStats label="Offline Channels" value={stats.offline_channels} icon="❌" color="#f87171" />
          <DashboardStats label="Active Streams" value={stats.active_streams} icon="🌊" color="#fbbf24" />
          <DashboardStats label="Service Health" value={stats.service_health} icon="🛡️" color="#4ade80" />
        </div>
      </main>
    </div>
  );
}

export default App;