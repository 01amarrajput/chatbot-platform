import React, { useState, useEffect, useRef } from "react";
import { io } from "socket.io-client";

const API = process.env.REACT_APP_API_URL || "http://localhost:8000";
const WS  = process.env.REACT_APP_WS_URL  || "http://localhost:8000";

export default function ChatWidget() {
  const [open, setOpen]         = useState(false);
  const [msgs, setMsgs]         = useState([
    { text: "Hello! How can I help you today?", sender: "bot", ts: new Date() }
  ]);
  const [input, setInput]       = useState("");
  const [loading, setLoading]   = useState(false);
  const [typing, setTyping]     = useState(false);
  const [escalated, setEscalated] = useState(false);
  const endRef                  = useRef(null);
  const socketRef               = useRef(null);
  const convId                  = useRef(`conv_${Date.now()}`);

  useEffect(() => {
    socketRef.current = io(WS);
    socketRef.current.emit("join_conversation", convId.current);
    socketRef.current.on("bot_response", (d) => {
      setMsgs(p => [...p, { text: d.text, sender: d.sender || "agent", ts: new Date() }]);
      setTyping(false);
    });
    return () => socketRef.current?.disconnect();
  }, []);

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth" }); }, [msgs]);

  const send = async () => {
    if (!input.trim() || loading) return;
    setMsgs(p => [...p, { text: input, sender: "user", ts: new Date() }]);
    const msg = input;
    setInput(""); setLoading(true); setTyping(true);
    try {
      const r = await fetch(`${API}/api/chat/message`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: msg, conversationId: convId.current, channel: "web" }),
      });
      const d = await r.json();
      setTyping(false);
      setMsgs(p => [...p, { text: d.text, sender: "bot", ts: new Date() }]);
      if (d.escalated) setEscalated(true);
    } catch {
      setTyping(false);
      setMsgs(p => [...p, { text: "Something went wrong. Please try again.", sender: "bot", ts: new Date() }]);
    } finally { setLoading(false); }
  };

  const C = {
    wrap:   { position:"fixed", bottom:24, right:24, zIndex:9999, fontFamily:"Segoe UI,sans-serif" },
    window: { width:360, height:520, background:"#fff", borderRadius:16, boxShadow:"0 8px 32px rgba(0,0,0,0.18)", display:"flex", flexDirection:"column", overflow:"hidden", marginBottom:12 },
    hdr:    { background:"#1F3864", color:"#fff", padding:"14px 18px", display:"flex", alignItems:"center", justifyContent:"space-between" },
    msgs:   { flex:1, overflowY:"auto", padding:"14px 12px", background:"#F8FAFF", display:"flex", flexDirection:"column", gap:10 },
    inp:    { padding:"10px 12px", borderTop:"1px solid #eee", display:"flex", gap:8, background:"#fff" },
    btn:    { background:"#1F3864", color:"#fff", border:"none", borderRadius:"50%", width:40, height:40, cursor:"pointer", fontSize:16 },
    fab:    { width:58, height:58, background:"#1F3864", color:"#fff", border:"none", borderRadius:"50%", cursor:"pointer", fontSize:26, boxShadow:"0 4px 16px rgba(31,56,100,0.35)" },
  };

  const bubble = (msg, i) => {
    const isUser = msg.sender === "user";
    return (
      <div key={i} style={{ display:"flex", justifyContent: isUser ? "flex-end" : "flex-start" }}>
        <div style={{ maxWidth:"78%", padding:"10px 14px",
          borderRadius: isUser ? "16px 16px 4px 16px" : "16px 16px 16px 4px",
          background: isUser ? "#1F3864" : msg.sender==="agent" ? "#0D7377" : "#fff",
          color: isUser || msg.sender==="agent" ? "#fff" : "#222",
          fontSize:13, boxShadow:"0 1px 4px rgba(0,0,0,0.08)", lineHeight:1.5 }}>
          {msg.text}
          <div style={{ fontSize:10, opacity:0.6, marginTop:4, textAlign:"right" }}>
            {new Date(msg.ts).toLocaleTimeString([], { hour:"2-digit", minute:"2-digit" })}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div style={C.wrap}>
      {open && (
        <div style={C.window}>
          <div style={C.hdr}>
            <div style={{ display:"flex", alignItems:"center", gap:10 }}>
              <div style={{ width:36, height:36, background:"#0D7377", borderRadius:"50%", display:"flex", alignItems:"center", justifyContent:"center", fontSize:18 }}>🤖</div>
              <div>
                <div style={{ fontWeight:700, fontSize:14 }}>Support Assistant</div>
                <div style={{ fontSize:11, opacity:0.8 }}>{escalated ? "🟢 Agent Connected" : "🟢 Online"}</div>
              </div>
            </div>
            <button onClick={() => setOpen(false)} style={{ background:"none", border:"none", color:"#fff", fontSize:20, cursor:"pointer" }}>✕</button>
          </div>
          <div style={C.msgs}>
            {msgs.map(bubble)}
            {typing && (
              <div style={{ display:"flex", gap:4, padding:"10px 14px", background:"#fff", borderRadius:"16px 16px 16px 4px", maxWidth:70, boxShadow:"0 1px 4px rgba(0,0,0,0.08)" }}>
                {[0,1,2].map(i => <div key={i} style={{ width:8, height:8, background:"#1F3864", borderRadius:"50%", opacity:0.4 }} />)}
              </div>
            )}
            <div ref={endRef} />
          </div>
          <div style={C.inp}>
            <input value={input} onChange={e => setInput(e.target.value)}
              onKeyDown={e => e.key==="Enter" && send()}
              placeholder="Type your message..." disabled={loading}
              style={{ flex:1, border:"1.5px solid #E0E7FF", borderRadius:24, padding:"9px 16px", fontSize:13, outline:"none", background:"#F8FAFF" }} />
            <button onClick={send} disabled={loading || !input.trim()} style={C.btn}>➤</button>
          </div>
        </div>
      )}
      <div style={{ display:"flex", justifyContent:"flex-end" }}>
        <button onClick={() => setOpen(!open)} style={C.fab}>{open ? "✕" : "💬"}</button>
      </div>
    </div>
  );
}
