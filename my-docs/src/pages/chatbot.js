import React from 'react';
import Layout from '@theme/Layout';
import Chatbot from '../components/Chatbot';

export default function ChatbotPage() {
  return (
    <Layout title="Chatbot" description="Chat with the Physical AI Book">
      <div
        style={{
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          height: 'calc(100vh - 113px)', // Adjust height to fill the viewport minus the Docusaurus header/footer
        }}
      >
        <Chatbot />
      </div>
    </Layout>
  );
}
