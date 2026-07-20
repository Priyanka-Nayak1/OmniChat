import ConversationSidebar from "@/components/layout/ConversationSidebar";
import ChatInterface from "@/components/chat/ChatInterface";

type Props = {
  params: Promise<{ sessionId: string }>;
};

export default async function ChatPage({ params }: Props) {
  const { sessionId } = await params;
  return (
    <main className="flex h-screen w-full overflow-hidden bg-[#09090b]">
      <ConversationSidebar activeSessionId={sessionId} />
      <ChatInterface sessionId={sessionId} />
    </main>
  );
}
