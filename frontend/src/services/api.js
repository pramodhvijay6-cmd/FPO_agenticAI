/**
 * API Service - Backend Integration
 * Handles all HTTP requests to Spring Boot backend
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080/api';

// Create axios instance with default config
const apiClient = axios.create({
    baseURL: API_BASE_URL,
    timeout: 30000,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Request interceptor
apiClient.interceptors.request.use(
    (config) => {
        // Add auth token if available
        const token = localStorage.getItem('auth_token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => Promise.reject(error)
);

// Response interceptor
apiClient.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            // Handle unauthorized
            localStorage.removeItem('auth_token');
            window.location.href = '/login';
        }
        return Promise.reject(error);
    }
);

// ============================================================================
// FARMER APIs
// ============================================================================

export const farmerAPI = {
    // Get all farmers
    getAll: () => apiClient.get('/farmers'),

    // Get farmer by ID
    getById: (id) => apiClient.get(`/farmers/${id}`),

    // Get farmers by FPO
    getByFpo: (fpoId) => apiClient.get(`/farmers/fpo/${fpoId}`),

    // Create farmer
    create: (data) => apiClient.post('/farmers', data),

    // Update farmer
    update: (id, data) => apiClient.put(`/farmers/${id}`, data),

    // Delete farmer
    delete: (id) => apiClient.delete(`/farmers/${id}`),

    // Get FPO statistics
    getFpoStats: (fpoId) => apiClient.get(`/farmers/fpo/${fpoId}/statistics`),

    // Get farmers by location
    getByVillage: (village) => apiClient.get(`/farmers/location/village/${village}`),

    // Find farmers nearby (geospatial)
    findNearby: (lat, lng, radiusKm) =>
        apiClient.get('/farmers/nearby', { params: { latitude: lat, longitude: lng, radiusKm } }),

    // Get high engagement farmers
    getHighEngagement: (minRate = 0.7) =>
        apiClient.get('/farmers/engagement/high', { params: { minResponseRate: minRate } }),

    // Get low engagement farmers
    getLowEngagement: (maxRate = 0.3) =>
        apiClient.get('/farmers/engagement/low', { params: { maxResponseRate: maxRate } }),
};

// ============================================================================
// DEMAND APIs
// ============================================================================

export const demandAPI = {
    // Get all demands
    getAll: () => apiClient.get('/demands'),

    // Get demand by ID
    getById: (id) => apiClient.get(`/demands/${id}`),

    // Get demands by season/year
    getBySeason: (season, year) => apiClient.get(`/demands/season/${season}/year/${year}`),

    // Get demands by crop
    getByCrop: (crop) => apiClient.get(`/demands/crop/${crop}`),

    // Get demands by farmer
    getByFarmer: (farmerId) => apiClient.get(`/demands/farmer/${farmerId}`),

    // Get pending for procurement
    getPendingForProcurement: (season, year) =>
        apiClient.get('/demands/procurement/pending', { params: { season, year } }),

    // Create demand
    create: (data) => apiClient.post('/demands', data),

    // Create from survey
    createFromSurvey: (data) => apiClient.post('/demands/from-survey', data),

    // Validate demand
    validate: (id, notes) => apiClient.post(`/demands/${id}/validate`, { adminNotes: notes }),

    // Reject demand
    reject: (id, notes) => apiClient.post(`/demands/${id}/reject`, { adminNotes: notes }),

    // Get statistics
    getStatistics: (season, year) => apiClient.get(`/demands/statistics/season/${season}/year/${year}`),

    // Get crop-wise aggregation
    getCropWiseAggregation: (season, year) =>
        apiClient.get('/demands/aggregation/crop-wise', { params: { season, year } }),
};

// ============================================================================
// PROCUREMENT APIs
// ============================================================================

export const procurementAPI = {
    // Get all orders
    getAllOrders: () => apiClient.get('/procurement/orders'),

    // Get order by ID
    getOrderById: (id) => apiClient.get(`/procurement/orders/${id}`),

    // Generate procurement order from demands
    generateOrder: (season, year, fpoId) =>
        apiClient.post('/procurement/generate', { season, year, fpoId }),

    // Approve order
    approveOrder: (id) => apiClient.put(`/procurement/orders/${id}/approve`),

    // Update order status
    updateOrderStatus: (id, status) => apiClient.patch(`/procurement/orders/${id}/status`, { status }),
};

// ============================================================================
// AGENT APIs
// ============================================================================

export const agentAPI = {
    // Get agent activity feed
    getActivity: (agentId = null, limit = 50) =>
        apiClient.get('/agents/activity', { params: { agentId, limit } }),

    // Get agent statistics
    getStats: (agentId = null, agentType = null) =>
        apiClient.get('/agents/stats', { params: { agentId, agentType } }),

    // Get performance metrics
    getPerformance: () => apiClient.get('/agents/performance'),

    // Log interaction
    logInteraction: (data) => apiClient.post('/agents/interactions', data),

    // Get conversation history
    getConversation: (conversationId) => apiClient.get(`/agents/conversations/${conversationId}`),
};

// ============================================================================
// ANALYTICS APIs
// ============================================================================

export const analyticsAPI = {
    // Get dashboard summary
    getDashboardSummary: () => apiClient.get('/analytics/dashboard'),

    // Get demand trends
    getDemandTrends: (period = '30d') =>
        apiClient.get('/analytics/trends/demand', { params: { period } }),

    // Get cost analysis
    getCostAnalysis: (season, year) =>
        apiClient.get('/analytics/cost-analysis', { params: { season, year } }),

    // Get farmer engagement metrics
    getEngagementMetrics: () => apiClient.get('/analytics/engagement'),
};

// ============================================================================
// Helper Functions
// ============================================================================

export const handleApiError = (error) => {
    if (error.response) {
        // Server responded with error
        const message = error.response.data?.message || error.response.statusText;
        return { success: false, message, status: error.response.status };
    } else if (error.request) {
        // Request made but no response
        return { success: false, message: 'No response from server', status: 0 };
    } else {
        // Error in request setup
        return { success: false, message: error.message, status: -1 };
    }
};

export default {
    farmerAPI,
    demandAPI,
    procurementAPI,
    agentAPI,
    analyticsAPI,
    handleApiError,
};