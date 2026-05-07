/**
 * Demand Chart Component
 * Visualizes crop demand distribution using Recharts
 */

import { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import { demandAPI, handleApiError } from '../services/api';

const COLORS = ['#10B981', '#3B82F6', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899'];

export default function DemandChart() {
    const [data, setData] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchDemandData();
    }, []);

    const fetchDemandData = async () => {
        try {
            // Get crop-wise aggregation for current season
            const response = await demandAPI.getCropWiseAggregation('KHARIF', 2025);

            // Transform data for chart
            const chartData = response.data.map((item) => ({
                name: item.cropType,
                value: item.totalArea || item.farmerCount,
                farmers: item.farmerCount,
            }));

            setData(chartData);
        } catch (error) {
            console.error('Error fetching demand data:', handleApiError(error));
            // Use mock data on error
            setData([
                { name: 'Cotton', value: 120, farmers: 50 },
                { name: 'Wheat', value: 85, farmers: 30 },
                { name: 'Rice', value: 60, farmers: 25 },
                { name: 'Maize', value: 45, farmers: 20 },
            ]);
        } finally {
            setLoading(false);
        }
    };

    const CustomTooltip = ({ active, payload }) => {
        if (active && payload && payload.length) {
            return (
                <div className="bg-white p-3 shadow-lg rounded-lg border border-gray-200">
                    <p className="font-semibold text-gray-900">{payload[0].name}</p>
                    <p className="text-sm text-gray-600">Area: {payload[0].value} acres</p>
                    <p className="text-sm text-gray-600">Farmers: {payload[0].payload.farmers}</p>
                </div>
            );
        }
        return null;
    };

    if (loading) {
        return <div className="flex items-center justify-center h-64">Loading chart...</div>;
    }

    if (!data || data.length === 0) {
        return (
            <div className="flex items-center justify-center h-64 text-gray-500">
                No demand data available
            </div>
        );
    }

    return (
        <ResponsiveContainer width="100%" height={300}>
            <PieChart>
                <Pie
                    data={data}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    outerRadius={100}
                    fill="#8884d8"
                    dataKey="value"
                >
                    {data.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                </Pie>
                <Tooltip content={<CustomTooltip />} />
                <Legend />
            </PieChart>
        </ResponsiveContainer>
    );
}