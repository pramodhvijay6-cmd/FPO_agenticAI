package com.fpo.config;

import org.springframework.context.annotation.Configuration;
import org.springframework.messaging.simp.config.MessageBrokerRegistry;
import org.springframework.web.socket.config.annotation.EnableWebSocketMessageBroker;
import org.springframework.web.socket.config.annotation.StompEndpointRegistry;
import org.springframework.web.socket.config.annotation.WebSocketMessageBrokerConfigurer;

/**
 * WebSocket Configuration for Real-Time Updates
 *
 * Enables real-time communication for:
 * - Agent activity monitoring
 * - Demand forecast updates
 * - Procurement order status changes
 */
@Configuration
@EnableWebSocketMessageBroker
public class WebSocketConfig implements WebSocketMessageBrokerConfigurer {

    @Override
    public void configureMessageBroker(MessageBrokerRegistry config) {
        // Enable simple broker for pub/sub messaging
        config.enableSimpleBroker("/topic", "/queue");

        // Application destination prefix for messages from clients
        config.setApplicationDestinationPrefixes("/app");

        // User destination prefix for point-to-point messaging
        config.setUserDestinationPrefix("/user");
    }

    @Override
    public void registerStompEndpoints(StompEndpointRegistry registry) {
        // WebSocket endpoint
        registry.addEndpoint("/ws")
                .setAllowedOriginPatterns("*")
                .withSockJS();  // Fallback option

        // Topics:
        // /topic/agent-activity - Real-time agent actions
        // /topic/demands - New crop demand submissions
        // /topic/procurement - Procurement order updates
        // /user/queue/notifications - User-specific notifications
    }
}