/**
 * Main App Component
 * Application routing and layout
 */

import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import FarmersList from './pages/FarmersList';
import DemandsList from './pages/DemandsList';
import ProcurementList from './pages/ProcurementList';

function App() {
    return (
        <Router>
            <div className="min-h-screen bg-gray-50">
                <Navigation />
                <main>
                    <Routes>
                        <Route path="/" element={<Dashboard />} />
                        <Route path="/farmers" element={<FarmersList />} />
                        <Route path="/demands" element={<DemandsList />} />
                        <Route path="/procurement" element={<ProcurementList />} />
                    </Routes>
                </main>
            </div>
        </Router>
    );
}

function Navigation() {
    const location = useLocation();

    const navItems = [
        { path: '/', label: 'Dashboard', icon: '📊' },
        { path: '/farmers', label: 'Farmers', icon: '👨‍🌾' },
        { path: '/demands', label: 'Demands', icon: '🌾' },
        { path: '/procurement', label: 'Procurement', icon: '🛒' },
    ];

    return (
        <nav className="bg-white shadow-lg">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex justify-between h-16">
                    <div className="flex">
                        {/* Logo */}
                        <div className="flex-shrink-0 flex items-center">
                            <span className="text-2xl font-bold text-green-600">🌾 FPO System</span>
                        </div>

                        {/* Navigation Links */}
                        <div className="ml-10 flex items-center space-x-4">
                            {navItems.map((item) => (
                                <Link
                                    key={item.path}
                                    to={item.path}
                                    className={`px-3 py-2 rounded-md text-sm font-medium transition ${
                                        location.pathname === item.path
                                            ? 'bg-green-100 text-green-700'
                                            : 'text-gray-600 hover:bg-gray-100'
                                    }`}
                                >
                                    <span className="mr-2">{item.icon}</span>
                                    {item.label}
                                </Link>
                            ))}
                        </div>
                    </div>

                    {/* User Menu */}
                    <div className="flex items-center">
                        <span className="text-sm text-gray-600 mr-4">Admin User</span>
                        <div className="h-8 w-8 rounded-full bg-green-500 flex items-center justify-center text-white font-semibold">
                            A
                        </div>
                    </div>
                </div>
            </div>
        </nav>
    );
}

export default App;