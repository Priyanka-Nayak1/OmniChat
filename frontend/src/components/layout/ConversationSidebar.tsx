"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, usePathname } from "next/navigation";
import { AudioLines, FileText, Image as ImageIcon, LogOut, Plus } from "lucide-react";
import clsx from "clsx";
import { conversationApi, type Conversation } from "@/lib/api";
import { clearAuth } from "@/lib/auth";

type Props = {
  activeSessionId?: string;
};

export default function ConversationSidebar({ activeSessionId }: Props) {
  const router = useRouter();
  const pathname = usePathname();
  const [conversations, setConversations] = useState<Conversation[]>([]);

  const currentId =
    activeSessionId || (pathname.startsWith("/chat/") ? pathname.split("/")[2] : undefined);

  useEffect(() => {
    conversationApi
      .list()
      .then(({ data }) => setConversations(data.conversations))
      .catch(() => setConversations([]));
  }, [pathname]);

  const handleLogout = () => {
    clearAuth();
    router.push("/signin");
  };

  return (
    <div className="w-80 h-full border-r border-[#3f3f46] bg-[#09090b] flex flex-col p-6 glass relative z-10 shadow-2xl">
      <div className="mb-6">
        <h1 className="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-indigo-500 mb-2">
          NexusAI
        </h1>
        <p className="text-zinc-500 text-sm">Your conversations</p>
      </div>

      <Link
        href="/rag"
        className="mb-4 flex items-center gap-2 text-sm py-2 px-3 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-zinc-200 transition-colors"
      >
        <Plus className="w-4 h-4" />
        New upload
      </Link>

      <div className="flex-1 overflow-y-auto custom-scrollbar space-y-1">
        {conversations.length === 0 && (
          <p className="text-xs text-zinc-600 px-2">No conversations yet. Upload a file to start.</p>
        )}
        {conversations.map((conv) => (
          <Link
            key={conv.id}
            href={`/chat/${conv.id}`}
            className={clsx(
              "block p-3 rounded-lg text-sm transition-colors border",
              currentId === conv.id
                ? "bg-indigo-500/20 border-indigo-500/40 text-indigo-100"
                : "border-transparent hover:bg-zinc-800/80 text-zinc-300"
            )}
          >
            <div className="flex items-center gap-2 mb-1">
              {conv.file_type === "pdf" ? (
                <FileText className="w-4 h-4 text-blue-400 shrink-0" />
              ) : conv.file_type === "audio" ? (
                <AudioLines className="w-4 h-4 text-emerald-400 shrink-0" />
              ) : (
                <ImageIcon className="w-4 h-4 text-indigo-400 shrink-0" />
              )}
              <span className="font-medium truncate flex-1">{conv.title}</span>
            </div>
            <p className="text-xs text-zinc-500 truncate">
              {conv.upload_status === "ready" ? "Ready" : conv.upload_status}
            </p>
          </Link>
        ))}
      </div>

      <button
        onClick={handleLogout}
        className="mt-4 flex items-center gap-2 text-sm text-zinc-500 hover:text-zinc-300 pt-4 border-t border-zinc-800"
      >
        <LogOut className="w-4 h-4" />
        Logout
      </button>
    </div>
  );
}
