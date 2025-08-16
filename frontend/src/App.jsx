import React, { useState } from 'react';
import axios from 'axios';

function App() {
  const [inputText, setInputText] = useState('');
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);

  const handleInputChange = (event) => {
    setInputText(event.target.value);
  };

  const handleSendMessage = async () => {
    if (inputText.trim() === '') return;

    const userMessage = { text: inputText, sender: 'user' };
    setMessages([...messages, userMessage]);
    setInputText('');
    setIsLoading(true);

    try {
      const response = await axios.post('http://127.0.0.1:8000/api/chat', {
        query: inputText,
      });

      const botMessage = { text: response.data.answer, sender: 'bot' };
      setMessages((prevMessages) => [...prevMessages, botMessage]);
    } catch (error) {
      console.error('Error:', error);
      const botMessage = { text: "I'm sorry, I couldn't get an answer.", sender: 'bot' };
      setMessages((prevMessages) => [...prevMessages, botMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const tealColor = '#2a6b96ff';
  const bgColor = '#f8f9fa';
  const fontFamily = "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif";

  return (
    <div 
      className="container-fluid d-flex justify-content-center align-items-center" 
      style={{
        backgroundImage: "url('/BG1.png')",
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        backgroundRepeat: 'no-repeat',
        width: '100vw',  
        height: '100vh', 
        position: 'fixed', 
        top: 0,
        left: 0,
        fontFamily: fontFamily,
        fontSize: '15px',                 
      }}
    >
      <div 
        className="card shadow-lg" 
        style={{ 
          width: '500px',
          height: '550px',
          background: 'rgba(255, 255, 255, 0.95)', 
          borderRadius: '12px',
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        <div 
          className="card-header text-center text-white" 
          style={{ 
            backgroundColor: tealColor,
            fontSize: '18px',    
            fontWeight: '600',
            borderTopLeftRadius: '12px',
            borderTopRightRadius: '12px'
          }}
        >
          NGPASC Assistant
        </div>

        <div className="card-body overflow-auto" style={{ flex: 1, padding: '12px' }}>
          <div className="d-flex flex-column">
            {messages.map((message, index) => (
              <div
                key={index}
                className={`p-2 my-2 rounded ${message.sender === 'user' ? 'text-white align-self-end text-end' : 'bg-light text-dark align-self-start'}`}
                style={{
                  maxWidth: '80%',
                  textAlign: message.sender === 'user' ? 'right' : 'justify',
                  backgroundColor: message.sender === 'user' ? tealColor : bgColor,
                  borderRadius: '10px',
                  wordBreak: 'break-word',
                  fontSize: '15px'
                }}
              >
                {message.text}
              </div>
            ))}
            {isLoading && (
              <div
                className="p-2 my-2 rounded bg-light text-muted align-self-start"
                style={{ maxWidth: '85%' }}
              >
                Typing...
              </div>
            )}
          </div>
        </div>

        <div className="card-footer d-flex" style={{ padding: '12px', backgroundColor: '#ffffff' }}>
          <input
            type="text"
            className="form-control me-2"
            value={inputText}
            onChange={handleInputChange}
            onKeyDown={(e) => e.key === 'Enter' && handleSendMessage()}
            placeholder="Type your message..."
            style={{ fontFamily: fontFamily, fontSize: '15px' }}
          />
          <button 
            onClick={handleSendMessage} 
            className="btn"
            style={{ backgroundColor: tealColor, color: 'white', fontWeight: '500' }}
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}

export default App;
