/**
 * Demands List Page
 * View, validate, and manage crop demands
 */

import { useState, useEffect } from 'react';
import { demandAPI, handleApiError } from '../services/api';
import websocketService from '../services/websocket';

export default function DemandsList() {
    const [demands, setDemands] = useState([]);
    const [loading, setLoading] = useState(true);
    const [filterSeason, setFilterSeason] = useState('KHARIF');
    const [filterYear, setFilterYear] = useState(2025);
    const [filterStatus, setFilterStatus] = useState('ALL');
    const [selectedDemand, setSelectedDemand] = useState(null);

    useEffect(() => {
        fetchDemands();

        websocketService.subscribeToDemands((message) => {
            console.log('New demand received:', message);
            setDemands((prev) => [message, ...prev]);
        });

        return () => {
            websocketService.unsubscribe('demands');
        };
    }, [filterSeason, filterYear]);

    const fetchDemands = async () => {
        setLoading(true);
        try {
            const response = await demandAPI.getBySeason(filterSeason, filterYear);
            setDemands(response.data);
        } catch (error) {
            console.error('Error fetching demands:', handleApiError(error));
        } finally {
            setLoading(false);
        }
    };

    const handleValidate = async (demandId) => {
        try {
            await demandAPI.validate(demandId, 'Validated by admin');
            setDemands((prev) =>
                prev.map((d) => (d.id === demandId ? { ...d, status: 'VALIDATED' } : d))
            );
            setSelectedDemand(null);
            alert('Demand validated successfully!');
        } catch (error) {
            alert('Error validating demand: ' + handleApiError(error).message);
        }
    };

    const handleReject = async (demandId) => {
        const notes = prompt('Enter rejection reason:');
        if (!notes) return;

        try {
            await demandAPI.reject(demandId, notes);
            setDemands((prev) =>
                prev.map((d) => (d.id === demandId ? { ...d, status: 'REJECTED' } : d))
            );
            setSelectedDemand(null);
            alert('Demand rejected');
        } catch (error) {
            alert('Error rejecting demand: ' + handleApiError(error).message);
        }
    };

    const filteredDemands = demands.filter((d) =>
        filterStatus === 'ALL' ? true : d.status === filterStatus
    );

    if (loading) {
        return (
            <div className="flex items-center justify-center h-screen">
                <div className="text-xl text-gray-600">Loading demands...</div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gray-50 p-6">
            <div className="mb-6">
                <h1 className="text-3xl font-bold text-gray-900">Crop Demands</h1>
                <p className="text-gray-600 mt-2">
                    {filterSeason} {filterYear} - Total: {filteredDemands.length} demands
                </p>
            </div>

            <div className="bg-white rounded-lg shadow p-4 mb-6">
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Season</label>
                        <select
                            value={filterSeason}
                            onChange={(e) => setFilterSeason(e.target.value)}
                            className="w-full px-3 py-2 border rounded-md"
                        >
                            <option value="KHARIF">Kharif</option>
                            <option value="RABI">Rabi</option>
                            <option value="ZAID">Zaid</option>
                        </select>
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Year</label>
                        <select
                            value={filterYear}
                            onChange={(e) => setFilterYear(parseInt(e.target.value))}
                            className="w-full px-3 py-2 border rounded-md"
                        >
                            <option value="2025">2025</option>
                            <option value="2024">2024</option>
                        </select>
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Status</label>
                        <select
                            value={filterStatus}
                            onChange={(e) => setFilterStatus(e.target.value)}
                            className="w-full px-3 py-2 border rounded-md"
                        >
                            <option value="ALL">All Status</option>
                            <option value="SUBMITTED">Submitted</option>
                            <option value="VALIDATED">Validated</option>
                            <option value="REJECTED">Rejected</option>
                        </select>
                    </div>

                    <div className="flex items-end">
                        <button
                            onClick={fetchDemands}
                            className="w-full px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700"
                        >
                            🔄 Refresh
                        </button>
                    </div>
                </div>
            </div>

            <div className="bg-white rounded-lg shadow overflow-hidden">
                <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                    <tr>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Farmer</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Crop</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Area</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Inputs</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Cost</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Confidence</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
                    </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                    {filteredDemands.map((demand) => (
                        <tr key={demand.id} className="hover:bg-gray-50">
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                {demand.farmer?.name || 'N/A'}
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap">
                                <div className="text-sm font-medium text-gray-900">{demand.cropType}</div>
                                {demand.cropVariety && (
                                    <div className="text-sm text-gray-500">{demand.cropVariety}</div>
                                )}
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                {demand.plannedAreaAcres} acres
                            </td>
                            <td className="px-6 py-4 text-sm text-gray-600">
                                <div>Seeds: {demand.seedQuantityKg}kg</div>
                                <div>Urea: {demand.fertilizerUreaKg}kg</div>
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                ₹{demand.estimatedCostInr?.toLocaleString()}
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap">
                                <ConfidenceBadge score={demand.confidenceScore} />
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap">
                                <StatusBadge status={demand.status} />
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-sm">
                                {demand.status === 'SUBMITTED' && (
                                    <div className="flex space-x-2">
                                        <button
                                            onClick={() => handleValidate(demand.id)}
                                            className="text-green-600 hover:text-green-900"
                                        >
                                            ✅ Validate
                                        </button>
                                        <button
                                            onClick={() => handleReject(demand.id)}
                                            className="text-red-600 hover:text-red-900"
                                        >
                                            ❌ Reject
                                        </button>
                                    </div>
                                )}
                            </td>
                        </tr>
                    ))}
                    </tbody>
                </table>

                {filteredDemands.length === 0 && (
                    <div className="text-center py-8 text-gray-500">No demands found</div>
                )}
            </div>
        </div>
    );
}

function StatusBadge({ status }) {
    const colors = {
        DRAFT: 'bg-gray-100 text-gray-800',
        SUBMITTED: 'bg-blue-100 text-blue-800',
        VALIDATED: 'bg-green-100 text-green-800',
        REJECTED: 'bg-red-100 text-red-800',
    };

    return (
        <span className={`px-2 py-1 text-xs font-semibold rounded-full ${colors[status]}`}>
      {status}
    </span>
    );
}

function ConfidenceBadge({ score }) {
    const color = score >= 0.8 ? 'text-green-600' : score >= 0.6 ? 'text-yellow-600' : 'text-red-600';
    return <span className={`font-medium ${color}`}>{(score * 100).toFixed(0)}%</span>;
}