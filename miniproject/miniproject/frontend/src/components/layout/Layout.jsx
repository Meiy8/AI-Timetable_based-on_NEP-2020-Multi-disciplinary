import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { Navbar } from './Navbar';
import { ChatbotWidget } from '../common/ChatbotWidget';
import { EmailSettingsModal } from '../common/EmailSettingsModal';

export const Layout = () => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [emailModalOpen, setEmailModalOpen] = useState(false);

  const toggleSidebar = () => {
    setSidebarOpen(!sidebarOpen);
  };

  const handleOpenEmailSettings = () => {
    setEmailModalOpen(true);
  };

  React.useEffect(() => {
    const handleEvent = () => setEmailModalOpen(true);
    window.addEventListener('open-email-settings', handleEvent);
    return () => window.removeEventListener('open-email-settings', handleEvent);
  }, []);

  return (
    <div className="flex min-h-screen bg-[#f1f5f9] text-slate-800 font-sans antialiased selection:bg-blue-600 selection:text-white relative">
      {/* Dark Navy Navigation Sidebar */}
      <Sidebar 
        isOpen={sidebarOpen} 
        toggleSidebar={toggleSidebar} 
        onOpenEmailSettings={handleOpenEmailSettings}
      />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        <Navbar 
          toggleSidebar={toggleSidebar} 
          onOpenEmailSettings={handleOpenEmailSettings}
        />
        <main className="flex-1 p-4 md:p-6 lg:p-8 overflow-y-auto max-w-[1500px] w-full mx-auto">
          <Outlet context={{ onOpenEmailSettings: handleOpenEmailSettings }} />
        </main>
      </div>

      {/* Mobile Overlay */}
      {sidebarOpen && (
        <div 
          onClick={() => setSidebarOpen(false)}
          className="fixed inset-0 bg-slate-900/60 z-30 lg:hidden backdrop-blur-sm"
        />
      )}

      {/* Shared Role-Based Intelligent Floating Chatbot */}
      <ChatbotWidget onOpenEmailSettings={handleOpenEmailSettings} />

      {/* Individual Email Settings & Verification Modal */}
      <EmailSettingsModal 
        isOpen={emailModalOpen} 
        onClose={() => setEmailModalOpen(false)} 
      />
    </div>
  );
};

