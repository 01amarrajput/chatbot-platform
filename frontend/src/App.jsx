import React, { useState } from "react";
import ChatWidget from "./components/ChatWidget";

export default function App() {
  const [view, setView] = useState("home");
  const nav = ["home", "admin", "analytics"];

  return (
    <div style={{ fontFamily:"Segoe UI,sans-serif", minHeight:"100vh", background:"#F8FAFF" }}>
      <nav style={{ background:"#1F3864", padding:"12px 24px", display:"flex", alignItems:"center", justifyContent:"space-between" }}>
        <span style={{ color:"#fff", fontWeight:700, fontSize:16 }}>🤖 Chatbot Platform (Python)</span>
        <div style={{ display:"flex", gap:12 }}>
          {nav.map(v => (
            <button key={v} onClick={() => setView(v)}
              style={{ background:view===v?"#0D7377":"transparent", color:"#fff", border:"1px solid rgba(255,255,255,0.3)", borderRadius:6, padding:"6px 14px", cursor:"pointer", fontSize:12, fontWeight:600, textTransform:"capitalize" }}>
              {v}
            </button>
          ))}
        </div>
      </nav>

      {view === "home" && (
        <div style={{ display:"flex", flexDirection:"column", alignItems:"center", justifyContent:"center", minHeight:"calc(100vh - 50px)", textAlign:"center", padding:40 }}>
          <h1 style={{ color:"#1F3864", fontSize:32, fontWeight:700, marginBottom:12 }}>AI-Powered Customer Support</h1>
          <p style={{ color:"#555", fontSize:15, maxWidth:520, marginBottom:8 }}>
            Built fully in <strong>Python</strong> — FastAPI + Rasa + Motor + Redis + Python-SocketIO
          </p>
          <p style={{ color:"#0D7377", fontSize:13, marginBottom:28 }}>
            Backend: FastAPI (port 8000) &nbsp;|&nbsp; Docs: <a href="http://localhost:8000/docs" style={{ color:"#0D7377" }}>localhost:8000/docs</a>
          </p>
          <div style={{ display:"flex", gap:16, flexWrap:"wrap", justifyContent:"center" }}>
            {[["87.3%","Intent Accuracy"],["1.4s","Response Time"],["45","Trained Intents"],["99.7%","Uptime"]].map(([v,l]) => (
              <div key={l} style={{ background:"#1F3864", color:"#fff", borderRadius:12, padding:"18px 24px", minWidth:120, textAlign:"center" }}>
                <div style={{ fontSize:26, fontWeight:700 }}>{v}</div>
                <div style={{ fontSize:11, opacity:0.8, marginTop:4 }}>{l}</div>
              </div>
            ))}
          </div>
          <p style={{ color:"#888", fontSize:12, marginTop:28 }}>💬 Click the chat button (bottom right) to start</p>
        </div>
      )}
      <ChatWidget />
    </div>
  );
}
