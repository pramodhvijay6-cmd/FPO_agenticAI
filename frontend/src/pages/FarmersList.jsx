/**
 * Farmers List Page
 * View and manage all farmers in the FPO
 */

import { useState, useEffect } from 'react';
import { farmerAPI, handleApiError } from '../services/api';
import FarmerMap from '../components/FarmerMap';

export default function FarmersList() {
    const [farmers, setFarmers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');
    const [filterStatus, setFilterStatus] = useState('ALL');
    const [showMap, setShowMap] = useState(false);

    useEffect(() => {
        fetchFarmers();
    }, []);

    const fetchFarmers = async () => {
        setLoading(true);
        try {
            const response = await farmerAPI.getAll();
            setFarmers(response.data);
        } catch (error) {
            console.error('Error fetching farmers:', handleApiError(error));
        } finally {
            setLoading(false);
        }
    };

    // Filter farmers
    const filteredFarmers = farmers.filter((farmer) => {
        const matchesSearch =
            farmer.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
            farmer.phoneNumber.includes(searchTerm) ||
            farmer.village?.toLowerCase().includes(searchTerm.toLowerCase());

        const matchesStatus = filterStatus === 'ALL' || farmer.status === filterStatus;

        return matchesSearch && matchesStatus;
    });

    if (loading) {
        return (
            <div className="flex items-center justify-center h-screen">
                <div className="text-xl text-gray-600">Loading farmers...</div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gray-50 p-6">
            {/* Header */}
            <div className="mb-6">
                <h1 className="text-3xl font-bold text-gray-900">Farmers Management</h1>
                <p className="text-gray-600 mt-2">Total: {farmers.length} farmers</p>
            </div>

            {/* Filters */}
            <div className="bg-white rounded-lg shadow p-4 mb-6">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    {/* Search */}
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Search</label>
                        <input
                            type="text"
                            placeholder="Search by name, phone, or village..."
                            value={searchTerm}
                            onChange={(e) => setSearchTerm(e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500"
                        />
                    </div>

                    {/* Status Filter */}
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Status</label>
                        <select
                            value={filterStatus}
                            onChange={(e) => setFilterStatus(e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500"
                        >
                            <option value="ALL">All Status</option>
                            <option value="ACTIVE">Active</option>
                            <option value="INACTIVE">Inactive</option>
                        </select>
                    </div>

                    {/* View Toggle */}
                    <div className="flex items-end">
                        <button
                            onClick={() => setShowMap(!showMap)}
                            className="w-full px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 transition"
                        >
                            {showMap ? '📋 List View' : '🗺️ Map View'}
                        </button>
                    </div>
                </div>
            </div>

            {/* Map or List View */}
            {showMap ? (
                <div className="bg-white rounded-lg shadow p-6">
                    <h2 className="text-xl font-semibold text-gray-900 mb-4">Farmer Locations</h2>
                    <FarmerMap farmers={filteredFarmers} />
                </div>
            ) : (
                /* Farmers Table */
                <div className="bg-white rounded-lg shadow overflow-hidden">
                    <table className="min-w-full divide-y divide-gray-200">
                        <thead className="bg-gray-50">
                        <tr>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Phone</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Village</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Land (acres)</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Language</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Channel</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Response Rate</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                        </tr>
                        </thead>
                        <tbody className="bg-white divide-y divide-gray-200">
                        {filteredFarmers.map((farmer) => (
                            <tr key={farmer.id} className="hover:bg-gray-50">
                                <td className="px-6 py-4 whitespace-nowrap">
                                    <div className="text-sm font-medium text-gray-900">{farmer.name}</div>
                                    <div className="text-sm text-gray-500">{farmer.fpoName}</div>
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    {farmer.phoneNumber}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    {farmer.village}, {farmer.district}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    {farmer.totalLandAreaAcres}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    {farmer.preferredLanguage}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    <ChannelBadge channel={farmer.preferredCommunicationChannel} />
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap">
                                    <div className="flex items-center">
                                        <div className="w-16 bg-gray-200 rounded-full h-2 mr-2">
                                            <div
                                                className="bg-green-600 h-2 rounded-full"
                                                style={{ width: `${farmer.responseRate || 0}%` }}
                                            ></div>
                                        </div>
                                        <span className="text-sm text-gray-600">{farmer.responseRate || 0}%</span>
                                    </div>
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap">
                                    <StatusBadge status={farmer.status} />
                                </td>
                            </tr>
                        ))}
                        </tbody>
                    </table>

                    {filteredFarmers.length === 0 && (
                        <div className="text-center py-8 text-gray-500">No farmers found</div>
                    )}
                </div>
            )}
        </div>
    );
}

function StatusBadge({ status }) {
    const colors = {
        ACTIVE: 'bg-green-100 text-green-800',
        INACTIVE: 'bg-gray-100 text-gray-800',
        DELETED: 'bg-red-100 text-red-800',
    };

    return (
        <span className={`px-2 py-1 text-xs font-semibold rounded-full ${colors[status]}`}>
      {status}
    </span>
    );
}

function ChannelBadge({ channel }) {
    const icons = {
        WHATSAPP: '💬',
        SMS: '📱',
        VOICE_CALL: '📞',
        EMAIL: '✉️',
    };

    return (
        <span className="inline-flex items-center px-2 py-1 text-xs bg-blue-100 text-blue-800 rounded">
      {icons[channel]} {channel}
    </span>
    );
}