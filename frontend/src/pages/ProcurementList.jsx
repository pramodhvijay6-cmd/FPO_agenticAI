/**
 * Procurement List Page
 * View and manage procurement orders
 */

import { useState, useEffect } from 'react';
import { procurementAPI, handleApiError } from '../services/api';

export default function ProcurementList() {
    const [orders, setOrders] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchOrders();
    }, []);

    const fetchOrders = async () => {
        setLoading(true);
        try {
            const response = await procurementAPI.getAllOrders();
            setOrders(response.data);
        } catch (error) {
            console.error('Error fetching orders:', handleApiError(error));
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center h-screen">
                <div className="text-xl text-gray-600">Loading procurement orders...</div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gray-50 p-6">
            <div className="mb-6">
                <h1 className="text-3xl font-bold text-gray-900">Procurement Orders</h1>
                <p className="text-gray-600 mt-2">Total: {orders.length} orders</p>
            </div>

            <div className="grid gap-6">
                {orders.map((order) => (
                    <div key={order.id} className="bg-white rounded-lg shadow p-6">
                        <div className="flex justify-between items-start mb-4">
                            <div>
                                <h3 className="text-xl font-semibold text-gray-900">{order.orderNumber}</h3>
                                <p className="text-gray-600">{order.fpoName}</p>
                            </div>
                            <StatusBadge status={order.status} />
                        </div>

                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                            <div>
                                <p className="text-sm text-gray-500">Season</p>
                                <p className="font-medium">{order.season} {order.year}</p>
                            </div>
                            <div>
                                <p className="text-sm text-gray-500">Farmers</p>
                                <p className="font-medium">{order.totalFarmers}</p>
                            </div>
                            <div>
                                <p className="text-sm text-gray-500">Total Area</p>
                                <p className="font-medium">{order.totalAreaAcres} acres</p>
                            </div>
                            <div>
                                <p className="text-sm text-gray-500">Estimated Cost</p>
                                <p className="font-medium">₹{(order.estimatedTotalCostInr / 100000).toFixed(2)}L</p>
                            </div>
                        </div>

                        <div className="border-t pt-4">
                            <h4 className="font-semibold mb-2">Input Requirements</h4>
                            <div className="grid grid-cols-2 md:grid-cols-5 gap-4 text-sm">
                                <div>
                                    <p className="text-gray-500">Seeds</p>
                                    <p className="font-medium">{order.totalSeedKg}kg</p>
                                </div>
                                <div>
                                    <p className="text-gray-500">Urea</p>
                                    <p className="font-medium">{order.totalFertilizerUreaKg}kg</p>
                                </div>
                                <div>
                                    <p className="text-gray-500">DAP</p>
                                    <p className="font-medium">{order.totalFertilizerDapKg}kg</p>
                                </div>
                                <div>
                                    <p className="text-gray-500">Potash</p>
                                    <p className="font-medium">{order.totalFertilizerPotashKg}kg</p>
                                </div>
                                <div>
                                    <p className="text-gray-500">Pesticide</p>
                                    <p className="font-medium">{order.totalPesticideLiters}L</p>
                                </div>
                            </div>
                        </div>
                    </div>
                ))}

                {orders.length === 0 && (
                    <div className="bg-white rounded-lg shadow p-12 text-center text-gray-500">
                        No procurement orders yet
                    </div>
                )}
            </div>
        </div>
    );
}

function StatusBadge({ status }) {
    const colors = {
        DRAFT: 'bg-gray-100 text-gray-800',
        PENDING_APPROVAL: 'bg-yellow-100 text-yellow-800',
        APPROVED: 'bg-green-100 text-green-800',
        IN_TRANSIT: 'bg-blue-100 text-blue-800',
        DELIVERED: 'bg-purple-100 text-purple-800',
    };

    return (
        <span className={`px-3 py-1 text-sm font-semibold rounded-full ${colors[status]}`}>
      {status.replace(/_/g, ' ')}
    </span>
    );
}