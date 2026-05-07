/**
 * Agent Monitor Component
 * Displays real-time agent activity feed
 */

import { formatDistanceToNow } from 'date-fns';

export default function AgentMonitor({ activity = [] }) {
    if (!activity || activity.length === 0) {
        return (
            <div className="text-center text-gray-500 py-8">
                <p>No recent activity</p>
                <p className="text-sm mt-2">Waiting for agent interactions...</p>
            </div>
        );
    }

    const getAgentIcon = (agentType) => {
        const icons = {
            OUTREACH_AGENT: '📞',
            FORECASTING_AGENT: '🧠',
            PROCUREMENT_AGENT: '🛒',
            ADVISORY_AGENT: '💡',
            ANOMALY_AGENT: '⚠️',
        };
        return icons[agentType] || '🤖';
    };

    const getActionColor = (action) => {
        const colors = {
            SENT_MESSAGE: 'text-blue-600',
            RECEIVED_RESPONSE: 'text-green-600',
            VALIDATED_DEMAND: 'text-purple-600',
            FAILED: 'text-red-600',
        };
        return colors[action] || 'text-gray-600';
    };

    return (
        <div className="space-y-4 max-h-96 overflow-y-auto">
            {activity.map((item, index) => (
                <div
                    key={index}
                    className="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition"
                >
                    {/* Agent Icon */}
                    <div className="flex-shrink-0 text-2xl">{getAgentIcon(item.agentType)}</div>

                    {/* Activity Details */}
                    <div className="flex-1 min-w-0">
                        <div className="flex items-center justify-between">
                            <p className="text-sm font-medium text-gray-900 truncate">
                                {item.farmerName || 'Unknown Farmer'}
                            </p>
                            <p className="text-xs text-gray-500">
                                {item.timestamp
                                    ? formatDistanceToNow(new Date(item.timestamp), { addSuffix: true })
                                    : 'Just now'}
                            </p>
                        </div>

                        <p className={`text-sm mt-1 ${getActionColor(item.action)}`}>
                            {formatAction(item.action, item.agentType)}
                        </p>

                        {/* Metadata */}
                        {item.metadata && (
                            <div className="mt-2 text-xs text-gray-600">
                                {item.metadata.channel && (
                                    <span className="inline-flex items-center px-2 py-0.5 rounded bg-blue-100 text-blue-800">
                    {item.metadata.channel}
                  </span>
                                )}
                                {item.metadata.conversationId && (
                                    <span className="ml-2 text-gray-500">
                    ID: {item.metadata.conversationId.slice(-8)}
                  </span>
                                )}
                            </div>
                        )}
                    </div>
                </div>
            ))}
        </div>
    );
}

// Helper function to format action messages
function formatAction(action, agentType) {
    const messages = {
        OUTREACH_AGENT: {
            SENT_MESSAGE: 'Sent crop survey message',
            RECEIVED_RESPONSE: 'Received farmer response',
        },
        FORECASTING_AGENT: {
            VALIDATED_DEMAND: 'Validated crop demand',
            CALCULATED_INPUTS: 'Calculated input requirements',
        },
        PROCUREMENT_AGENT: {
            GENERATED_ORDER: 'Generated procurement order',
            COMPARED_QUOTES: 'Compared supplier quotes',
        },
    };

    return messages[agentType]?.[action] || action.replace(/_/g, ' ').toLowerCase();
}