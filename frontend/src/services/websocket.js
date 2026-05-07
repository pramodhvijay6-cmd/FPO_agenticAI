/**
 * WebSocket Service - Real-time Updates
 * Connects to Spring Boot WebSocket for live agent activity and demand updates
 */

import SockJS from 'sockjs-client';
import Stomp from 'webstomp-client';

const WS_URL = import.meta.env.VITE_WS_URL || 'http://localhost:8080/api/ws';

class WebSocketService {
    constructor() {
        this.stompClient = null;
        this.subscriptions = new Map();
        this.reconnectInterval = 5000;
        this.isConnected = false;
        this.listeners = new Map();
    }

    /**
     * Connect to WebSocket server
     */
    connect() {
        return new Promise((resolve, reject) => {
            try {
                const socket = new SockJS(WS_URL);
                this.stompClient = Stomp.over(socket);

                // Disable debug logging in production
                this.stompClient.debug = () => {};

                this.stompClient.connect(
                    {},
                    () => {
                        console.log('✅ WebSocket connected');
                        this.isConnected = true;
                        resolve();
                    },
                    (error) => {
                        console.error('❌ WebSocket connection error:', error);
                        this.isConnected = false;
                        this.scheduleReconnect();
                        reject(error);
                    }
                );
            } catch (error) {
                console.error('❌ WebSocket setup error:', error);
                reject(error);
            }
        });
    }

    /**
     * Disconnect from WebSocket
     */
    disconnect() {
        if (this.stompClient && this.isConnected) {
            this.subscriptions.forEach((sub) => sub.unsubscribe());
            this.subscriptions.clear();
            this.stompClient.disconnect();
            this.isConnected = false;
            console.log('🔌 WebSocket disconnected');
        }
    }

    /**
     * Subscribe to agent activity updates
     */
    subscribeToAgentActivity(callback) {
        return this.subscribe('/topic/agent-activity', callback, 'agentActivity');
    }

    /**
     * Subscribe to demand updates
     */
    subscribeToDemands(callback) {
        return this.subscribe('/topic/demands', callback, 'demands');
    }

    /**
     * Subscribe to procurement updates
     */
    subscribeToProcurement(callback) {
        return this.subscribe('/topic/procurement', callback, 'procurement');
    }

    /**
     * Subscribe to system notifications
     */
    subscribeToNotifications(callback) {
        return this.subscribe('/topic/notifications', callback, 'notifications');
    }

    /**
     * Subscribe to user-specific notifications
     */
    subscribeToUserNotifications(userId, callback) {
        return this.subscribe(`/user/${userId}/queue/notifications`, callback, `user-${userId}`);
    }

    /**
     * Generic subscribe method
     */
    subscribe(destination, callback, key) {
        if (!this.isConnected || !this.stompClient) {
            console.warn('⚠️  Not connected to WebSocket. Attempting to connect...');
            this.connect().then(() => {
                this.subscribe(destination, callback, key);
            });
            return null;
        }

        try {
            const subscription = this.stompClient.subscribe(destination, (message) => {
                try {
                    const data = JSON.parse(message.body);
                    callback(data);
                } catch (error) {
                    console.error('Error parsing WebSocket message:', error);
                }
            });

            this.subscriptions.set(key, subscription);
            this.listeners.set(key, callback);

            console.log(`📡 Subscribed to ${destination}`);
            return subscription;
        } catch (error) {
            console.error(`Error subscribing to ${destination}:`, error);
            return null;
        }
    }

    /**
     * Unsubscribe from a topic
     */
    unsubscribe(key) {
        const subscription = this.subscriptions.get(key);
        if (subscription) {
            subscription.unsubscribe();
            this.subscriptions.delete(key);
            this.listeners.delete(key);
            console.log(`🔕 Unsubscribed from ${key}`);
        }
    }

    /**
     * Schedule reconnection
     */
    scheduleReconnect() {
        setTimeout(() => {
            console.log('🔄 Attempting to reconnect WebSocket...');
            this.connect().catch(() => {
                // Retry on failure
                this.scheduleReconnect();
            });
        }, this.reconnectInterval);
    }

    /**
     * Send message to server (if needed)
     */
    send(destination, data) {
        if (this.isConnected && this.stompClient) {
            this.stompClient.send(destination, JSON.stringify(data));
        } else {
            console.warn('Cannot send message: WebSocket not connected');
        }
    }

    /**
     * Check connection status
     */
    getConnectionStatus() {
        return this.isConnected;
    }
}

// Create singleton instance
const websocketService = new WebSocketService();

export default websocketService;