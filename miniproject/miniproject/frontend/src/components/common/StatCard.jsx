import React from 'react';

export const StatCard = ({ title, value, subtitle, icon: Icon, color = "brand", trend }) => {
  const colorMap = {
    brand: "from-brand-500/20 to-brand-600/5 text-brand-400 border-brand-500/30",
    amber: "from-amber-500/20 to-amber-600/5 text-amber-400 border-amber-500/30",
    emerald: "from-emerald-500/20 to-emerald-600/5 text-emerald-400 border-emerald-500/30",
    purple: "from-purple-500/20 to-purple-600/5 text-purple-400 border-purple-500/30",
    rose: "from-rose-500/20 to-rose-600/5 text-rose-400 border-rose-500/30",
    cyan: "from-cyan-500/20 to-cyan-600/5 text-cyan-400 border-cyan-500/30",
  };

  const activeColor = colorMap[color] || colorMap.brand;

  return (
    <div className="glass-card rounded-2xl p-5 border border-slate-800 relative overflow-hidden group hover:border-slate-700 transition-all">
      <div className={`absolute top-0 right-0 w-32 h-32 bg-gradient-to-br ${activeColor} rounded-full blur-2xl opacity-30 group-hover:opacity-60 transition-opacity`} />
      
      <div className="flex items-center justify-between relative z-10">
        <div>
          <p className="text-xs font-medium uppercase tracking-wider text-slate-400 font-mono">{title}</p>
          <h3 className="text-2xl font-bold text-white mt-1 tracking-tight">{value}</h3>
          {subtitle && <p className="text-xs text-slate-400 mt-1">{subtitle}</p>}
        </div>
        {Icon && (
          <div className={`w-12 h-12 rounded-xl bg-slate-900/90 border border-slate-800 flex items-center justify-center ${activeColor.split(' ')[2]}`}>
            <Icon className="w-6 h-6" />
          </div>
        )}
      </div>
      {trend && (
        <div className="mt-3 pt-3 border-t border-slate-800/80 text-xs flex items-center justify-between">
          <span className="text-slate-400">{trend.label}</span>
          <span className="font-semibold text-emerald-400">{trend.value}</span>
        </div>
      )}
    </div>
  );
};
