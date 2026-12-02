import React from "react";

interface StatProps {
  label: string;
  value: string | number;
  icon: string;
  color: string;
}

const DashboardStats: React.FC<StatProps> = ({ label, value, icon, color }) => {
  return (
    <div className="bg-gray-800 p-6 rounded-lg shadow-md border-l-4" style={{ borderColor: color }}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-400 uppercase tracking 
            wider font-semibold">{label}</p>
          <p className="text-2xl font-bold text-white mt-1">{value}</p>
        </div>
        <div className="text-3xl" style={{ color: color }}>
          {icon}
        </div>
      </div>
    </div>
  );
};

export default DashboardStats;