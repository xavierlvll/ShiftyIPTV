import React from 'react';

interface ProviderProps {
  providers: any[];
  onSelect: (provider: any) => void;
}

const ProviderList: React.FC<ProviderProps> = ({ providers, onSelect }) => {
  return (
    <div className="bg-gray-800 p-4 rounded-lg shadow-md">
      <h2 className="text-xl font-bold text-white mb-4">Providers</h2>
      <div className="space-y-2">
        {providers.map((provider) => (
          <div 
            key={provider.id} 
            className="p-3 bg-gray-700 hover:bg-gray-600 rounded cursor-pointer text-white transition-colors"
            onClick={() => onSelect(provider)}
          >
            {provider.name}
          </div>
        ))}
      </div>
    </div>
  );
};

export default ProviderList;