"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import {
  FileText,
  Image as ImageIcon,
  AudioLines,
  Video as VideoIcon,
  Loader2,
  CheckCircle2,
  MessageSquare,
  LogOut,
} from "lucide-react";
import { motion } from "framer-motion";
import { authApi, uploadApi } from "@/lib/api";
import { clearAuth, getUser } from "@/lib/auth";

export default function UploadHub() {
  const router = useRouter();
  const pdfInputRef = useRef<HTMLInputElement>(null);
  const imageInputRef = useRef<HTMLInputElement>(null);
  const audioInputRef = useRef<HTMLInputElement>(null);
  const videoInputRef = useRef<HTMLInputElement>(null);

  const [userName, setUserName] = useState("");
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [uploading, setUploading] = useState<"pdf" | "image" | "audio" | "video" | null>(null);
  const [uploadStatus, setUploadStatus] = useState<"idle" | "success" | "error">("idle");
  const [uploadedName, setUploadedName] = useState("");

  useEffect(() => {
    const local = getUser();
    if (local) setUserName(local.name);
    authApi.me().then(({ data }) => setUserName(data.name)).catch(() => {});
  }, []);

  const handleUpload = async (file: File, type: "pdf" | "image" | "audio" | "video") => {
    setUploading(type);
    setUploadStatus("idle");
    setSessionId(null);
    try {
      const { data } =
        type === "pdf"
          ? await uploadApi.pdf(file)
          : type === "image"
            ? await uploadApi.image(file)
            : type === "audio"
              ? await uploadApi.audio(file)
              : await uploadApi.video(file);

      if (type === "video") {
        router.push(`/video/${data.session_id}`);
        return;
      }

      setSessionId(data.session_id);
      setUploadedName(data.filename);
      setUploadStatus("success");
    } catch {
      setUploadStatus("error");
    } finally {
      setUploading(null);
    }
  };

  const onPdfChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleUpload(file, "pdf");
    e.target.value = "";
  };

  const onImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleUpload(file, "image");
    e.target.value = "";
  };

  const onAudioChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleUpload(file, "audio");
    e.target.value = "";
  };

  const onVideoChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleUpload(file, "video");
    e.target.value = "";
  };

  const handleLogout = () => {
    clearAuth();
    router.push("/signin");
  };

  return (
    <div className="min-h-screen w-full bg-[#09090b] flex flex-col items-center justify-center p-6 md:p-12 relative">
      <div className="absolute inset-0 bg-gradient-to-br from-blue-900/10 via-transparent to-indigo-900/10 pointer-events-none" />

      <button
        onClick={handleLogout}
        className="absolute top-6 right-6 flex items-center gap-2 text-sm text-zinc-400 hover:text-zinc-200 transition-colors"
      >
        <LogOut className="w-4 h-4" />
        Logout
      </button>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-7xl glass rounded-2xl p-6 md:p-10 shadow-2xl relative z-10"
      >
        <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-indigo-500 mb-2">
          NexusAI
        </h1>
        <p className="text-zinc-400 mb-8">
          Welcome, <span className="text-zinc-100 font-medium">{userName || "..."}</span>
        </p>
        <p className="text-sm text-zinc-500 mb-6">
          Upload a PDF, image, audio, or video file to build your knowledge base, then chat with the LLM.
        </p>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <button
            type="button"
            onClick={() => pdfInputRef.current?.click()}
            disabled={!!uploading}
            className="flex flex-col items-center gap-3 p-8 rounded-xl border-2 border-dashed border-zinc-700 hover:border-blue-500 bg-zinc-900/50 transition-colors disabled:opacity-50 cursor-pointer"
          >
            {uploading === "pdf" ? (
              <Loader2 className="w-10 h-10 text-blue-400 animate-spin" />
            ) : (
              <FileText className="w-10 h-10 text-blue-400" />
            )}
            <span className="font-medium">Upload PDF</span>
            <span className="text-xs text-zinc-500 text-center">Process document for RAG</span>
          </button>

          <button
            type="button"
            onClick={() => imageInputRef.current?.click()}
            disabled={!!uploading}
            className="flex flex-col items-center gap-3 p-8 rounded-xl border-2 border-dashed border-zinc-700 hover:border-indigo-500 bg-zinc-900/50 transition-colors disabled:opacity-50 cursor-pointer"
          >
            {uploading === "image" ? (
              <Loader2 className="w-10 h-10 text-indigo-400 animate-spin" />
            ) : (
              <ImageIcon className="w-10 h-10 text-indigo-400" />
            )}
            <span className="font-medium">Upload Image</span>
            <span className="text-xs text-zinc-500 text-center">OCR + index text</span>
          </button>

          <button
            type="button"
            onClick={() => audioInputRef.current?.click()}
            disabled={!!uploading}
            className="flex flex-col items-center gap-3 p-8 rounded-xl border-2 border-dashed border-zinc-700 hover:border-emerald-500 bg-zinc-900/50 transition-colors disabled:opacity-50 cursor-pointer"
          >
            {uploading === "audio" ? (
              <Loader2 className="w-10 h-10 text-emerald-400 animate-spin" />
            ) : (
              <AudioLines className="w-10 h-10 text-emerald-400" />
            )}
            <span className="font-medium">Upload Audio</span>
            <span className="text-xs text-zinc-500 text-center">Transcribe + index text</span>
          </button>

          <button
            type="button"
            onClick={() => videoInputRef.current?.click()}
            disabled={!!uploading}
            className="flex flex-col items-center gap-3 p-8 rounded-xl border-2 border-dashed border-zinc-700 hover:border-rose-500 bg-zinc-900/50 transition-colors disabled:opacity-50 cursor-pointer"
          >
            {uploading === "video" ? (
              <Loader2 className="w-10 h-10 text-rose-400 animate-spin" />
            ) : (
              <VideoIcon className="w-10 h-10 text-rose-400" />
            )}
            <span className="font-medium">Upload Video</span>
            <span className="text-xs text-zinc-500 text-center">Summary + Moments + Diarization</span>
          </button>
        </div>

        <input ref={pdfInputRef} type="file" accept=".pdf" className="hidden" onChange={onPdfChange} />
        <input ref={imageInputRef} type="file" accept="image/*" className="hidden" onChange={onImageChange} />
        <input
          ref={audioInputRef}
          type="file"
          accept="audio/*,.mp3,.wav,.m4a,.aac,.ogg,.webm,.flac"
          className="hidden"
          onChange={onAudioChange}
        />
        <input
          ref={videoInputRef}
          type="file"
          accept="video/*,.mp4,.mkv,.avi,.mov,.webm"
          className="hidden"
          onChange={onVideoChange}
        />

        {uploadStatus === "success" && uploadedName && (
          <div className="flex items-center gap-2 text-emerald-400 text-sm bg-emerald-400/10 p-3 rounded-lg mb-4">
            <CheckCircle2 className="w-4 h-4 shrink-0" />
            <span>{uploadedName} indexed successfully.</span>
          </div>
        )}
        {uploadStatus === "error" && (
          <p className="text-red-400 text-sm mb-4">Upload failed. Please try again.</p>
        )}

        <button
          type="button"
          disabled={!sessionId || uploadStatus !== "success"}
          onClick={() => sessionId && router.push(`/chat/${sessionId}`)}
          className="w-full py-3 rounded-xl bg-gradient-to-r from-indigo-600 to-blue-600 text-white font-medium flex items-center justify-center gap-2 disabled:opacity-40 disabled:cursor-not-allowed hover:from-indigo-500 hover:to-blue-500 transition-all cursor-pointer"
        >
          <MessageSquare className="w-5 h-5" />
          Chat with LLM
        </button>
      </motion.div>
    </div>
  );
}
