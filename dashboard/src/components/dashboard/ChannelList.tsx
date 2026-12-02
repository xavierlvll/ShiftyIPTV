import React from 'react';

interface ChannelProps {
  channels: any[];
  onSelect: (channel: any) => void;
}

const ChannelList: React.FC<ChannelProps> = ({ channels, onSelect }) => {
  return (
    <div className="bg-gray-800 p-4 rounded-lg shadow-md">
      <h2 className="text-xl font-bold text-white mb-4">Channels</h2>
      <div className="space-y-2">
        {channels.map((channel) => (
          <div 
            key={channel.id} 
            className="p-3 bg-gray-700 hover:bg-gray-600 rounded cursor-pointer text-white transition-colors"
            onClick={() => onSelect(channel)}
          >
            {channel.name}
          </div>
        ))}
      </div>
    </div>
  );
};

export default ChannelList;