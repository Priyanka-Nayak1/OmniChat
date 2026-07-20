"use client";

import { useEffect, useRef, useState, use } from "react";
import { useRouter } from "next/navigation";
import {
  ArrowLeft,
  MessageSquare,
  Video,
  Clock,
  User,
  Sparkles,
  Loader2,
  CheckCircle2,
  AlertTriangle,
  Play,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { conversationApi, Conversation } from "@/lib/api";

type Props = {
  params: Promise<{ sessionId: string }>;
};

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function VideoAnalysisPage({ params }: Props) {
  const router = useRouter();
  const { sessionId } = use(params);
  const videoRef = useRef<HTMLVideoElement>(null);

  const [conversation, setConversation] = useState<Conversation | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<"summary" | "moments" | "speakers">("summary");
  const [dots, setDots] = useState("");

  // Loading animation effect
  useEffect(() => {
    const interval = setInterval(() => {
      setDots((prev) => (prev.length >= 3 ? "" : prev + "."));
    }, 500);
    return () => clearInterval(interval);
  }, []);

  // Fetch and poll conversation data
  useEffect(() => {
    let pollInterval: NodeJS.Timeout;

    const fetchSession = async () => {
      try {
        const { data } = await conversationApi.get(sessionId);
        setConversation(data);
        setLoading(false);

        if (data.upload_status === "processing") {
          // Keep polling if still processing
          pollInterval = setTimeout(fetchSession, 3000);
        }
      } catch (err: any) {
        console.error("Error fetching video session:", err);
        setError("Failed to fetch session details. Please try again.");
        setLoading(false);
      }
    };

    fetchSession();

    return () => {
      if (pollInterval) clearTimeout(pollInterval);
    };
  }, [sessionId]);

  const seekTo = (timestampStr: string) => {
    if (!videoRef.current) return;
    const parts = timestampStr.split(":").map(Number);
    let seconds = 0;
    if (parts.length === 2) {
      seconds = parts[0] * 60 + parts[1];
    } else if (parts.length === 3) {
      seconds = parts[0] * 3600 + parts[1] * 60 + parts[2];
    }
    videoRef.current.currentTime = seconds;
    videoRef.current.scrollIntoView({ behavior: "smooth", block: "center" });
    videoRef.current.play().catch(() => {});
  };

  if (loading && !conversation) {
    return (
      <div className="min-h-screen bg-[#09090b] flex flex-col items-center justify-center p-6 text-zinc-100">
        <Loader2 className="w-12 h-12 text-rose-500 animate-spin mb-4" />
        <p className="text-zinc-400">Loading analysis workspace...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-[#09090b] flex flex-col items-center justify-center p-6 text-zinc-100">
        <div className="glass max-w-md w-full p-8 rounded-2xl border border-red-500/20 text-center">
          <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-4" />
          <h2 className="text-xl font-semibold mb-2">Error Loading Session</h2>
          <p className="text-zinc-400 mb-6">{error}</p>
          <button
            onClick={() => router.push("/rag")}
            className="flex items-center justify-center gap-2 w-full py-3 bg-zinc-800 hover:bg-zinc-700 text-white rounded-xl transition-colors cursor-pointer"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to RAG Hub
          </button>
        </div>
      </div>
    );
  }

  const status = conversation?.upload_status;

  return (
    <div className="min-h-screen bg-[#09090b] text-zinc-100 flex flex-col">
      {/* Header */}
      <header className="border-b border-zinc-800/80 bg-zinc-950/40 backdrop-blur-md px-6 py-4 flex items-center justify-between sticky top-0 z-50">
        <div className="flex items-center gap-4">
          <button
            onClick={() => router.push("/rag")}
            className="p-2 hover:bg-zinc-800 rounded-lg text-zinc-400 hover:text-zinc-100 transition-all cursor-pointer"
            title="Back to Upload Hub"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div>
            <h1 className="text-lg font-semibold flex items-center gap-2">
              <Video className="w-5 h-5 text-rose-500" />
              {conversation?.title || "Video Workspace"}
            </h1>
            <p className="text-xs text-zinc-500">Multimodal Video Intelligence</p>
          </div>
        </div>

        {status === "ready" && (
          <button
            onClick={() => router.push(`/chat/${sessionId}`)}
            className="flex items-center gap-2 px-5 py-2 rounded-xl bg-gradient-to-r from-rose-600 to-indigo-600 hover:from-rose-500 hover:to-indigo-500 text-white font-medium text-sm transition-all shadow-lg shadow-rose-900/20 cursor-pointer"
          >
            <MessageSquare className="w-4 h-4" />
            Ask Video Questions
          </button>
        )}
      </header>

      {/* Main Body */}
      <div className="flex-1 w-full max-w-7xl mx-auto p-4 md:p-6 lg:p-8 flex flex-col justify-between">
        <AnimatePresence mode="wait">
          {status === "processing" && (
            <motion.div
              initial={{ opacity: 0, scale: 0.98 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 1.02 }}
              key="processing"
              className="flex-1 flex flex-col items-center justify-center py-12"
            >
              <div className="glass max-w-xl w-full p-8 md:p-10 rounded-2xl shadow-2xl border border-rose-500/10 text-center relative overflow-hidden">
                <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-rose-500 via-purple-500 to-indigo-500 animate-pulse" />
                <Loader2 className="w-14 h-14 text-rose-500 animate-spin mx-auto mb-6" />
                <h2 className="text-2xl font-bold mb-3">Analyzing Video{dots}</h2>
                <p className="text-zinc-400 text-sm mb-8">
                  Gemini is digesting visual frames, performing speaker transcription, and indexing moments. This may take up to a minute depending on video length.
                </p>

                <div className="space-y-4 text-left max-w-sm mx-auto bg-zinc-950/50 p-6 rounded-xl border border-zinc-800">
                  <div className="flex items-center gap-3">
                    <CheckCircle2 className="w-5 h-5 text-emerald-500 shrink-0" />
                    <span className="text-sm font-medium text-zinc-300">Video Uploaded successfully</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <Loader2 className="w-5 h-5 text-rose-500 animate-spin shrink-0" />
                    <span className="text-sm text-zinc-400">Gemini analyzing visual & audio contents...</span>
                  </div>
                  <div className="flex items-center gap-3 opacity-40">
                    <div className="w-5 h-5 rounded-full border border-zinc-700 shrink-0" />
                    <span className="text-sm text-zinc-500">Running speaker diarization...</span>
                  </div>
                  <div className="flex items-center gap-3 opacity-40">
                    <div className="w-5 h-5 rounded-full border border-zinc-700 shrink-0" />
                    <span className="text-sm text-zinc-500">Indexing transcript for RAG Chat...</span>
                  </div>
                </div>
              </div>
            </motion.div>
          )}

          {status === "failed" && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              key="failed"
              className="flex-1 flex flex-col items-center justify-center py-12"
            >
              <div className="glass max-w-md w-full p-8 rounded-2xl border border-red-500/20 text-center">
                <AlertTriangle className="w-14 h-14 text-red-500 mx-auto mb-4 animate-bounce" />
                <h2 className="text-xl font-bold mb-2">Analysis Failed</h2>
                <p className="text-zinc-400 text-sm mb-6">
                  Gemini encountered an issue while analyzing the video. Ensure the video format is supported (MP4, WEBM, MOV) and has playable content.
                </p>
                <button
                  onClick={() => router.push("/rag")}
                  className="w-full py-3 bg-rose-600 hover:bg-rose-500 font-semibold text-white rounded-xl transition-all cursor-pointer"
                >
                  Upload Another File
                </button>
              </div>
            </motion.div>
          )}

          {status === "ready" && conversation && (
            <motion.div
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              key="ready"
              className="grid grid-cols-1 lg:grid-cols-5 gap-6 lg:gap-8 items-start w-full h-full"
            >
              {/* Left Column: Player (3/5) */}
              <div className="lg:col-span-3 space-y-4">
                <div className="relative aspect-video bg-zinc-950 rounded-2xl overflow-hidden border border-zinc-800 shadow-2xl">
                  <video
                    ref={videoRef}
                    src={`${API_BASE}${conversation.file_url}`}
                    controls
                    className="w-full h-full object-contain"
                    poster=""
                  />
                </div>
                <div className="glass p-5 rounded-xl border border-zinc-800">
                  <h2 className="text-lg font-semibold mb-1 text-zinc-100">{conversation.title}</h2>
                  <p className="text-xs text-zinc-500">
                    Uploaded on {new Date(conversation.created_at).toLocaleString()}
                  </p>
                </div>
              </div>

              {/* Right Column: Insights Tabs (2/5) */}
              <div className="lg:col-span-2 flex flex-col h-[500px] lg:h-[600px]">
                <div className="glass rounded-2xl border border-zinc-800 flex flex-col h-full overflow-hidden">
                  {/* Tab Headers */}
                  <div className="flex border-b border-zinc-800 bg-zinc-950/40">
                    <button
                      onClick={() => setActiveTab("summary")}
                      className={`flex-1 py-3 text-sm font-medium border-b-2 transition-all cursor-pointer ${
                        activeTab === "summary"
                          ? "border-rose-500 text-rose-400 bg-zinc-900/20"
                          : "border-transparent text-zinc-400 hover:text-zinc-200"
                      }`}
                    >
                      Summary
                    </button>
                    <button
                      onClick={() => setActiveTab("moments")}
                      className={`flex-1 py-3 text-sm font-medium border-b-2 transition-all cursor-pointer ${
                        activeTab === "moments"
                          ? "border-rose-500 text-rose-400 bg-zinc-900/20"
                          : "border-transparent text-zinc-400 hover:text-zinc-200"
                      }`}
                    >
                      Key Moments
                    </button>
                    <button
                      onClick={() => setActiveTab("speakers")}
                      className={`flex-1 py-3 text-sm font-medium border-b-2 transition-all cursor-pointer ${
                        activeTab === "speakers"
                          ? "border-rose-500 text-rose-400 bg-zinc-900/20"
                          : "border-transparent text-zinc-400 hover:text-zinc-200"
                      }`}
                    >
                      Speakers
                    </button>
                  </div>

                  {/* Tab Body */}
                  <div className="flex-1 overflow-y-auto p-5 custom-scrollbar bg-zinc-900/10">
                    <AnimatePresence mode="wait">
                      {activeTab === "summary" && (
                        <motion.div
                          initial={{ opacity: 0, y: 5 }}
                          animate={{ opacity: 1, y: 0 }}
                          exit={{ opacity: 0, y: -5 }}
                          transition={{ duration: 0.15 }}
                          className="space-y-4"
                        >
                          <div className="flex items-center gap-2 text-rose-400 font-semibold text-sm mb-2">
                            <Sparkles className="w-4 h-4" />
                            AI Generated Summary
                          </div>
                          <p className="text-zinc-300 text-sm leading-relaxed whitespace-pre-wrap">
                            {conversation.video_summary || "No summary available."}
                          </p>
                        </motion.div>
                      )}

                      {activeTab === "moments" && (
                        <motion.div
                          initial={{ opacity: 0, y: 5 }}
                          animate={{ opacity: 1, y: 0 }}
                          exit={{ opacity: 0, y: -5 }}
                          transition={{ duration: 0.15 }}
                          className="space-y-3"
                        >
                          {conversation.video_timestamps && conversation.video_timestamps.length > 0 ? (
                            conversation.video_timestamps.map((item, idx) => (
                              <button
                                key={idx}
                                onClick={() => seekTo(item.timestamp)}
                                className="w-full text-left p-3 rounded-xl bg-zinc-950/30 hover:bg-zinc-900/60 border border-zinc-800/50 hover:border-rose-500/30 transition-all flex items-start gap-3 group cursor-pointer"
                              >
                                <span className="flex items-center gap-1 text-xs font-semibold px-2 py-1 rounded bg-rose-500/10 text-rose-400 border border-rose-500/20 group-hover:bg-rose-500 group-hover:text-white transition-all">
                                  <Clock className="w-3 h-3" />
                                  {item.timestamp}
                                </span>
                                <span className="text-zinc-300 text-sm group-hover:text-zinc-100 transition-colors pt-0.5">
                                  {item.description}
                                </span>
                              </button>
                            ))
                          ) : (
                            <p className="text-zinc-500 text-sm text-center py-8">No timestamped moments found.</p>
                          )}
                        </motion.div>
                      )}

                      {activeTab === "speakers" && (
                        <motion.div
                          initial={{ opacity: 0, y: 5 }}
                          animate={{ opacity: 1, y: 0 }}
                          exit={{ opacity: 0, y: -5 }}
                          transition={{ duration: 0.15 }}
                          className="space-y-4"
                        >
                          {conversation.video_diarization && conversation.video_diarization.length > 0 ? (
                            conversation.video_diarization.map((item, idx) => (
                              <div
                                key={idx}
                                className="p-3.5 rounded-xl bg-zinc-950/30 border border-zinc-800/40 relative group"
                              >
                                <div className="flex items-center justify-between gap-2 mb-1.5">
                                  <span className="text-xs font-semibold text-rose-400 flex items-center gap-1">
                                    <User className="w-3.5 h-3.5 text-indigo-400" />
                                    {item.speaker}
                                  </span>
                                  <button
                                    onClick={() => seekTo(item.timestamp)}
                                    className="flex items-center gap-1 text-[10px] text-zinc-500 hover:text-rose-400 transition-colors cursor-pointer"
                                  >
                                    <Play className="w-2.5 h-2.5" />
                                    {item.timestamp}
                                  </button>
                                </div>
                                <p className="text-zinc-300 text-sm leading-relaxed">{item.text}</p>
                              </div>
                            ))
                          ) : (
                            <p className="text-zinc-500 text-sm text-center py-8">No transcript diarization available.</p>
                          )}
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
