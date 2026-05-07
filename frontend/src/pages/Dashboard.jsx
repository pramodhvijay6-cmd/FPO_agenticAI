/**
 * Dashboard Page - Main Overview
 * Real-time statistics, charts, and activity feed
 */

import { useState, useEffect } from 'react';
import { farmerAPI, demandAPI, agentAPI, handleApiError } from '../services/api';
import websocketService from '../services/websocket';
import DemandChart from '../components/DemandChart';
import AgentMonitor from '../components/AgentMonitor';

export default function Dashboard() {
    const [stats, setStats] = useState({
        totalFarmers: 0,
        activeFarmers: 0,
        totalDemands: 0,
        validatedDemands: 0,
        totalArea: 0,
        estimatedCost: 0,
    });

    const [loading, setLoading] = useState(true);
    const [agentActivity, setAgentActivity] = useState([]);
    const [recentDemands, setRecentDemands] = useState([]);
    const [wsConnected, setWsConnected] = useState(false);

    // Fetch initial data
    useEffect(() => {
        fetchDashboardData();
        connectWebSocket();

        return () => {
            websocketService.disconnect();
        };
    }, []);

    const fetchDashboardData = async () => {
        setLoading(true);
        try {
            // Fetch farmers stats
            const farmersRes = await farmerAPI.getAll();
            const farmers = farmersRes.data;

            // Fetch demands stats
            const demandsRes = await demandAPI.getAll();
            const demands = demandsRes.data;

            // Fetch agent activity
            const agentRes = await agentAPI.getActivity(null, 10);
            setAgentActivity(agentRes.data);

            // Calculate stats
            const activeFarmers = farmers.filter((f) => f.status === 'ACTIVE').length;
            const validatedDemands = demands.filter((d) => d.status === 'VALIDATED').length;
            const totalArea = demands.reduce((sum, d) => sum + (d.plannedAreaAcres || 0), 0);
            const estimatedCost = demands.reduce((sum, d) => sum + (d.estimatedCostInr || 0), 0);

            setStats({
                totalFarmers: farmers.length,
                activeFarmers,
                totalDemands: demands.length,
                validatedDemands,
                totalArea: totalArea.toFixed(2),
                estimatedCost: estimatedCost.toFixed(2),
            });

            setRecentDemands(demands.slice(0, 5));
        } catch (error) {
            console.error('Error fetching dashboard data:', handleApiError(error));
        } finally {
            setLoading(false);
        }
    };

    const connectWebSocket = async () => {
        try {
            await websocketService.connect();
            setWsConnected(true);

            // Subscribe to agent activity
            websocketService.subscribeToAgentActivity((message) => {
                console.log('Agent activity:', message);
                setAgentActivity((prev) => [message, ...prev.slice(0, 9)]);
            });

            // Subscribe to demand updates
            websocketService.subscribeToDemands((message) => {
                console.log('Demand update:', message);
                setRecentDemands((prev) => [message, ...prev.slice(0, 4)]);
                // Update stats
                setStats((prev) => ({
                    ...prev,
                    totalDemands: prev.totalDemands + 1,
                }));
            });
        } catch (error) {
            console.error('WebSocket connection failed:', error);
            setWsConnected(false);
        }
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center h-screen">
                <div className="text-xl text-gray-600">Loading dashboard...</div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gray-50 p-6">
            {/* Header */}
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-gray-900">FPO Demand Forecasting Dashboard</h1>
                <p className="text-gray-600 mt-2">Real-time monitoring of farmer demands and agent activity</p>

                {/* WebSocket Status */}
                <div className="mt-4 flex items-center">
                    <div className={`h-3 w-3 rounded-full ${wsConnected ? 'bg-green-500' : 'bg-red-500'}`} />
                    <span className="ml-2 text-sm text-gray-600">
            {wsConnected ? 'Live updates enabled' : 'Connecting...'}
          </span>
                </div>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
                <StatCard
                    title="Total Farmers"
                    value={stats.totalFarmers}
                    subtitle={`${stats.activeFarmers} active`}
                    icon="👨‍🌾"
                    color="blue"
                />
                <StatCard
                    title="Crop Demands"
                    value={stats.totalDemands}
                    subtitle={`${stats.validatedDemands} validated`}
                    icon="🌾"
                    color="green"
                />
                <StatCard
                    title="Total Area"
                    value={`${stats.totalArea} acres`}
                    subtitle="Planned cultivation"
                    icon="📏"
                    color="yellow"
                />
                <StatCard
                    title="Estimated Cost"
                    value={`₹${(stats.estimatedCost / 100000).toFixed(2)}L`}
                    subtitle="Input requirements"
                    icon="💰"
                    color="purple"
                />
                <StatCard
                    title="Agent Activity"
                    value={agentActivity.length}
                    subtitle="Recent interactions"
                    icon="🤖"
                    color="indigo"
                />
                <StatCard
                    title="Response Rate"
                    value="87%"
                    subtitle="Farmer engagement"
                    icon="📊"
                    color="pink"
                />
            </div>

            {/* Charts and Activity */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
                {/* Demand Chart */}
                <div className="bg-white rounded-lg shadow p-6">
                    <h2 className="text-xl font-semibold text-gray-900 mb-4">Crop Demand Distribution</h2>
                    <DemandChart />
                </div>

                {/* Agent Activity Monitor */}
                <div className="bg-white rounded-lg shadow p-6">
                    <h2 className="text-xl font-semibold text-gray-900 mb-4">Live Agent Activity</h2>
                    <AgentMonitor activity={agentActivity} />
                </div>
            </div>

            {/* Recent Demands Table */}
            <div className="bg-white rounded-lg shadow p-6">
                <h2 className="text-xl font-semibold text-gray-900 mb-4">Recent Demand Submissions</h2>
                <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-gray-200">
                        <thead>
                        <tr>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Farmer</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Crop</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Area</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Season</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Cost</th>
                        </tr>
                        </thead>
                        <tbody className="divide-y divide-gray-200">
                        {recentDemands.map((demand, idx) => (
                            <tr key={idx} className="hover:bg-gray-50">
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    {demand.farmerName || 'N/A'}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    {demand.cropType || demand.crop_type}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    {demand.plannedAreaAcres || demand.area_acres} acres
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    {demand.season}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap">
                                    <StatusBadge status={demand.status} />
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    ₹{(demand.estimatedCostInr || 0).toLocaleString()}
                                </td>
                            </tr>
                        ))}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
}

// Stat Card Component
function StatCard({ title, value, subtitle, icon, color }) {
    const colorClasses = {
        blue: 'bg-blue-50 text-blue-600',
        green: 'bg-green-50 text-green-600',
        yellow: 'bg-yellow-50 text-yellow-600',
        purple: 'bg-purple-50 text-purple-600',
        indigo: 'bg-indigo-50 text-indigo-600',
        pink: 'bg-pink-50 text-pink-600',
    };

    return (
        <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between">
                <div>
                    <p className="text-sm font-medium text-gray-600">{title}</p>
                    <p className="text-2xl font-bold text-gray-900 mt-2">{value}</p>
                    <p className="text-sm text-gray-500 mt-1">{subtitle}</p>
                </div>
                <div className={`text-4xl ${colorClasses[color]} rounded-full p-3`}>{icon}</div>
            </div>
        </div>
    );
}

// Status Badge Component
function StatusBadge({ status }) {
    const statusColors = {
        DRAFT: 'bg-gray-100 text-gray-800',
        SUBMITTED: 'bg-blue-100 text-blue-800',
        VALIDATED: 'bg-green-100 text-green-800',
        REJECTED: 'bg-red-100 text-red-800',
    };

    return (
        <span className={`px-2 py-1 text-xs font-semibold rounded-full ${statusColors[status] || 'bg-gray-100'}`}>
      {status}
    </span>
    );
}