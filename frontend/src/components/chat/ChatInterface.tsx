"use client";

import { useState, useRef, useEffect } from "react";
import { Send, Image as ImageIcon, X, Loader2, Bot, User } from "lucide-react";
import { motion } from "framer-motion";
import clsx from "clsx";
import { chatApi } from "@/lib/api";

type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  image?: string;
};

type Props = {
  sessionId: string;
};

export default function ChatInterface({ sessionId }: Props) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [image, setImage] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(true);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setLoadingHistory(true);
    chatApi
      .messages(sessionId)
      .then(({ data }) => {
        setMessages(
          data.messages.map((m) => ({
            id: m.id,
            role: m.role,
            content: m.content,
            image: m.image || undefined,
          }))
        );
      })
      .catch(() => setMessages([]))
      .finally(() => setLoadingHistory(false));
  }, [sessionId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => setImage(reader.result as string);
      reader.readAsDataURL(file);
    }
  };

  const handleSend = async () => {
    if ((!input.trim() && !image) || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content: input,
      image: image || undefined,
    };

    setMessages((prev) => [...prev, userMessage]);
    const query = input;
    setInput("");
    const imageForSend = image;
    setImage(null);
    setIsLoading(true);

    try {
      let imagePayload: string | null = imageForSend;
      if (imagePayload?.includes(",")) {
        imagePayload = imagePayload.split(",")[1];
      }

      const { data } = await chatApi.ask(sessionId, {
        query: query || "Describe this image.",
        image: imagePayload || null,
      });

      setMessages((prev) => [
        ...prev,
        {
          id: (Date.now() + 1).toString(),
          role: "assistant",
          content: data.answer,
        },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          id: (Date.now() + 1).toString(),
          role: "assistant",
          content: "Sorry, I ran into an error generating the response.",
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col h-full bg-[#0a0a0c] relative">
      <div className="absolute inset-0 bg-gradient-to-br from-blue-900/5 via-[#0a0a0c] to-indigo-900/10 pointer-events-none" />

      <header className="h-16 border-b border-zinc-800/60 bg-zinc-900/40 glass flex items-center px-6 z-10">
        <h2 className="text-lg font-medium text-zinc-200 flex items-center gap-2">
          <Bot className="w-5 h-5 text-indigo-400" />
          Multimodal Chat
        </h2>
      </header>

      <div className="flex-1 overflow-y-auto custom-scrollbar p-6 space-y-6 z-10">
        {loadingHistory && (
          <p className="text-zinc-500 text-sm text-center">Loading conversation...</p>
        )}
        {!loadingHistory && messages.length === 0 && (
          <p className="text-zinc-500 text-sm text-center">
            Ask questions about your uploaded document or attach an image.
          </p>
        )}
        {messages.map((msg) => (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            key={msg.id}
            className={clsx("flex gap-4 max-w-3xl", msg.role === "user" ? "ml-auto flex-row-reverse" : "")}
          >
            <div
              className={clsx(
                "w-8 h-8 rounded-full flex items-center justify-center shrink-0 shadow-md",
                msg.role === "assistant" ? "bg-indigo-500" : "bg-blue-600"
              )}
            >
              {msg.role === "assistant" ? (
                <Bot className="w-5 h-5 text-white" />
              ) : (
                <User className="w-5 h-5 text-white" />
              )}
            </div>
            <div
              className={clsx(
                "rounded-2xl p-4 shadow-sm",
                msg.role === "user"
                  ? "bg-blue-600/20 text-blue-50 ml-12 rounded-tr-sm border border-blue-500/20"
                  : "bg-zinc-800/80 text-zinc-200 mr-12 rounded-tl-sm border border-zinc-700/50"
              )}
            >
              {msg.image && (
                <img
                  src={msg.image}
                  alt="User upload"
                  className="max-w-sm rounded-lg mb-3 border border-zinc-700"
                />
              )}
              <div className="whitespace-pre-wrap leading-relaxed text-[15px]">{msg.content}</div>
            </div>
          </motion.div>
        ))}
        {isLoading && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex gap-4 max-w-3xl">
            <div className="w-8 h-8 rounded-full bg-indigo-500 flex items-center justify-center shrink-0">
              <Bot className="w-5 h-5 text-white" />
            </div>
            <div className="bg-zinc-800/80 text-zinc-300 rounded-2xl rounded-tl-sm p-4 flex items-center gap-2 w-24">
              <span className="w-2 h-2 bg-zinc-500 rounded-full animate-bounce" />
              <span
                className="w-2 h-2 bg-zinc-500 rounded-full animate-bounce"
                style={{ animationDelay: "0.2s" }}
              />
              <span
                className="w-2 h-2 bg-zinc-500 rounded-full animate-bounce"
                style={{ animationDelay: "0.4s" }}
              />
            </div>
          </motion.div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="p-4 bg-zinc-900/40 glass border-t border-zinc-800/60 z-10">
        <div className="max-w-4xl mx-auto relative">
          {image && (
            <div className="absolute -top-24 left-0 bg-zinc-800 p-2 rounded-xl border border-zinc-700 shadow-xl flex items-start gap-2">
              <img src={image} alt="Selected" className="h-16 w-16 object-cover rounded-md" />
              <button
                onClick={() => setImage(null)}
                className="p-1 bg-zinc-700 hover:bg-zinc-600 rounded-full text-zinc-300"
              >
                <X className="w-3 h-3" />
              </button>
            </div>
          )}

          <div className="group flex items-end gap-2 bg-zinc-900 border border-zinc-700 focus-within:border-indigo-500/50 rounded-2xl p-2 pl-3 shadow-lg transition-colors">
            <button
              onClick={() => fileInputRef.current?.click()}
              className="p-2 mb-1 text-zinc-400 hover:text-indigo-400 hover:bg-indigo-500/10 rounded-xl transition-all"
            >
              <ImageIcon className="w-5 h-5" />
            </button>
            <input
              type="file"
              accept="image/*"
              ref={fileInputRef}
              className="hidden"
              onChange={handleImageChange}
            />

            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  handleSend();
                }
              }}
              placeholder="Ask anything about your document..."
              className="flex-1 max-h-32 min-h-12 bg-transparent text-zinc-100 placeholder-zinc-500 resize-none py-3 px-2 focus:outline-none custom-scrollbar"
              rows={1}
            />

            <button
              onClick={handleSend}
              disabled={(!input.trim() && !image) || isLoading}
              className="p-3 mb-1 bg-gradient-to-r from-indigo-600 to-blue-600 hover:from-indigo-500 hover:to-blue-500 text-white rounded-xl shadow-md disabled:opacity-50 transition-all flex items-center justify-center mx-1"
            >
              {isLoading ? (
                <Loader2 className="w-5 h-5 animate-spin" />
              ) : (
                <Send className="w-5 h-5 ml-1" />
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
