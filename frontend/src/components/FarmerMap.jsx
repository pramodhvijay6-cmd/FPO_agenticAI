/**
 * Farmer Map Component
 * Interactive map showing farmer locations using Leaflet
 */

import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';

// Fix Leaflet default marker icons
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
    iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
    iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

export default function FarmerMap({ farmers = [] }) {
    // Filter farmers with valid coordinates
    const validFarmers = farmers.filter(
        (f) => f.latitude && f.longitude && f.latitude !== 0 && f.longitude !== 0
    );

    if (validFarmers.length === 0) {
        return (
            <div className="h-96 flex items-center justify-center bg-gray-100 rounded-lg">
                <p className="text-gray-500">No farmer location data available</p>
            </div>
        );
    }

    // Calculate map center (average of all coordinates)
    const centerLat = validFarmers.reduce((sum, f) => sum + parseFloat(f.latitude), 0) / validFarmers.length;
    const centerLng = validFarmers.reduce((sum, f) => sum + parseFloat(f.longitude), 0) / validFarmers.length;

    return (
        <div className="h-96 rounded-lg overflow-hidden">
            <MapContainer center={[centerLat, centerLng]} zoom={10} style={{ height: '100%', width: '100%' }}>
                <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />
                {validFarmers.map((farmer) => (
                    <Marker key={farmer.id} position={[parseFloat(farmer.latitude), parseFloat(farmer.longitude)]}>
                        <Popup>
                            <div className="p-2">
                                <h3 className="font-semibold">{farmer.name}</h3>
                                <p className="text-sm text-gray-600">{farmer.village}</p>
                                <p className="text-sm">{farmer.totalLandAreaAcres} acres</p>
                                <p className="text-sm">{farmer.phoneNumber}</p>
                            </div>
                        </Popup>
                    </Marker>
                ))}
            </MapContainer>
        </div>
    );
}