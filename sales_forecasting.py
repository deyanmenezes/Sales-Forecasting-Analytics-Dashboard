import React, { useState, useMemo } from 'react';
import { LineChart, Line, BarChart, Bar, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { TrendingUp, TrendingDown, DollarSign, Package, Users, Calendar } from 'lucide-react';

// Generate sample retail dataset
const generateSalesData = () => {
  const categories = ['Electronics', 'Clothing', 'Home & Garden', 'Sports', 'Books'];
  const regions = ['North', 'South', 'East', 'West'];
  const data = [];
  
  const baseDate = new Date('2023-01-01');
  for (let i = 0; i < 24; i++) {
    const month = new Date(baseDate);
    month.setMonth(i);
    const monthStr = month.toLocaleDateString('en-US', { year: 'numeric', month: 'short' });
    
    categories.forEach(category => {
      regions.forEach(region => {
        const baseSales = Math.random() * 50000 + 30000;
        const trend = i * 1000;
        const seasonality = Math.sin(i / 3) * 10000;
        const noise = (Math.random() - 0.5) * 8000;
        
        data.push({
          month: monthStr,
          monthNum: i,
          category,
          region,
          sales: Math.round(baseSales + trend + seasonality + noise),
          units: Math.round((baseSales + trend + seasonality + noise) / (50 + Math.random() * 100)),
          customers: Math.round(Math.random() * 500 + 200)
        });
      });
    });
  }
  return data;
};

// Simple linear regression for forecasting
const linearRegression = (data) => {
  const n = data.length;
  const sumX = data.reduce((sum, d, i) => sum + i, 0);
  const sumY = data.reduce((sum, d) => sum + d.sales, 0);
  const sumXY = data.reduce((sum, d, i) => sum + i * d.sales, 0);
  const sumX2 = data.reduce((sum, d, i) => sum + i * i, 0);
  
  const slope = (n * sumXY - sumX * sumY) / (n * sumX2 - sumX * sumX);
  const intercept = (sumY - slope * sumX) / n;
  
  return { slope, intercept };
};

const SalesDashboard = () => {
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [selectedRegion, setSelectedRegion] = useState('All');
  const [forecastMonths, setForecastMonths] = useState(6);
  
  const salesData = useMemo(() => generateSalesData(), []);
  
  // Aggregate data by month
  const monthlyData = useMemo(() => {
    const filtered = salesData.filter(d => 
      (selectedCategory === 'All' || d.category === selectedCategory) &&
      (selectedRegion === 'All' || d.region === selectedRegion)
    );
    
    const grouped = {};
    filtered.forEach(d => {
      if (!grouped[d.month]) {
        grouped[d.month] = { month: d.month, monthNum: d.monthNum, sales: 0, units: 0, customers: 0 };
      }
      grouped[d.month].sales += d.sales;
      grouped[d.month].units += d.units;
      grouped[d.month].customers += d.customers;
    });
    
    return Object.values(grouped).sort((a, b) => a.monthNum - b.monthNum);
  }, [salesData, selectedCategory, selectedRegion]);
  
  // Generate forecast
  const forecastData = useMemo(() => {
    const { slope, intercept } = linearRegression(monthlyData);
    const lastMonth = monthlyData[monthlyData.length - 1];
    const forecast = [];
    
    for (let i = 1; i <= forecastMonths; i++) {
      const monthNum = lastMonth.monthNum + i;
      const predictedSales = Math.round(slope * monthNum + intercept);
      const date = new Date('2023-01-01');
      date.setMonth(monthNum);
      
      forecast.push({
        month: date.toLocaleDateString('en-US', { year: 'numeric', month: 'short' }),
        sales: predictedSales,
        isForecast: true
      });
    }
    
    return [...monthlyData.map(d => ({ ...d, isForecast: false })), ...forecast];
  }, [monthlyData, forecastMonths]);
  
  // Category performance
  const categoryData = useMemo(() => {
    const grouped = {};
    salesData.forEach(d => {
      if (!grouped[d.category]) {
        grouped[d.category] = { category: d.category, sales: 0, growth: 0 };
      }
      grouped[d.category].sales += d.sales;
    });
    
    return Object.values(grouped).sort((a, b) => b.sales - a.sales);
  }, [salesData]);
  
  // Regional performance
  const regionData = useMemo(() => {
    const grouped = {};
    salesData.forEach(d => {
      if (!grouped[d.region]) {
        grouped[d.region] = { region: d.region, sales: 0 };
      }
      grouped[d.region].sales += d.sales;
    });
    
    return Object.values(grouped);
  }, [salesData]);
  
  // Calculate KPIs
  const kpis = useMemo(() => {
    const totalSales = monthlyData.reduce((sum, d) => sum + d.sales, 0);
    const totalUnits = monthlyData.reduce((sum, d) => sum + d.units, 0);
    const totalCustomers = monthlyData.reduce((sum, d) => sum + d.customers, 0);
    
    const lastMonth = monthlyData[monthlyData.length - 1];
    const prevMonth = monthlyData[monthlyData.length - 2];
    const growth = prevMonth ? ((lastMonth.sales - prevMonth.sales) / prevMonth.sales * 100).toFixed(1) : 0;
    
    return { totalSales, totalUnits, totalCustomers, growth };
  }, [monthlyData]);
  
  const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];
  
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-slate-800 mb-2">Sales Forecasting & Analytics</h1>
          <p className="text-slate-600">Predictive insights and trend analysis for retail performance</p>
        </div>
        
        {/* Filters */}
        <div className="bg-white rounded-xl shadow-sm p-6 mb-6">
          <div className="flex flex-wrap gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">Category</label>
              <select 
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                className="px-4 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option>All</option>
                {['Electronics', 'Clothing', 'Home & Garden', 'Sports', 'Books'].map(cat => (
                  <option key={cat}>{cat}</option>
                ))}
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">Region</label>
              <select 
                value={selectedRegion}
                onChange={(e) => setSelectedRegion(e.target.value)}
                className="px-4 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option>All</option>
                {['North', 'South', 'East', 'West'].map(reg => (
                  <option key={reg}>{reg}</option>
                ))}
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">Forecast Period (Months)</label>
              <select 
                value={forecastMonths}
                onChange={(e) => setForecastMonths(Number(e.target.value))}
                className="px-4 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                {[3, 6, 9, 12].map(m => (
                  <option key={m} value={m}>{m}</option>
                ))}
              </select>
            </div>
          </div>
        </div>
        
        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-6">
          <div className="bg-white rounded-xl shadow-sm p-6">
            <div className="flex items-center justify-between mb-2">
              <span className="text-slate-600 text-sm font-medium">Total Sales</span>
              <DollarSign className="text-blue-500" size={24} />
            </div>
            <div className="text-3xl font-bold text-slate-800">
              ${(kpis.totalSales / 1000000).toFixed(2)}M
            </div>
            <div className={`flex items-center mt-2 text-sm ${kpis.growth >= 0 ? 'text-green-600' : 'text-red-600'}`}>
              {kpis.growth >= 0 ? <TrendingUp size={16} /> : <TrendingDown size={16} />}
              <span className="ml-1">{Math.abs(kpis.growth)}% vs last month</span>
            </div>
          </div>
          
          <div className="bg-white rounded-xl shadow-sm p-6">
            <div className="flex items-center justify-between mb-2">
              <span className="text-slate-600 text-sm font-medium">Total Units</span>
              <Package className="text-green-500" size={24} />
            </div>
            <div className="text-3xl font-bold text-slate-800">
              {(kpis.totalUnits / 1000).toFixed(1)}K
            </div>
            <div className="text-sm text-slate-500 mt-2">Sold across all channels</div>
          </div>
          
          <div className="bg-white rounded-xl shadow-sm p-6">
            <div className="flex items-center justify-between mb-2">
              <span className="text-slate-600 text-sm font-medium">Customers</span>
              <Users className="text-purple-500" size={24} />
            </div>
            <div className="text-3xl font-bold text-slate-800">
              {(kpis.totalCustomers / 1000).toFixed(1)}K
            </div>
            <div className="text-sm text-slate-500 mt-2">Unique customers served</div>
          </div>
          
          <div className="bg-white rounded-xl shadow-sm p-6">
            <div className="flex items-center justify-between mb-2">
              <span className="text-slate-600 text-sm font-medium">Avg. Order Value</span>
              <Calendar className="text-orange-500" size={24} />
            </div>
            <div className="text-3xl font-bold text-slate-800">
              ${(kpis.totalSales / kpis.totalUnits).toFixed(0)}
            </div>
            <div className="text-sm text-slate-500 mt-2">Per transaction</div>
          </div>
        </div>
        
        {/* Sales Forecast Chart */}
        <div className="bg-white rounded-xl shadow-sm p-6 mb-6">
          <h2 className="text-xl font-bold text-slate-800 mb-4">Sales Trend & Forecast</h2>
          <ResponsiveContainer width="100%" height={400}>
            <AreaChart data={forecastData}>
              <defs>
                <linearGradient id="colorSales" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="#3b82f6" stopOpacity={0.1}/>
                </linearGradient>
                <linearGradient id="colorForecast" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#10b981" stopOpacity={0.6}/>
                  <stop offset="95%" stopColor="#10b981" stopOpacity={0.1}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="month" stroke="#64748b" />
              <YAxis stroke="#64748b" tickFormatter={(val) => `$${(val/1000).toFixed(0)}K`} />
              <Tooltip 
                contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0', borderRadius: '8px' }}
                formatter={(val) => [`$${val.toLocaleString()}`, 'Sales']}
              />
              <Legend />
              <Area 
                type="monotone" 
                dataKey="sales" 
                stroke="#3b82f6" 
                fill="url(#colorSales)"
                strokeWidth={2}
                name="Actual Sales"
                connectNulls
              />
            </AreaChart>
          </ResponsiveContainer>
          <div className="mt-4 p-4 bg-blue-50 rounded-lg">
            <p className="text-sm text-slate-700">
              <strong>Predictive Insight:</strong> Based on historical trends, sales are projected to reach{' '}
              <strong className="text-blue-600">
                ${(forecastData[forecastData.length - 1].sales / 1000).toFixed(0)}K
              </strong>{' '}
              by {forecastData[forecastData.length - 1].month}, representing a{' '}
              <strong className="text-blue-600">
                {((forecastData[forecastData.length - 1].sales - monthlyData[monthlyData.length - 1].sales) / 
                  monthlyData[monthlyData.length - 1].sales * 100).toFixed(1)}%
              </strong>{' '}
              change from current levels.
            </p>
          </div>
        </div>
        
        {/* Category & Regional Performance */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          {/* Category Performance */}
          <div className="bg-white rounded-xl shadow-sm p-6">
            <h2 className="text-xl font-bold text-slate-800 mb-4">Category Performance</h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={categoryData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="category" stroke="#64748b" angle={-15} textAnchor="end" height={80} />
                <YAxis stroke="#64748b" tickFormatter={(val) => `$${(val/1000000).toFixed(1)}M`} />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0', borderRadius: '8px' }}
                  formatter={(val) => [`$${(val/1000000).toFixed(2)}M`, 'Sales']}
                />
                <Bar dataKey="sales" fill="#3b82f6" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          
          {/* Regional Distribution */}
          <div className="bg-white rounded-xl shadow-sm p-6">
            <h2 className="text-xl font-bold text-slate-800 mb-4">Regional Distribution</h2>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={regionData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ region, percent }) => `${region}: ${(percent * 100).toFixed(0)}%`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="sales"
                >
                  {regionData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0', borderRadius: '8px' }}
                  formatter={(val) => [`$${(val/1000000).toFixed(2)}M`, 'Sales']}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
        
        {/* Insights Panel */}
        <div className="bg-gradient-to-r from-blue-500 to-blue-600 rounded-xl shadow-sm p-6 text-white">
          <h2 className="text-2xl font-bold mb-4">Key Business Insights</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-white/10 backdrop-blur rounded-lg p-4">
              <h3 className="font-semibold mb-2">Top Performer</h3>
              <p className="text-sm">{categoryData[0]?.category} leads with ${(categoryData[0]?.sales / 1000000).toFixed(2)}M in sales</p>
            </div>
            <div className="bg-white/10 backdrop-blur rounded-lg p-4">
              <h3 className="font-semibold mb-2">Growth Trend</h3>
              <p className="text-sm">
                {kpis.growth >= 0 ? 'Positive' : 'Negative'} momentum with {Math.abs(kpis.growth)}% month-over-month change
              </p>
            </div>
            <div className="bg-white/10 backdrop-blur rounded-lg p-4">
              <h3 className="font-semibold mb-2">Market Coverage</h3>
              <p className="text-sm">Operating across {regionData.length} regions with balanced distribution</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SalesDashboard;
